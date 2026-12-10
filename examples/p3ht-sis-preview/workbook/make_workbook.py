"""Write P3HT_campaign.xlsx: the P3HT/SIS film series as a student would have recorded it in the
campaign workbook (docs/SPREADSHEET.md), instead of the legacy tables the translator had to decode.

The values come from the translated upload (examples/p3ht-sis-preview/upload, built by
tools/build_upload.py), so the workbook holds exactly the published facts. Run from this folder:

    python make_workbook.py ../upload
"""

import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'tools'))
from prg_eln import workbook as wbk  # noqa: E402

UP = Path(sys.argv[1])
ESI = '../../../Background Docs/2024_SoftMatter_Scheiwiller_P3HT-SIS-Elastomer-Blends/data/RSC-ESI-d4sm00495g1_RawData'


def load(p):
    return yaml.safe_load(open(p))['data']


campaign = [
    ('project', 'P3HT'), ('campaign', 'RRa-P3HT-SIS-films'),
    ('title', 'Morphology of RRa-P3HT / SIS heat-pressed films'),
    ('goal', 'Determine how regio-random P3HT loading and press temperature change the nanostructure of '
             'PS-PI-PS elastomer films (SAXS and USAXS).'),
    ('readme', '../project/README.md'), ('files_folder', ESI), ('publication_doi', '10.1039/d4sm00495g'),
    ('related_data', ''),
]
chemicals = [
    dict(key='RRa-P3HT', substance='RRa-P3HT', supplier='RiekeMetals', product='4007', grade='Mn 63 kg/mol, D 2.4',
         pubchem_name='', notes='Regio-random poly(3-hexylthiophene). Supplier GPC and NMR in ESI Fig. S2/S3.',
         issue='Lot, date received and storage not recorded.'),
    dict(key='SIS', substance='PS-PI-PS', supplier='Aldrich', grade='22 wt% styrene',
         notes='Polystyrene-block-polyisoprene-block-polystyrene; Mw 217 kDa, Mn 150.2 kDa by GPC (ESI Fig. S1).',
         issue='Catalog number, lot, date received and storage not recorded.'),
    dict(key='chloroform', substance='chloroform', supplier='FisherChemical', pubchem_name='chloroform'),
]
instruments = [
    dict(key='xeuss', name='Xenocs Xeuss 3.0 SAXS/USAXS (UW)', id_descriptor='Xeuss-3.0',
         manufacturer='Xenocs (Grenoble, France)', model='Xeuss 3.0', time_zone='America/Los_Angeles'),
    dict(key='press', name='Geo Knight D16 Digital Combo Swing-Away Press', id_descriptor='GeoKnight-D16',
         manufacturer='Geo Knight & Co (Brockton, MA)', model='D16'),
    dict(key='hotplate', name='Laboratory hot plate', id_descriptor='hot-plate', notes='Model not recorded.'),
]
protocols = [
    dict(key='cast', name='Solution casting of blend films', descriptor='blend-film-solution-cast', version='1.0',
         description='Co-dissolve and cast from chloroform (Scheiwiller et al. 2024, section 2b).',
         reference='https://doi.org/10.1039/d4sm00495g'),
    dict(key='press3', name='Radial 3-press of cast films', descriptor='heat-pressed-blend-film-radial', version='1.0',
         description='Three radial heat presses; press temperature is a design variable.',
         reference='https://doi.org/10.1039/d4sm00495g'),
]
steps = [
    dict(protocol='cast', step='Co-dissolve CP and PS-PI-PS in chloroform', action='mix/stir', temperature_C=50),
    dict(protocol='cast', step='Pour onto borosilicate watch glass on hot plate', action='cast/coat/deposit', temperature_C=50),
    dict(protocol='cast', step='Slow evaporation under loose Al foil', action='dry/evaporate', duration_min=60),
    dict(protocol='cast', step='Peel film; dry in fume hood overnight', action='dry/evaporate', comment='overnight'),
    dict(protocol='press3', step='Press 1 in 15 mm circular shim (254 um)', action='press', duration_min=5),
    dict(protocol='press3', step='Cut and restack', action='cut/stack'),
    dict(protocol='press3', step='Press 2', action='press', duration_min=5),
    dict(protocol='press3', step='Cut and restack', action='cut/stack'),
    dict(protocol='press3', step='Press 3', action='press', duration_min=15),
    dict(protocol='press3', step='Cool slowly to room temperature', action='cool', duration_min=60),
]
runs = [dict(key='cast', descriptor='solution-cast', date='2023-08-16', protocol='cast', mode='manual',
             operator='S. C. Scheiwiller', instruments='hotplate', materials='chloroform', notes='Solution casting of all films',
             issue='Synthesis date not recorded; earliest documented date of the series used.')]
