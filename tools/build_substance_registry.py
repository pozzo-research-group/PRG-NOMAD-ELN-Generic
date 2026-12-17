"""Build the group's registry of unique chemicals from the cleaned site inventories (tools/clean_inventory.py) and the
substances already in the project uploads.

    python tools/build_substance_registry.py [<upload dir> ...]

The inventories and the full registry (substances.yaml) live in the private repository
pozzo-research-group/PRG-chemical-inventory, cloned next to this repository or at $PRG_INVENTORY_REPO. This public
repository keeps schema/substances.yaml: only the chemicals the projects use (already public on NOMAD).

Only the cleaned inventories are read, never a raw export. Kept per chemical: a label (the short name used as a parameter subject and in PRG_SUB_ IDs), the
PubChem compound and its name, formula and InChIKey, CAS numbers, catalog numbers, grades and forms, GHS hazard classes,
the names it was found under (synonyms) and where it was found. Chemicals are grouped by PubChem compound: matched by
the cleaned inventory name, confirmed by CAS when PubChem's registry-number cross-reference lists the same compound; a
CAS alone identifies a chemical only when it points to exactly one compound and no other product shares it. A match by
name or CAS alone, or a name PubChem does not know, is marked `review: true`. Labels already given in the registry are kept, so a reviewed
registry can be rebuilt from a newer export. PubChem answers are cached in tools/prg_eln/.pubchem_lookup_cache.json
(git-ignored); only CAS numbers and chemical names are sent.
"""

import csv
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from collections import OrderedDict, defaultdict
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / 'schema/substances.yaml'                       # public: chemicals used by projects
INVENTORY_REPO = Path(os.environ.get('PRG_INVENTORY_REPO', REPO.parent / 'PRG-chemical-inventory'))
FULL = INVENTORY_REPO / 'substances.yaml'                   # private: every chemical of the inventories
CACHE = REPO / 'tools/prg_eln/.pubchem_lookup_cache.json'
PUG = 'https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound'
PROPS = 'Title,MolecularFormula,InChIKey'
NEEDED = ['chemical', 'cas', 'catalog', 'ghs', 'notes']   # columns of a cleaned inventory (tools/clean_inventory.py)
GRADE = re.compile(r'\s*(\(?\s*(>=|≥|=|~)?\s*\d+(\.\d+)?\s*%[^,]*\)?|ACS REAGENT GRADE|REAGENT GRADE|ACS REAGENT|REAGENTPLUS®?'
                   r'|\(GC\)|\(HPLC\)|\(T\)|ANHYDROUS, ?|PURISS\.?|HPLC GRADE|ACS GRADE|BIOREAGENT|FOR MOLECULAR BIOLOGY)\s*', re.I)
HEADER = """# Registry of unique chemicals (not part of the schema: never sent to NOMAD, adding an entry changes no upload).
# Built by tools/build_substance_registry.py from the site inventories (inventory/) and the project uploads; reviewed by hand.
# found_in: the site inventory (site and export date) and the projects that use the chemical.
# label: the short name used as a parameter subject ('molar concentration of <label>') and in PRG_SUB_<label>_... IDs.
#        Projects use the label of a registered chemical; a chemical new to the group gets an entry here first.
# name: PubChem's title of the compound; pubchem_cid, formula, inchikey: its identity; cas, catalog: as recorded.
# synonyms: names found in the inventory and in project uploads (the toolkit maps them to the label). A synonym added
#           by hand stays, and joins a project substance to the inventory chemical of that name.
# review: true where the identity was matched by name or CAS only, or is unknown (no PubChem compound, sequence or
#         BigSMILES): check and remove the flag.
# No locations, people, amounts, storage or container histories are kept.
"""
PUBLIC_NOTE = """# This public file holds only chemicals that a project uses; the full registry and the site inventories are in the
# group's private repository pozzo-research-group/PRG-chemical-inventory. Edit labels and synonyms here or there.
"""


def cache():
    return json.loads(CACHE.read_text() or '{}') if CACHE.exists() else {}


