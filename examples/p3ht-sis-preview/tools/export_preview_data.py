"""Export the NOMAD-processed archives into one compact JSON for the preview page.

Usage:
    python export_preview_data.py <upload dir> <processed dir> <out json>
"""

import json
import math
import sys
from pathlib import Path

upload, processed, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])

GROUP = {
    'PRGSubstance': 'substance', 'PRGInstrument': 'instrument', 'PRGProtocol': 'protocol',
    'PRGSampleSet': 'sampleset', 'P3HTFilmSample': 'sample', 'PRGSample': 'sample', 'PRGSynthesisRun': 'run',
    'ScatteringCurveMeasurement': 'measurement', 'PRGCampaign': 'campaign',
}
# display conversions for stored SI / schema units
UNITS = {
    'temperature': ('°C', lambda v: v - 273.15), 'press_temperature': ('°C', None),
    'duration': ('min', lambda v: v / 60), 'press_time_1': ('min', None), 'press_time_2': ('min', None),
    'press_time_3': ('min', None), 'rest_time': ('min', None),
    'sample_detector_distance': ('m', None), 'wavelength': ('Å', lambda v: v * 1e10),
    'exposure_time': ('s', None), 'number_average_molecular_weight': ('kg/mol', None),
    'molar_mass': ('g/mol', None), 'molecular_mass': ('Da', None), 'monoisotopic_mass': ('Da', None),
}
SKIP = {'m_def', 'q', 'intensity', 'intensity_uncertainty', 'figures', 'fill_archive_from_datafile'}


def mainfile_of(ref):
    if isinstance(ref, str) and ref.startswith('../upload/raw/'):
        return ref[len('../upload/raw/'):].split('#')[0]
    return None


def clean(v, key=None):
    if isinstance(v, dict):
        return {k: clean(x, k) for k, x in v.items() if k not in SKIP}
    if isinstance(v, list):
        return [clean(x, key) for x in v]
    if isinstance(v, float):
        unit, conv = UNITS.get(key, (None, None))
        val = conv(v) if conv else v
        val = round(val, 4) if abs(val) < 1e4 else val
        return {'v': val, 'u': unit} if unit else val
    if isinstance(v, str) and mainfile_of(v):
        return {'ref': mainfile_of(v)}
    return v


def downsample(q, i, n=140):
    pts = [(a, b) for a, b in zip(q, i) if a and b and a > 0 and b > 0]
    if len(pts) <= n:
        return pts
    lq0, lq1 = math.log(pts[0][0]), math.log(pts[-1][0])
    targets = [math.exp(lq0 + (lq1 - lq0) * k / (n - 1)) for k in range(n)]
    res, j = [], 0
    for t in targets:
        while j < len(pts) - 1 and pts[j][0] < t:
            j += 1
        if not res or res[-1] != pts[j]:
            res.append(pts[j])
    return [(round(a, 6), float(f'{b:.5g}')) for a, b in res]


entries = []
_summary = json.loads((processed / '_validation_summary.json').read_text())
summary = {s['file']: s for s in (_summary['entries'] if isinstance(_summary, dict) else _summary)}
for f in sorted(processed.glob('*.json')):
    if f.name.startswith('_') or '.nxs.' in f.name:
        continue
    rel = f.name[:-5].replace('__', '/')
    a = json.loads(f.read_text())
    data = a.get('data', {})
    section = (data.get('m_def') or '').split('.')[-1] or 'Schema package'
    e = {
        'id': rel,
        'section': section,
        'group': GROUP.get(section, 'schema'),
        'name': data.get('name') or a.get('definitions', {}).get('name') or rel,
        'lab_id': data.get('lab_id'),
        'data': clean(data),
        'yaml': (upload / rel).read_text(),
        'eln': a.get('results', {}).get('eln'),
        'elements': a.get('results', {}).get('material', {}).get('elements'),
        'status': summary.get(rel, {}).get('status'),
    }
    wf = a.get('workflow2')
    if wf:
        e['workflow'] = {
            'inputs': [mainfile_of(x.get('section')) for x in wf.get('inputs', [])],
            'outputs': [mainfile_of(x.get('section')) for x in wf.get('outputs', [])],
            'tasks': len(wf.get('tasks', [])),
        }
    if 'q' in data:
        e['curve'] = downsample(data['q'], data['intensity'])
        e['n_points'] = len(data['q'])
    elif data.get('data_file', '').endswith('.dat'):  # v0.2+: curve lives in NXcanSAS; read the export
        sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'tools'))
        from prg_eln.nxcansas import read_xsact
        _, _, q, i, _ = read_xsact(upload / data['data_file'])
        e['curve'] = downsample(list(q), list(i))
        e['n_points'] = len(q)
    if section == 'Schema package' or rel.startswith('schema/'):
        defs = a.get('definitions', {})
        e['sections'] = [s.get('name') for s in defs.get('section_definitions', [])]
    entries.append(e)

out.write_text(json.dumps({'entries': entries}, separators=(',', ':'), ensure_ascii=False))
print(len(entries), 'entries,', round(out.stat().st_size / 1024), 'KB ->', out)