for t in (110, 150, 250):
    runs.append(dict(key=f'press{t}', descriptor=f'heat-press-{t}C', date='2023-08-16', protocol='press3',
                     mode='manual', operator='S. C. Scheiwiller', instruments='press', group=f'Pressed {t} °C',
                     notes=f'Radial 3-press at {t} C',
                     deviation='Sample table lists a 30 min rest; the paper states 60 min cooling.'))

samples, measurements = [], []
by_path = {}
for f in sorted((UP / 'samples').glob('*.archive.yaml')):
    by_path[f'samples/{f.name}'] = load(f)
def pv(s):
    """A sample's parameters as {name: value or text} (rule G10)."""
    return {p['name']: p.get('value', p.get('text_value')) for p in s.get('parameters', [])}


# workbook column (parameter name [unit]) -> parameter name in the translator's upload
DESIGN = {'role of PS-PI-PS': 'role of PS-PI-PS', 'role of chloroform': 'role of chloroform',
          'role of RRa-P3HT': 'role of RRa-P3HT', 'mass fraction of RRa-P3HT': 'mass fraction of RRa-P3HT',
          'mode (press)': 'mode (press)', 'temperature (press) [degC]': 'temperature (press)',
          'duration (press 1) [minute]': 'duration (press 1)', 'duration (press 2) [minute]': 'duration (press 2)',
          'duration (press 3) [minute]': 'duration (press 3)', 'duration (rest) [minute]': 'duration (rest)'}
for path, s in by_path.items():
    p = pv(s)
    t = p.get('temperature (press)')
    castfilm = s['kind'] == 'intermediate'
    loc = s.get('location', {})
    row = {'run': 'cast' if (t is None or castfilm) else f'press{int(t)}', 'sample_label': s['sample_label'],
           'kind': s['kind'], 'holder': loc.get('container', ''), 'position': loc.get('position', '')}
    for col, name in DESIGN.items():
        row[col] = p.get(name, '')
    for c in s.get('components', []):
        key = 'RRa-P3HT' if 'P3HT' in c['name'] else 'SIS'
        row[f'amount {key} [wt%]'] = round(100 * c['mass_fraction'], 4)
    row['amount_source'] = 'translated'
    for a in s.get('aliases', []):
        row.setdefault(f'alias {a["scheme"]}', a['value'])   # one per type in the workbook
    if s.get('derived_from'):
        parent = s['derived_from'][0].split('/samples/')[1].split('.archive')[0]
        row['derived_from'] = by_path[f'samples/{parent}.archive.yaml']['sample_label']
    row['notes'] = s.get('description', '')
    samples.append(row)

for f in sorted((UP / 'measurements').glob('*.archive.yaml')):
    m = load(f)
    label = m['samples'][0]['lab_id'].split('_')[2]
    t = next(pv(s).get('temperature (press)') for s in by_path.values() if s['sample_label'] == label)
    src = m['data_file'].split('/')[-1]
    root = (HERE / ESI).resolve()
    series = root / ('SAXS_solid/Radially_Aligned/RRa-P3HT' if m['technique'] == 'SAXS' else 'USAXS_solid/150_RRa_P3HT')
    folder = m['data_file'].split('/')[-2]   # the translator kept the source subfolder (spaces -> _)
    hits = [p for p in series.rglob(src) if m['technique'] == 'USAXS' or p.parent.name.replace(' ', '_') == folder]
    assert len(hits) == 1, (src, hits)
    measurements.append(dict(
        sample=label, technique=m['technique'], instrument='xeuss', file=hits[0].relative_to(root).as_posix(),
        date='' if m.get('datetime') else '2023-08-16', holder_position=m.get('holder_position', ''),
        data_reduction=m.get('data_reduction', ''), group='As cast' if t is None else f'Pressed {int(t)} °C',
        issue='' if m.get('datetime') else 'Measurement date not in the file; series date used.'))

design = list(DESIGN)
extra = sorted({k for r in samples for k in r if k.startswith(('amount ', 'alias '))})
sheets = {
    'campaign': (['field', 'value'], [{'field': f, 'value': v} for f, v in campaign]),
    'chemicals': (wbk.COLUMNS['chemicals'], chemicals),
    'instruments': (wbk.COLUMNS['instruments'], instruments),
    'protocols': (wbk.COLUMNS['protocols'], protocols),
    'steps': (wbk.COLUMNS['steps'], steps),
    'runs': (wbk.COLUMNS['runs'], runs),
    'samples': (wbk.COLUMNS['samples'] + design + extra + wbk.SAMPLE_TAIL, samples),
    'measurements': (wbk.COLUMNS['measurements'], measurements),
}
print('wrote', wbk.write(HERE / 'P3HT_campaign.xlsx', sheets))
