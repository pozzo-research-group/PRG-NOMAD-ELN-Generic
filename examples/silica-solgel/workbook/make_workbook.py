"""Write SILICA_campaign.xlsx: the automated sol-gel silica campaign as a student would have recorded
it in the campaign workbook (docs/SPREADSHEET.md) while doing the work.

Rows come straight from the published dataset (Zenodo 10.5281/zenodo.16994907): the robot's sample
table and constants file, and the instrument files. Run from this folder:

    python make_workbook.py
"""

import csv
import json
import sys
from pathlib import Path

import h5py

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'tools'))
from prg_eln import workbook as wbk  # noqa: E402
from prg_eln.batch import descriptor_from_template  # noqa: E402
from prg_eln.ids import PROJECTS  # noqa: E402
from prg_eln.nxcansas import read_xsact  # noqa: E402

DATA = ('../../../Background Docs/2025_DigitalDiscovery_Pelkie_Automated-Sol-Gel-Silica-SAXS/data/'
        'zenodo-16994907_automated-mesoporous-silica_data-and-code/automated-mesoporous-silica-main')
ROOT = (HERE / DATA).resolve()
BATCH = 'synthesis_experiment_files/batch_synthesis'
CONST = json.load(open(ROOT / BATCH / 'Mesoporous_constants_APS_batch.json'))
PAPER = 'Pelkie et al., Digital Discovery 2025'

campaign = [
    ('project', 'SILICA'), ('campaign', 'mesoporous-silica-Sobol-screen'),
    ('title', 'Automated sol-gel mesoporous silica: Sobol composition screen with SAXS/USAXS'),
    ('goal', 'Map how precursor composition (TEOS, ammonia, water, ethanol, CTAB, Pluronic F127) controls particle '
             'size, dispersity and internal mesoporous order, using an open-hardware robot with integrated X-ray scattering.'),
    ('readme', '../project/README.md'), ('files_folder', DATA), ('publication_doi', '10.1039/d5dd00274e'),
    ('related_data', 'https://doi.org/10.5281/zenodo.16994907, https://github.com/pozzo-research-group/automated-mesoporous-silica'),
]
chemicals = [
    dict(key='TEOS', substance='TEOS', supplier='Aldrich', lot=CONST['TEOS']['lot_number'],
         density_g_per_mL=CONST['TEOS']['density'], pubchem_name='tetraethyl orthosilicate', storage='Benson Jug'),
    dict(key='NH4OH', substance='ammonium hydroxide', supplier='FisherScientific', lot=CONST['ammonia']['lot_number'],
         density_g_per_mL=CONST['ammonia']['density'], pubchem_name='ammonium hydroxide',
         issue='Paper names Sigma as supplier; the robot constants file says Fisher Scientific, lot 146981. NH3 concentration not recorded.'),
    dict(key='EtOH', substance='ethanol', supplier='DeconLabs', lot=CONST['ethanol']['lot_number'], grade='anhydrous',
         density_g_per_mL=CONST['ethanol']['density'], pubchem_name='ethanol'),
    dict(key='water', substance='water', supplier='Millipore-DirectQ', source_type='made on site',
         grade='ultra-pure, > 18 MOhm cm', density_g_per_mL=CONST['water']['density'], pubchem_name='water'),
    dict(key='CTAB', substance='CTAB', supplier='TCI', pubchem_name='cetyltrimethylammonium bromide',
         issue='Lot, date received and storage not recorded.'),
    dict(key='F127', substance='Pluronic F127', supplier='Sigma',
         issue='Lot, date received and storage not recorded.'),
]
instruments = [
    dict(key='jubilee', name='Science-Jubilee automation platform', id_descriptor='Science-Jubilee', robot='yes',
         model='Jubilee with five Digital Pipette syringe tools', documentation='https://science-jubilee.readthedocs.io/en/latest/'),
    dict(key='xeuss', name='Xenocs Xeuss 3.0 SAXS/USAXS (UW)', id_descriptor='Xeuss-3.0',
         manufacturer='Xenocs (Grenoble, France)', model='Xeuss 3.0', time_zone='America/Los_Angeles'),
    dict(key='usaxs', name='USAXS instrument, APS beamline 12-ID-E', id_descriptor='APS-12IDE-USAXS',
         facility='Advanced Photon Source (Argonne National Laboratory), beamline 12-ID-E', time_zone='America/Chicago'),
    dict(key='hotplate', name='Laboratory hot plate', id_descriptor='hot-plate', notes='Model not recorded.'),
]
protocols = [
    dict(key='stocks', name='Stock solutions for binary-surfactant sol-gel silica', descriptor='silica-solgel-stock-solutions',
         version='1.0', description=f'Manual preparation of the TEOS, CTAB and F127 stocks ({PAPER}, section 2.3).'),
    dict(key='jubilee', name='Binary-surfactant mesoporous silica on Science-Jubilee (batch mode)',
         descriptor='mesoporous-silica-Jubilee-batch', version='1.0',
         description='10 mL syntheses in septum-capped 20 mL vials at ambient conditions.',
         reference='https://doi.org/10.1021/cm1017344', code_reference='https://doi.org/10.5281/zenodo.16994907'),
]
steps = [
    dict(protocol='stocks', step='Dilute TEOS with ethanol, 1 : 1.85 by volume', action='dilute'),
    dict(protocol='stocks', step='Dissolve CTAB in water at 15 g/L with light heating', action='dissolve',
         comment='Re-heated periodically during the campaign.'),
    dict(protocol='stocks', step='Dissolve Pluronic F127 in water at 50 g/L', action='dissolve'),
    dict(protocol='stocks', step='Transfer stocks and reagents to septum-capped vials on the deck', action='transfer'),
    dict(protocol='jubilee', step='Add ethanol', action='dispense/add', tool='10 mL plastic syringe'),
    dict(protocol='jubilee', step='Add water', action='dispense/add', tool='1 mL plastic syringe'),
    dict(protocol='jubilee', step='Add ammonium hydroxide solution', action='dispense/add', tool='1 mL Hamilton glass syringe'),
    dict(protocol='jubilee', step='Add CTAB solution, rinse syringe', action='dispense/add', tool='shared 1 mL plastic syringe'),
    dict(protocol='jubilee', step='Add F127 solution, rinse syringe', action='dispense/add', tool='shared 1 mL plastic syringe'),
    dict(protocol='jubilee', step='Mix precursors by aspirate/dispense', action='mix/stir', tool='10 mL plastic syringe'),
    dict(protocol='jubilee', step='Add TEOS stock, then mix', action='dispense/add', tool='1 mL Hamilton glass syringe'),
    dict(protocol='jubilee', step='Rinse 10 mL syringe in 4 ethanol vials', action='rinse/clean', tool='10 mL plastic syringe'),
    dict(protocol='jubilee', step='Particle growth at ambient conditions', action='wait/age', duration_min=120),
]
runs = [
    dict(key='stocks', descriptor='stock-preparation', date='2025-03-29', protocol='stocks', mode='manual',
         instruments='hotplate', notes='Stock solution preparation', issue='Preparation date and operator not recorded.'),
    dict(key='robot', descriptor='Jubilee-batch-synthesis', date='2025-03-29', protocol='jubilee', mode='hybrid',
         instruments='jubilee', notes='Robotic batch synthesis on Science-Jubilee (APS campaign)',
         files=', '.join(f'{BATCH}/{n}' for n in ('2025_03_29_BatchSynthesis.ipynb', 'Mesoporous_SobolBaseline_APS_BatchMode_3_29_25.csv',
                                                  'Mesoporous_constants_APS_batch.json', 'systemconfig.json',
                                                  'Sobol_baseline_sample_generation_batchmode.ipynb')),
         code_version='automated-mesoporous-silica (Zenodo 10.5281/zenodo.16994907)',
         issue='Run log with per-sample times and dispensed volumes not archived; volumes are the planned values.'),
]

