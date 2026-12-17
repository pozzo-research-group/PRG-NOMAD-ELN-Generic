"""Shared quantity terms for parameters (schema/parameters.yaml, rule G10).

    from prg_eln.vocabulary import parameter_name, check_parameter
    parameter_name('radius', 'particles', 'volume-weighted', 'mean')  # 'radius of particles (mean, volume-weighted)'
    check_parameter({'quantity': 'pH', 'name': 'pH', 'value': 8.0})  # [] when the parameter is fine
"""

from functools import lru_cache
from pathlib import Path

import yaml

FILE = Path(__file__).resolve().parents[2] / 'schema/parameters.yaml'
STATISTICS = ('mean', 'median', 'mode', 'standard deviation', 'variance', 'skewness', 'kurtosis',
              'minimum', 'maximum', 'dispersity')


@lru_cache(maxsize=1)
def terms():
    """{quantity term: entry} from schema/parameters.yaml."""
    return yaml.safe_load(FILE.read_text())


def parameter_name(quantity, subject=None, condition=None, statistic=None):
    """The label of a parameter: '<quantity> of <subject> (<statistic>, <condition>)', parts omitted when blank."""
    name = f'{quantity} of {subject}' if subject else quantity
    extra = ', '.join(x for x in (statistic, condition) if x)
    return f'{name} ({extra})' if extra else name


@lru_cache(maxsize=None)
def _dimension(unit):
    import pint  # comes with nomad-lab
    return pint.UnitRegistry().Quantity(1, unit).dimensionality


def _expected_unit(term_unit, statistic):
    if statistic in ('skewness', 'kurtosis', 'dispersity'):
        return ''
    if statistic == 'variance' and term_unit not in ('', 'any', 'text'):
        return f'({term_unit})**2'
    return term_unit


def check_parameter(p):
    """Problems with one parameter dict against schema/parameters.yaml (empty list when fine)."""
    q, label = p.get('quantity'), p.get('name') or p.get('quantity')
    if not q:
        return [f'parameter {label!r} has no quantity (a term from schema/parameters.yaml)']
    term = terms().get(q)
    if term is None:
        return [f'parameter {label!r}: quantity {q!r} is not in schema/parameters.yaml (add the term there or use a listed one)']
    problems = []
    subject, statistic = p.get('subject'), p.get('statistic')
    need = term.get('subject', 'optional')
    if need == 'required' and not subject:
        problems.append(f'parameter {label!r}: quantity {q!r} needs a subject (what it is of)')
    if need == 'none' and subject:
        problems.append(f'parameter {label!r}: quantity {q!r} takes no subject (use condition)')
    from .substances import subject_problem
    if subject and subject_problem(subject):
        problems.append(f'parameter {label!r}: {subject_problem(subject)}')
    if statistic and statistic not in STATISTICS:
        problems.append(f'parameter {label!r}: statistic {statistic!r} is not one of {", ".join(STATISTICS)}')
    want_name = parameter_name(q, subject, p.get('condition'), statistic)
    if p.get('name') != want_name:
        problems.append(f'parameter {label!r}: name should be {want_name!r} (built from quantity, subject, condition, statistic)')
    want = _expected_unit(term['unit'], statistic)
    if want == 'text':
        if p.get('value') is not None:
            problems.append(f'parameter {label!r} is text: put it in text_value, not value')
        return problems
    if p.get('value') is None:
        return problems + ([] if p.get('text_value') else [f'parameter {label!r} has no value'])
    unit = p.get('unit') or ''
    if want == 'any':
        return problems
    if not want:
        return problems + ([f'parameter {label!r} takes no unit (got {unit!r})'] if unit else [])
    if not unit:
        return problems + [f'parameter {label!r} needs a unit of the same kind as {want!r}']
    try:
        if _dimension(unit) != _dimension(want):
            problems.append(f'parameter {label!r}: unit {unit!r} is not of the same kind as {want!r}')
    except Exception:  # noqa: BLE001 (pint raises several error types for unknown units)
        problems.append(f'parameter {label!r}: unit {unit!r} is not a pint unit')
    return problems


def parse_parameter_name(name):
    """The fields of a parameter name, or None if it does not start with a listed term:
    'radius of particles (mean, volume-weighted)' -> {'quantity': 'radius', 'subject': 'particles',
    'statistic': 'mean', 'condition': 'volume-weighted'}. Inverse of parameter_name()."""
    for q in sorted(terms(), key=len, reverse=True):          # longest first: 'radius of gyration' before 'radius'
        if name != q and not name.startswith((q + ' of ', q + ' (')):
            continue
        rest, subject, extra = name[len(q):], None, None
        if rest.endswith(')') and ' (' in rest:
            rest, extra = rest[:rest.index(' (')], rest[rest.index(' (') + 2:-1]
        if rest.startswith(' of '):
            subject = rest[4:]
        elif rest:
            continue
        statistic, condition = None, extra
        if extra:
            head, _, tail = extra.partition(', ')
            if head in STATISTICS:
                statistic, condition = head, tail or None
        if parameter_name(q, subject, condition, statistic) == name:
            return {'quantity': q, 'subject': subject, 'condition': condition, 'statistic': statistic}
    return None


def parse_column(header):
    """A workbook column 'molar concentration of HAuCl4 [mM]' -> (name, fields, unit), or None if the header is
    not a parameter name. The unit in brackets is optional (none for text and dimensionless terms)."""
    import re
    m = re.match(r'^\s*(.+?)\s*(?:\[([^\]]*)\])?\s*$', header)
    fields = parse_parameter_name(m.group(1)) if m else None
    return (m.group(1), fields, (m.group(2) or '').strip()) if fields else None