def pubchem(kind, key, memo):
    """{'cid','name','formula','inchikey'} for a CAS number (kind 'cas') or a name (kind 'name'), or None."""
    k = f'{kind}:{key}'
    if k not in memo:
        path = (f'{PUG}/xref/RN/{urllib.parse.quote(key)}/property/{PROPS}/JSON' if kind == 'cas'
                else f'{PUG}/name/{urllib.parse.quote(key)}/property/{PROPS}/JSON')
        for attempt in range(4):
            try:
                with urllib.request.urlopen(path, timeout=60) as r:
                    props = json.loads(r.read())['PropertyTable']['Properties']
                memo[k] = sorted(props, key=lambda p: p['CID'])
                break
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    memo[k] = []
                    break
                time.sleep(2 * (attempt + 1))
            except OSError:
                time.sleep(2 * (attempt + 1))
        else:
            raise SystemExit(f'PubChem did not answer for {k}')
        time.sleep(0.25)        # PubChem asks for at most 5 requests per second
        CACHE.with_suffix('.tmp').write_text(json.dumps(memo))
        CACHE.with_suffix('.tmp').replace(CACHE)          # never left half-written
    props = memo[k]
    if not props:
        return None
    hits = [{'cid': p['CID'], 'name': p.get('Title'), 'formula': p.get('MolecularFormula'), 'inchikey': p.get('InChIKey')}
            for p in props]
    return hits if kind == 'cas' else hits[0]


def _key(s):
    return re.sub(r'[^a-z0-9]', '', str(s).lower())


def _name_key(s):
    return _key(re.sub(r'\((I|II|III|IV|V|VI)\)', '', str(s), flags=re.I))


def merge(into, other):
    """Add the lists, hazards and provenance of group `other` to group `into`."""
    for f in ('cas', 'catalog', 'grades', 'notes', 'synonyms', 'found_in'):
        into[f] += [v for v in other[f] if v not in into[f]]
    into['synonyms'] += [other['name']] if other['name'] not in into['synonyms'] else []
    if len(other['ghs']) > len(into['ghs']):
        into['ghs'] = other['ghs']
    into['matched'] |= other['matched'] - {'name', 'not found'}


def clean(name):
    """(base name, grade or form text) of an inventory name."""
    grades = [g.strip(' ,()') for g in (m.group(0) for m in GRADE.finditer(name)) if g.strip(' ,()')]
    base = GRADE.sub(' ', name)
    base = re.sub(r'\s+', ' ', base).strip(' ,-')
    return base, grades


def inventory(path):
    """Rows of a cleaned inventory, tagged with its site and date (from the file name)."""
    site, date = re.fullmatch(r'([A-Z0-9]+)_chemical_inventory_(\d{4}-\d\d-\d\d)\.csv', Path(path).name).groups()
    rows = list(csv.DictReader(open(path, encoding='utf-8')))
    missing = [c for c in NEEDED if c not in (rows[0] if rows else {})]
    if missing:
        raise SystemExit(f'{path}: columns {missing} not found')
    out = []
    for r in rows:
        name, grades = clean(r['chemical'])
        out.append({'raw': r['chemical'], 'name': name, 'grades': grades + ([r['notes']] if r['notes'] else []),
                    'cas': r['cas'], 'catalog': r['catalog'], 'ghs': r['ghs'], 'notes': [],
                    'where': f'{site} inventory {date}'})
    return out


def project_substances(dirs):
    """Substances of project uploads: (upload, lab ID, PubChem name or sequence identity, labels)."""
    out = []
    for d in dirs:
        for f in sorted(Path(d).glob('inventory/substances/*.archive.yaml')):
            a = (yaml.safe_load(f.read_text()) or {}).get('data', {})
            ps = a.get('pure_substance') or {}
            labels = [x['value'] for x in a.get('aliases', []) if x.get('scheme') == 'lab label']
            out.append({'upload': Path(d).parent.name if Path(d).name == 'upload' else Path(d).name, 'lab_id': a.get('lab_id'),
                        'pubchem_name': ps.get('name') if not a.get('sequence') else None, 'inchikey': ps.get('inchi_key'),
                        'formula': ps.get('molecular_formula'), 'sequence': a.get('sequence'), 'sequence_type': a.get('sequence_type'),
                        'bigsmiles': a.get('bigsmiles'),
                        'mn': a.get('number_average_molecular_weight'), 'labels': labels})
    return out


