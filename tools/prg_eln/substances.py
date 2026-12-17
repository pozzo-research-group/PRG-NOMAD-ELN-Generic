"""The group's registry of unique chemicals (schema/substances.yaml): labels, identities and synonyms.

    from prg_eln.substances import label_of, entry
    label_of('HAuCl4-trihydrate')   -> 'HAuCl4'      (a synonym resolves to the registered label)
    label_of('particles')           -> None          (not a chemical in the registry)

    python tools/prg_eln/substances.py <name or CAS> ...   where a chemical stands: used by a project, only in
                                                          the lab inventory, or new to the group (see find)

A parameter's subject that names a registered chemical is its label (rule G10), so the same chemical has one name in
every project; param() and the validator check this. Matching ignores case, spaces, hyphens and punctuation.
"""

import re
from functools import lru_cache
from pathlib import Path

import yaml

REGISTRY = Path(__file__).resolve().parents[2] / 'schema/substances.yaml'


def _key(s):
    return re.sub(r'[^a-z0-9]', '', str(s).lower())


@lru_cache(maxsize=1)
def registry():
    """{label: entry} of schema/substances.yaml ({} if there is none)."""
    return (yaml.safe_load(REGISTRY.read_text()) or {}) if REGISTRY.exists() else {}


@lru_cache(maxsize=1)
def _index():
    idx = {}
    for label, e in registry().items():
        for name in [label, e.get('name'), *(e.get('synonyms') or []), *(e.get('cas') or [])]:
            if name:
                idx.setdefault(_key(name), label)
    return idx


def label_of(name):
    """The registered label of a chemical named `name` (label, PubChem name or synonym), or None."""
    return _index().get(_key(name)) if name else None


def entry(label):
    """The registry entry of a label (dict), or None."""
    return registry().get(label)


def subject_problem(subject):
    """A message if `subject` names a registered chemical but is not its label, else None."""
    lab = label_of(subject)
    if lab and lab != subject:
        return f'subject {subject!r} is the registered chemical {lab!r} (schema/substances.yaml): use its label'
    return None


def find(name):
    """Where a chemical stands: ('project', label, entry) if a project uses it (schema/substances.yaml);
    ('inventory', label, entry) if only the lab inventory has it (full registry in the private repository
    PRG-chemical-inventory, cloned beside this one or at $PRG_INVENTORY_REPO); ('new', None, None) otherwise.
    Matching ignores case and punctuation; CAS numbers match too."""
    import os
    lab = label_of(name)
    if lab:
        return 'project', lab, entry(lab)
    full = Path(os.environ.get('PRG_INVENTORY_REPO', REGISTRY.parents[2] / 'PRG-chemical-inventory')) / 'substances.yaml'
    if full.exists():
        k = _key(name)
        for label, e in (yaml.safe_load(full.read_text()) or {}).items():
            names = [label, e.get('name'), *(e.get('synonyms') or []), *(e.get('cas') or [])]
            if k in {_key(n) for n in names if n}:
                return 'inventory', label, e
    return 'new', None, None


if __name__ == '__main__':
    import sys
    if len(sys.argv) < 2:
        sys.exit('usage: python tools/prg_eln/substances.py <chemical name or CAS> ...')
    for n in sys.argv[1:]:
        where, label, e = find(n)
        if where == 'new':
            print(f'{n!r}: new to the group (not in schema/substances.yaml'
                  f'{"" if (REGISTRY.parents[2] / "PRG-chemical-inventory").exists() else "; private inventory not cloned, so not checked"})')
            continue
        e = e or {}
        ident = (f"PubChem CID {e['pubchem_cid']}" if e.get('pubchem_cid') else
                 'sequence' if e.get('sequence') else 'BigSMILES' if e.get('bigsmiles') else 'no identity yet')
        print(f'{n!r}: {where} chemical, label {label!r} ({e.get("name")}; {ident}; CAS {", ".join(e.get("cas") or []) or "-"}'
              f'{"; marked review" if e.get("review") else ""}; found in {", ".join(e.get("found_in") or [])})')