STOCKS = {'TEOS': 'TEOS-in-EtOH-1to1.85', 'CTAB': 'CTAB-aq-15mgmL', 'F127': 'F127-aq-50mgmL'}
samples = [
    {'run': 'stocks', 'sample_label': STOCKS['TEOS'], 'kind': 'stock', 'amount TEOS [volume fraction]': round(1 / 2.85, 4),
     'amount EtOH [volume fraction]': round(1.85 / 2.85, 4), 'amount_source': 'translated',
     'notes': 'TEOS diluted with ethanol 1:1.85 by volume; two vials on the deck.'},
    {'run': 'stocks', 'sample_label': STOCKS['CTAB'], 'kind': 'stock', 'amount CTAB [mg/mL]': 15, 'amount water [uL]': 'balance',
     'amount_source': 'translated', 'notes': 'Dissolved with light heating; re-heated and swapped every two samples.'},
    {'run': 'stocks', 'sample_label': STOCKS['F127'], 'kind': 'stock', 'amount F127 [mg/mL]': 50, 'amount water [uL]': 'balance',
     'amount_source': 'translated', 'notes': 'Three vials on the deck.'},
]
template = PROJECTS['SILICA']['descriptor']
COLUMN = {n: n + (' [mg/mL]' if n.startswith('mass concentration') else '') for n in (
    'volume fraction of TEOS', 'volume fraction of ammonium hydroxide', 'volume fraction of water',
    'volume fraction of ethanol', 'mass concentration of CTAB', 'mass concentration of Pluronic F127')}
