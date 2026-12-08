"""PRG lab identifiers: mint and check them (data rule G1, docs/rules/README.md).

    sample       PRG_<PROJECT>_<descriptor>_<YYYYMMDD>            date the sample was made
    run          PRG_<PROJECT>_RUN_<descriptor>_<YYYYMMDD>        date the run started
    measurement  PRG_<PROJECT>_<TECHNIQUE>_<descriptor>_<YYYYMMDD> date measured
    analysis     PRG_<PROJECT>_ANALYSIS_<descriptor>_<YYYYMMDD>   date of the analysis (or its data)
    sample set   PRG_<PROJECT>_SET_<descriptor>
    campaign     PRG_<PROJECT>_CAMP_<descriptor>
    substance    PRG_SUB_<substance>_<supplier>-<product>_<lot>   group-wide; unknown parts omitted
    instrument   PRG_INS_<descriptor>                             group-wide
    protocol     PRG_PROT_<descriptor>_v<version>                 group-wide

Underscores separate the parts; hyphens only appear inside a part, so every ID splits cleanly
on '_'. A '-2', '-3' ... suffix on the descriptor keeps IDs unique. <PROJECT> must be registered
in schema/projects.yaml (4-16 capitals or digits).
"""

import datetime as _dt
import re
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
PROJECTS = yaml.safe_load(open(REPO / 'schema/projects.yaml'))
RESERVED = {'SUB', 'INS', 'PROT', 'RUN', 'SET', 'CAMP', 'ANALYSIS'}
PROJECT_CODE = r'[A-Z0-9]{4,16}'          # 4-16 capitals or digits
_bad = [c for c in PROJECTS if not re.fullmatch(PROJECT_CODE, str(c)) or c in RESERVED]
if _bad:
    raise ValueError(f'schema/projects.yaml: invalid project codes {_bad} (4-16 capitals or digits, not reserved)')

_PART = r'[A-Za-z0-9][A-Za-z0-9.+-]*'
PATTERNS = {
    'sample': re.compile(rf'^PRG_(?P<project>{PROJECT_CODE})_(?P<descriptor>{_PART})_(?P<date>\d{{8}})$'),
    'run': re.compile(rf'^PRG_(?P<project>{PROJECT_CODE})_RUN_(?P<descriptor>{_PART})_(?P<date>\d{{8}})$'),
    'measurement': re.compile(rf'^PRG_(?P<project>{PROJECT_CODE})_(?P<technique>[A-Z0-9-]+)_(?P<descriptor>{_PART})_(?P<date>\d{{8}})$'),
    'analysis': re.compile(rf'^PRG_(?P<project>{PROJECT_CODE})_ANALYSIS_(?P<descriptor>{_PART})_(?P<date>\d{{8}})$'),
    'set': re.compile(rf'^PRG_(?P<project>{PROJECT_CODE})_SET_(?P<descriptor>{_PART})$'),
    'campaign': re.compile(rf'^PRG_(?P<project>{PROJECT_CODE})_CAMP_(?P<descriptor>{_PART})$'),
    'substance': re.compile(rf'^PRG_SUB_(?P<substance>{_PART})_(?P<source>{_PART})(_(?P<lot>{_PART}))?$'),
    'instrument': re.compile(rf'^PRG_INS_(?P<descriptor>{_PART})$'),
    'protocol': re.compile(rf'^PRG_PROT_(?P<descriptor>{_PART})_v(?P<version>[0-9][0-9.]*)$'),
}


def part(text):
    """Make free text safe for one ID part: spaces and underscores become hyphens, other
    characters outside [A-Za-z0-9.+-] are dropped."""
    s = re.sub(r'[\s_/]+', '-', str(text).strip())
    s = re.sub(r'[^A-Za-z0-9.+-]', '', s)
    s = re.sub(r'-{2,}', '-', s).strip('-.')
    if not s:
        raise ValueError(f'nothing left of {text!r} for an ID part')
    return s


def ymd(date):
    """'YYYYMMDD' from a date, datetime, 'YYYY-MM-DD...' or 'YYYYMMDD' string."""
    if isinstance(date, (_dt.date, _dt.datetime)):
        return date.strftime('%Y%m%d')
    s = str(date).strip()
    if re.fullmatch(r'\d{8}', s):
        return s
    m = re.match(r'(\d{4})-(\d{2})-(\d{2})', s)
    if not m:
        raise ValueError(f'not a date: {date!r}')
    return ''.join(m.groups())


def check(kind, lab_id):
    """Return the parsed parts of an ID, or raise ValueError."""
    m = PATTERNS[kind].match(lab_id)
    if not m:
        raise ValueError(f'{lab_id!r} is not a valid {kind} ID')
    d = m.groupdict()
    if 'project' in d and d['project'] not in PROJECTS:
        raise ValueError(f'project {d["project"]!r} is not registered in schema/projects.yaml')
    return d


def substance_id(substance, supplier, product=None, lot=None):
    src = part(supplier) + (f'-{part(product)}' if product else '')
    return check_ret('substance', '_'.join(['PRG_SUB', part(substance), src] + ([part(lot)] if lot else [])))


def instrument_id(descriptor):
    return check_ret('instrument', f'PRG_INS_{part(descriptor)}')


def protocol_id(descriptor, version):
    return check_ret('protocol', f'PRG_PROT_{part(descriptor)}_v{version}')


def check_ret(kind, lab_id):
    check(kind, lab_id)
    return lab_id


class Minter:
    """Mints project-scoped IDs and keeps them unique within one build."""

    def __init__(self, project):
        if project not in PROJECTS or project in RESERVED:
            raise ValueError(f'register project {project!r} in schema/projects.yaml first')
        self.project = project
        self.used = set()

    def _unique(self, kind, make):
        k, lab_id = 1, make('')
        while lab_id in self.used:
            k += 1
            lab_id = make(f'-{k}')
        check(kind, lab_id)
        self.used.add(lab_id)
        return lab_id

    def sample(self, descriptor, date):
        d, day = part(descriptor), ymd(date)
        return self._unique('sample', lambda sfx: f'PRG_{self.project}_{d}{sfx}_{day}')

    def run(self, descriptor, date):
        d, day = part(descriptor), ymd(date)
        return self._unique('run', lambda sfx: f'PRG_{self.project}_RUN_{d}{sfx}_{day}')

    def measurement(self, technique, descriptor, date):
        t, d, day = part(technique).upper(), part(descriptor), ymd(date)
        return self._unique('measurement', lambda sfx: f'PRG_{self.project}_{t}_{d}{sfx}_{day}')

    def analysis(self, descriptor, date):
        d, day = part(descriptor), ymd(date)
        return self._unique('analysis', lambda sfx: f'PRG_{self.project}_ANALYSIS_{d}{sfx}_{day}')

    def sample_set(self, descriptor):
        d = part(descriptor)
        return self._unique('set', lambda sfx: f'PRG_{self.project}_SET_{d}{sfx}')

    def campaign(self, descriptor):
        d = part(descriptor)
        return self._unique('campaign', lambda sfx: f'PRG_{self.project}_CAMP_{d}{sfx}')