def main(dirs):
    memo = cache()
    if not (INVENTORY_REPO / '.git').exists():
        raise SystemExit(f'{INVENTORY_REPO}: clone pozzo-research-group/PRG-chemical-inventory there, or set PRG_INVENTORY_REPO')
    old = {}
    for f in (FULL, OUT):                                  # labels and synonyms given by hand, public ones last
        if f.exists():
            for lab, e in (yaml.safe_load(f.read_text()) or {}).items():
                syn = set((old.get(lab) or {}).get('synonyms', [])) | set(e.get('synonyms', []))
                old[lab] = {**e, 'synonyms': sorted(syn)}
    old_label = {e['pubchem_cid']: lab for lab, e in (old or {}).items() if e.get('pubchem_cid')}
    old_by_name = {n.lower(): lab for lab, e in (old or {}).items() if not e.get('pubchem_cid')
                   for n in [lab, *e.get('synonyms', [])]}
    groups = OrderedDict()            # key -> entry
    files = sorted((INVENTORY_REPO / 'inventory').glob('*_chemical_inventory_*.csv'))
    if not files:
        raise SystemExit(f'no cleaned inventories in {INVENTORY_REPO / "inventory"} (tools/clean_inventory.py)')
    rows = [r for f in files for r in inventory(f)]
    by_cas_names = defaultdict(set)
    for r in rows:
        if r['cas']:
            by_cas_names[r['cas']].add(r['name'].upper())
    for n, r in enumerate(rows, 1):
        if n % 50 == 0:
            print(f'  {n} of {len(rows)} inventory rows', flush=True)
        hit, how = pubchem('name', r['name'], memo), None
        by_cas = pubchem('cas', r['cas'], memo) if r['cas'] else None
        if hit:
            how = 'cas and name' if by_cas and hit['cid'] in {h['cid'] for h in by_cas} else 'name'
        elif by_cas and len(by_cas) == 1 and len(by_cas_names[r['cas']]) == 1:   # an unambiguous CAS
            hit, how = by_cas[0], 'cas'
        key = f"cid:{hit['cid']}" if hit else f"name:{r['name'].upper()}|{r['cas']}"
        e = groups.setdefault(key, {'label': None, 'name': hit['name'] if hit else r['name'],
                                    'pubchem_cid': hit['cid'] if hit else None, 'formula': hit['formula'] if hit else None,
                                    'inchikey': hit['inchikey'] if hit else None, 'cas': [], 'catalog': [], 'grades': [],
                                    'notes': [], 'ghs': '', 'synonyms': [], 'found_in': [], 'matched': set()})
        if r['where'] not in e['found_in']:
            e['found_in'].append(r['where'])
        for f, v in (('cas', r['cas']), ('catalog', r['catalog'])):
            if v and v not in e[f]:
                e[f].append(v)
        for g in r['grades'] + r['notes']:
            if g not in e['grades']:
                e['grades'].append(g)
        if r['ghs'] and len(r['ghs']) > len(e['ghs']):
            e['ghs'] = r['ghs']
        for s in (r['raw'], r['name']):
            if s not in e['synonyms']:
                e['synonyms'].append(s)
        e['matched'].add(how or 'not found')
    # a row matched by name only, or not found, joins the group whose CAS and name agree in PubChem when it has the same
    # CAS and the same name (punctuation and oxidation states aside): one CAS can cover a family (all poloxamers)
    confirmed = {}
    for k, e in groups.items():
        if 'cas and name' in e['matched']:
            for c in e['cas']:
                confirmed.setdefault(c, k)
    for k in [k for k, e in groups.items() if not e['matched'] & {'cas and name', 'cas'}]:
        e = groups[k]
        names = {_name_key(n) for n in e['synonyms']}
        target = next((confirmed[c] for c in e['cas'] if c in confirmed and confirmed[c] != k
                       and names & {_name_key(n) for n in groups[confirmed[c]]['synonyms']}), None)
        if target:
            merge(groups[target], groups.pop(k))
            groups[target]['matched'].add('same CAS')
    # substances of the project uploads
    for s in project_substances(dirs):
        hit = pubchem('name', s['pubchem_name'], memo) if s['pubchem_name'] else None
        part = s['lab_id'].split('_')[2]
        known = [part, *s['labels']]
        known += [n for lab, o in (old or {}).items() if _key(lab) in {_key(x) for x in known} for n in o.get('synonyms', [])]
        by_name = {k for k, e in groups.items() for n in e['synonyms'] if _key(n) in {_key(x) for x in known}}
        if hit:
            key = f"cid:{hit['cid']}"
        elif len(by_name) == 1:
            key = by_name.pop()
        elif s['inchikey']:
            key = f"inchikey:{s['inchikey']}"
        else:
            key = f"lab:{s['lab_id'].split('_')[2]}"
        e = groups.setdefault(key, {'label': None, 'name': hit['name'] if hit else (s['pubchem_name'] or s['lab_id'].split('_')[2]),
                                    'pubchem_cid': hit['cid'] if hit else None,
                                    'formula': (hit or {}).get('formula') or s['formula'],
                                    'inchikey': (hit or {}).get('inchikey') or s['inchikey'], 'cas': [], 'catalog': [],
                                    'grades': [], 'notes': [], 'ghs': '', 'synonyms': [], 'found_in': [], 'matched': set()})
        if s['sequence']:
            e['sequence'] = s['sequence']
        if s['sequence_type']:
            e['sequence_type'] = s['sequence_type']
        if s['bigsmiles']:
            e['bigsmiles'] = s['bigsmiles']
            if s['mn']:
                e['number_average_molecular_weight'] = s['mn']
        for syn in [part, *s['labels'], s['pubchem_name']]:
            if syn and syn not in e['synonyms']:
                e['synonyms'].append(syn)
        if s['upload'] not in e['found_in']:
            e['found_in'].append(s['upload'])
        e['matched'].add('pubchem' if hit else ('sequence' if s['sequence'] else 'project'))
    # labels: kept from the previous registry; else the PubChem name
    out, used = {}, set()
    for e in groups.values():
        lab = old_label.get(e['pubchem_cid']) \
            or next((old_by_name[n.lower()] for n in [e['name'], *e['synonyms']] if n.lower() in old_by_name), None) \
            or e['name']
        while lab in used:
            lab += ' (2)'
        used.add(lab)
        matched = e.pop('matched')
        identity = e['pubchem_cid'] or e.get('sequence') or e.get('bigsmiles')
        review = not identity or not (matched & {'cas and name', 'same CAS', 'pubchem', 'sequence', 'project'})
        e.pop('label')
        entry = {k: v for k, v in e.items() if v not in (None, '', [])}
        kept = (old or {}).get(lab, {}).get('synonyms', [])          # synonyms added by hand stay
        entry['synonyms'] = sorted(set(entry.get('synonyms', [])) | set(kept) | ({e['name']} - {lab}) - {lab})
        if not entry['synonyms']:
            entry.pop('synonyms')
        entry['matched_by'] = sorted(matched)
        if review:
            entry['review'] = True
        out[lab] = entry
    out = dict(sorted(out.items(), key=lambda kv: kv[0].lower()))
    FULL.write_text(HEADER + yaml.safe_dump(out, sort_keys=False, allow_unicode=True, width=120))
    used = {k: e for k, e in out.items() if any('inventory' not in w for w in e['found_in'])}
    OUT.write_text(HEADER.replace('# Registry of unique chemicals', '# Registry of the chemicals used by PRG projects')
                   + PUBLIC_NOTE + yaml.safe_dump(used, sort_keys=False, allow_unicode=True, width=120))
    print(f'{OUT}: {len(used)} chemicals used by projects')
    n_rev = sum(1 for e in out.values() if e.get('review'))
    print(f'{FULL}: {len(out)} chemicals ({sum(1 for e in out.values() if any("inventory" in w for w in e["found_in"]))} in an inventory), '
          f'{n_rev} to review')


if __name__ == '__main__':
    main(sys.argv[1:])