table = list(csv.DictReader(open(ROOT / 'sample_composition_information.csv')))
planned = {r['uuid']: r for r in csv.DictReader(open(ROOT / BATCH / 'Mesoporous_SobolBaseline_APS_BatchMode_3_29_25.csv'))}
CONTROL = {'2': 'ESI Fig. S2: different high-q scattering (different internal pore structure).',
           '4': 'Made about 25 samples (8.5 h) into the campaign.', '5': 'ESI Fig. S2: aggregation, sample-specific.'}
label_of = {}
for r in table:
    p = planned[r['Sample UUID']]
    # parameter name (rule G10) -> value; the workbook column adds the unit in brackets
    design = {'volume fraction of TEOS': r['TEOS volume fraction'],
              'volume fraction of ammonium hydroxide': r['Ammonium hydroxide volume fraction'],
              'volume fraction of water': r['Water volume fraction'], 'volume fraction of ethanol': r['Ethanol volume fraction'],
              'mass concentration of CTAB': r['CTAB concentration [mg/mL]'],
              'mass concentration of Pluronic F127': r['Pluronic F127 concentration [mg/mL]']}
    row = {'run': 'robot', 'kind': 'final', **{COLUMN[k]: float(v) for k, v in design.items()}, 'total_volume_mL': 10}
    if '_control_' in r['Sample Name']:
        n = r['Sample Name'].rsplit('_', 1)[1]
        row['kind'] = 'reference/control'
        row['sample_label'] = descriptor_from_template(template, design) + f'-ctrl{n}'
        row['notes'] = 'Reproducibility control. ' + CONTROL.get(n, '')
    label_of[r['Sample UUID']] = row.get('sample_label') or descriptor_from_template(template, design)
    for col, key in (('ethanol_volume', 'EtOH'), ('water_volume', 'water'), ('ammonia_volume', 'NH4OH'),
                     ('ctab_volume', STOCKS['CTAB']), ('F127_volume', STOCKS['F127']), ('teos_volume', STOCKS['TEOS'])):
        row[f'amount {key} [uL]'] = round(float(p[col]), 3)
    row['amount_source'] = 'planned'
    row['alias robot uuid'] = r['Sample UUID']
    row['alias lab label'] = r['Sample Name']
    if r['Sample reference number in manuscript']:
        row['alias publication label'] = f'Sample {r["Sample reference number in manuscript"]} in {PAPER}'
    samples.append(row)

measurements = []
for r in table:
    label = label_of[r['Sample UUID']]
    if r['Reduced USAXS filename'] != 'None':
        h5 = ROOT / 'scattering_data/usaxs_raw_data' / r['Unreduced USAXS filename']
        with h5py.File(h5) as f:
            stamp = f['entry/metadata/timeStamp'][()][0].decode()[:19]
            well = f['entry/title'][()][0].decode()
        inst_id = int(h5.stem.rsplit('_', 1)[1])
        bg = 'A2_1_2035.h5' if inst_id < 2081 else 'A3_0_c2_2108.h5' if inst_id >= 2109 else ''
        measurements.append(dict(
            sample=label, technique='USAXS', instrument='usaxs', file=f'scattering_data/usaxs_reduced_data/{r["Reduced USAXS filename"]}',
            format='columns', date=stamp, holder_position=well.split('_')[0],
            extra_files=f'scattering_data/usaxs_raw_data/{h5.name}', background=bg, group='USAXS at APS 12-ID-E',
            data_reduction='Igor Pro 8.04: background subtracted, desmeared',
            issue='Background file not in the published dataset; intensity units not stated.' if bg else
                  'Background not specified for instrument IDs 2081-2108; intensity units not stated.'))
    if r['SAXS filename'] != 'None':
        f = ROOT / 'scattering_data/SAXS_reduced_data' / r['SAXS filename']
        h = read_xsact(f)[0]
        measurements.append(dict(
            sample=label, technique='SAXS', instrument='xeuss', file=f'scattering_data/SAXS_reduced_data/{f.name}',
            holder_position=h.get('BIO_WELL', ''), background=h.get('Background', ''), group='SAXS on Xeuss 3.0',
            data_reduction='XSACT 2.10: empty-container subtracted, configurations merged'))

design_cols = list(COLUMN.values()) + ['total_volume_mL']
extra = sorted({k for r in samples for k in r if k.startswith(('amount ', 'alias '))})
sheets = {
    'campaign': (['field', 'value'], [{'field': f, 'value': v} for f, v in campaign]),
    'chemicals': (wbk.COLUMNS['chemicals'], chemicals),
    'instruments': (wbk.COLUMNS['instruments'], instruments),
    'protocols': (wbk.COLUMNS['protocols'], protocols),
    'steps': (wbk.COLUMNS['steps'], steps),
    'runs': (wbk.COLUMNS['runs'], runs),
    'samples': (wbk.COLUMNS['samples'] + design_cols + extra + wbk.SAMPLE_TAIL, samples),
    'measurements': (wbk.COLUMNS['measurements'], measurements),
}
print('wrote', wbk.write(HERE / 'SILICA_campaign.xlsx', sheets))
