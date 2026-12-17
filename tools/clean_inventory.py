"""Consolidate a site's chemical-inventory exports (one per room) into one cleaned, shareable file.

    python tools/clean_inventory.py <SITE> <YYYY-MM-DD> <export.csv> [<export.csv> ...]
    -> <inventory repo>/inventory/<SITE>_chemical_inventory_<YYYY-MM-DD>.csv

The cleaned files go into the group's private repository pozzo-research-group/PRG-chemical-inventory (readable by all
members of the organization), cloned next to this repository or at $PRG_INVENTORY_REPO; never into this public one.

The exports (e.g. the UW campus chemical inventory, "CampusInvReport_Chemical_Hazard_*.csv") hold people, phone
numbers, rooms, amounts, storage codes, review dates, internal database IDs and container histories. Only these are kept:

  chemical     the name as recorded (with grade or purity text)
  cas          CAS registry number
  catalog      supplier catalog number
  ghs          GHS hazard classes
  notes        chemistry notes only (form, concentration, isotopic labeling, light or peroxide sensitivity)
  containers   how many containers of this chemical, catalog and CAS the site holds

Rows of all rooms are merged (rooms are not kept). One file per site and date: a new export gives a new file, so the
inventory is version-controlled and sites (UW, UNSW) stay apart. The exports themselves are never committed.
"""

import csv
import os
import re
import sys
from collections import OrderedDict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
INVENTORY_REPO = Path(os.environ.get('PRG_INVENTORY_REPO', REPO.parent / 'PRG-chemical-inventory'))
NEEDED = ['Chemical Name', 'CAS', 'Catalog', 'Hazard Description', 'Comment']   # the only columns read
NOTES = re.compile(r'solution|in water|deuterated|light sensitive|peroxide|oxidizer|nonflammable|=\s*\d+\s*%|grade', re.I)
DATE = re.compile(r'\d{1,2}/\d{1,2}/\d{2,4}|\b(19|20)\d\d\b|opened|bottle|jug|coa|eh&?s|rebrand', re.I)


def ghs(hazard):
    text = hazard.split('GHS Categories:', 1)[-1].strip() if 'GHS Categories:' in hazard else ''
    return '' if text.lower().startswith('no identified') else text


def notes(comment):
    return '; '.join(n.strip() for n in re.split(r'\n+', comment) if n.strip() and NOTES.search(n) and not DATE.search(n))


def main(site, date, exports):
    if not re.fullmatch(r'[A-Z][A-Z0-9]{1,15}', site) or not re.fullmatch(r'\d{4}-\d\d-\d\d', date):
        sys.exit('SITE is capitals (e.g. UW, UNSW); the date is YYYY-MM-DD')
    merged = OrderedDict()
    n_rows = 0
    for path in exports:
        rows = list(csv.DictReader(open(path, encoding='utf-8-sig', errors='replace')))
        missing = [c for c in NEEDED if c not in (rows[0] if rows else {})]
        if missing:
            sys.exit(f'{path}: columns {missing} not found')
        n_rows += len(rows)
        for r in rows:
            name = re.sub(r'\s+', ' ', r['Chemical Name']).strip()
            cas = r['CAS'].strip().strip('="').strip()
            cat = r['Catalog'].strip()
            key = (name.upper(), cas, cat.upper())
            m = merged.setdefault(key, {'chemical': name, 'cas': cas, 'catalog': cat, 'ghs': '', 'notes': set(), 'containers': 0})
            m['containers'] += 1
            g = ghs(r['Hazard Description'])
            if len(g) > len(m['ghs']):
                m['ghs'] = g
            if notes(r['Comment']):
                m['notes'].add(notes(r['Comment']))
    if not (INVENTORY_REPO / '.git').exists():
        raise SystemExit(f'{INVENTORY_REPO}: clone pozzo-research-group/PRG-chemical-inventory there, or set PRG_INVENTORY_REPO')
    out = INVENTORY_REPO / 'inventory' / f'{site}_chemical_inventory_{date}.csv'
    out.parent.mkdir(exist_ok=True)
    with open(out, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['chemical', 'cas', 'catalog', 'ghs', 'notes', 'containers'])
        w.writeheader()
        for m in sorted(merged.values(), key=lambda m: m['chemical'].upper()):
            w.writerow({**m, 'notes': '; '.join(sorted(m['notes']))})
    print(f'{out}: {len(merged)} chemicals (by name, CAS and catalog) from {n_rows} containers in {len(exports)} export(s)')


if __name__ == '__main__':
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
