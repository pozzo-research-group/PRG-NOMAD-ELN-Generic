"""Build a NOMAD upload for the automated sol-gel silica campaign (Pelkie et al., Digital Discovery 2025).

Project SILICA. A translator: it turns the published dataset (Zenodo 10.5281/zenodo.16994907:
robot sample tables, reagent constants, control notebook, Xeuss SAXS and APS USAXS files) into
PRG ELN entries. Everything not specific to these records comes from the shared toolkit
(tools/prg_eln) and core schema; this file only knows where the records are and what they mean.

  substances (with lots) -> stock preparation -> stocks -> robotic batch synthesis (Science-Jubilee)
  -> 68 samples -> USAXS at APS 12-ID-E (68) and SAXS on the Xeuss 3.0 (67) -> NXcanSAS curves

Usage:
    python build_upload.py <dataset dir (automated-mesoporous-silica-main)> <ESI pdf> <output upload dir>
"""

import csv
import json
import sys
from pathlib import Path

import h5py

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'tools'))
from prg_eln.builder import (UploadBuilder, alias, component, entry_stem, issue, link, local_time,  # noqa: E402
                             param, ref, step, subject_of, subworkflow, task, workflow)
from prg_eln.ids import Minter, instrument_id, protocol_id, substance_id  # noqa: E402
from prg_eln.nxcansas import read_columns, read_xsact, write_nxcansas, xsact_to_nxcansas  # noqa: E402

DATA, OUT = Path(sys.argv[1]), Path(sys.argv[2])
BATCH = DATA / 'synthesis_experiment_files/batch_synthesis'
SCAT = DATA / 'scattering_data'
B = UploadBuilder(OUT, translator=__file__, readme=HERE.parent / 'project/README.md', schema_upload=True,
                  generated_by='examples/silica-solgel/tools/build_upload.py from Zenodo 10.5281/zenodo.16994907.')
ID = Minter('SILICA')
core = B.core
PAPER = 'Pelkie et al., Digital Discovery 2025, 4, 3018'
XEUSS_TZ, APS_TZ = 'America/Los_Angeles', 'America/Chicago'

# The batch notebook, its sample table and its log are all dated 2025-03-29 and the ESI describes a
# 24-hour campaign, so samples are dated 2025-03-29 (the start). The run log itself is not archived.
RUN_DATE = '2025-03-29'
DATE_ISSUE = issue('missing information', 'Exact synthesis time of each sample not archived: the run log '
                   '(APS_batchSynthesis_2025_03_29.log) is not in the published dataset. The ID uses the campaign '
                   'start date; samples made after midnight date to 2025-03-30.', 'lab_id date')
PLANNED_ISSUE = issue('missing information', 'Volumes are the planned values from the robot sample table; '
                      'the dispensed volumes were logged but the log is not archived.', 'components/volume')

# The paper's ESI PDF is not copied into the upload: it is published under the journal's licence, while
# NOMAD publishes everything under CC BY 4.0. Entries cite it by the paper's DOI instead.
RUN_FILES = [B.copy(BATCH / n, f'run_files/batch_synthesis/{n}') for n in (
    '2025_03_29_BatchSynthesis.ipynb', 'Mesoporous_SobolBaseline_APS_BatchMode_3_29_25.csv',
    'Mesoporous_constants_APS_batch.json', 'systemconfig.json')]
DESIGN_FILES = [B.copy(BATCH / 'Sobol_baseline_sample_generation_batchmode.ipynb',
                       'run_files/batch_synthesis/Sobol_baseline_sample_generation_batchmode.ipynb'),
                'run_files/batch_synthesis/Mesoporous_SobolBaseline_APS_BatchMode_3_29_25.csv',
                'run_files/batch_synthesis/Mesoporous_constants_APS_batch.json']
CONST = json.load(open(BATCH / 'Mesoporous_constants_APS_batch.json'))
TARGET_ML = json.load(open(BATCH / 'systemconfig.json'))['experiment_constants']['target_volume'] / 1000  # uL -> mL

stem = entry_stem

# ----------------------------------------------------------------- inventory
def substance(sid, **d):
    return B.write(f'inventory/substances/{sid}.archive.yaml',
                   {'m_def': core('PRGSubstance'), 'name': sid, 'lab_id': sid, **d})


def pubchem(name):
    return {'m_def': 'nomad.datamodel.metainfo.basesections.PubChemPureSubstanceSection', 'name': name}


def robot_note(key):
    c = CONST[key]
    return (f'Robot constants file (Mesoporous_constants_APS_batch.json) records manufacturer '
            f'"{c["manufacturer"]}", lot "{c["lot_number"]}", stock_source "{c["stock_source"]}".')


SUB = {
    'teos': substance(substance_id('TEOS', 'Aldrich', lot=CONST['TEOS']['lot_number']),
        source_type='purchased', supplier='Sigma-Aldrich', lot_number=CONST['TEOS']['lot_number'],
        supplier_product_name='Tetraethyl orthosilicate', density=CONST['TEOS']['density'],
        provenance_note=f'Supplier from {PAPER} (section 2.1, "used as received"). ' + robot_note('TEOS'),
        pure_substance=pubchem('tetraethyl orthosilicate')),
    'nh4oh': substance(substance_id('ammonium-hydroxide', 'FisherScientific', lot=CONST['ammonia']['lot_number']),
        source_type='purchased', supplier='Fisher Scientific', lot_number=CONST['ammonia']['lot_number'],
        supplier_product_name='Ammonium hydroxide solution', density=CONST['ammonia']['density'],
        provenance_note='Supplier and lot from the robot constants file, the record written at run time. '
                        + robot_note('ammonia'),
        pure_substance=pubchem('ammonium hydroxide'),
        issues=[issue('conflict', f'The paper ({PAPER}, section 2.1) names Sigma as supplier; the robot constants '
                      'file records Fisher Scientific, lot 146981. The ID follows the run-time record.', 'supplier'),
                issue('missing information', 'NH3 concentration (grade) of the solution not recorded.', 'grade')]),
    'etoh': substance(substance_id('ethanol', 'DeconLabs', lot=CONST['ethanol']['lot_number']),
        source_type='purchased', supplier='Decon Labs', lot_number=CONST['ethanol']['lot_number'],
        supplier_product_name='Ethanol, anhydrous', grade='anhydrous', density=CONST['ethanol']['density'],
        provenance_note=f'Supplier and grade from {PAPER} (section 2.1). ' + robot_note('ethanol'),
        pure_substance=pubchem('ethanol')),
    'water': substance(substance_id('water', 'Millipore-DirectQ'),
        source_type='made on site', supplier='Millipore Direct-Q system (in-lab water purification)',
        grade='ultra-pure, resistivity > 18 MOhm cm', density=CONST['water']['density'],
        provenance_note=f'From {PAPER} (section 2.1). ' + robot_note('water'),
        pure_substance=pubchem('water')),
    'ctab': substance(substance_id('CTAB', 'TCI'),
        source_type='purchased', supplier='TCI', supplier_product_name='Cetyltrimethylammonium bromide',
        provenance_note=f'Supplier from {PAPER} (section 2.1). The robot constants file records manufacturer, '
                        'lot and source as "unknown".',
        pure_substance=pubchem('cetyltrimethylammonium bromide'),
        issues=[issue('missing information', 'Lot number, date received and storage not recorded.', 'lot_number')]),
    'f127': substance(substance_id('Pluronic-F127', 'Sigma'),
        source_type='purchased', supplier='Sigma-Aldrich', supplier_product_name='Pluronic F127',
        provenance_note=f'Supplier from {PAPER} (section 2.1). The robot constants file records manufacturer, '
                        'lot and molecular weight as "unknown". Structure: Pluronic F127 is poloxamer 407, a '
                        'PEO-PPO-PEO triblock copolymer; block lengths not recorded.',
        bigsmiles='{[][<]CCO[>][<]}{[>][<]CC(C)O[>][<]}{[>][<]CCO[>][]}',
        issues=[issue('missing information', 'Lot number, date received and storage not recorded.', 'lot_number')]),
}


def instrument(desc, name, **d):
    iid = instrument_id(desc)
    return B.write(f'inventory/instruments/{iid}.archive.yaml',
                   {'m_def': core('PRGInstrument'), 'name': name, 'lab_id': iid, **d})


INST = {
    'jubilee': instrument('Science-Jubilee', 'Science-Jubilee automation platform (lab automation deck)',
        model='Jubilee (open hardware) with five Digital Pipette syringe tools', acts_as_agent=True,
        documentation='https://science-jubilee.readthedocs.io/en/latest/',
        description='Open-hardware tool-changing motion platform. Tools in this campaign: 1 mL plastic syringe '
                    '(water), 1 mL Hamilton glass syringes (TEOS, ammonia), shared 1 mL plastic syringe '
                    '(CTAB, F127), shared 10 mL plastic syringe (ethanol, mixing, transfer).'),
    'xeuss': instrument('Xeuss-3.0', 'Xenocs Xeuss 3.0 SAXS/USAXS (UW)', manufacturer='Xenocs (Grenoble, France)',
        model='Xeuss 3.0', time_zone=XEUSS_TZ,
        description='Cu K-alpha microfocus source; SAXS/ESAXS configurations and Bonse-Hart USAXS module.'),
    'usaxs': instrument('APS-12IDE-USAXS', 'USAXS instrument, APS beamline 12-ID-E',
        facility='Advanced Photon Source (Argonne National Laboratory), beamline 12-ID-E', time_zone=APS_TZ,
        description='Bonse-Hart ultra-small-angle X-ray scattering, fly scans.'),
    'hotplate': instrument('hot-plate', 'Laboratory hot plate', description='Model not recorded.'),
}

# --------------------------------------------------------------- protocols
PREP_STEPS = [
    step('Dilute TEOS with ethanol, 1 part TEOS : 1.85 parts ethanol by volume', 'dilute',
         comment='Raises the smallest TEOS dispense to about 100 uL for precise transfers.'),
    step('Dissolve CTAB in water at 15 g/L with light heating on a hot plate', 'dissolve',
         comment='Re-heated periodically during the campaign to prevent recrystallization.'),
    step('Dissolve Pluronic F127 in water at 50 g/L', 'dissolve'),
    step('Transfer stocks, ethanol, ammonia solution and water to septum-capped 20 mL vials on the deck', 'transfer'),
]
SYNTH_STEPS = [
    step('Add ethanol', 'dispense/add', tool='10 mL plastic syringe'),
    step('Add water', 'dispense/add', tool='1 mL plastic syringe (water)'),
    step('Add ammonium hydroxide solution', 'dispense/add', tool='1 mL Hamilton glass syringe (ammonia)'),
    step('Add CTAB solution, then rinse syringe in 3 ethanol vials', 'dispense/add', tool='shared 1 mL plastic syringe'),
    step('Add Pluronic F127 solution, then rinse syringe', 'dispense/add', tool='shared 1 mL plastic syringe'),
    step('Mix precursors by aspirate/dispense cycles', 'mix/stir', tool='10 mL plastic syringe'),
    step('Add TEOS stock, then mix immediately by aspirate/dispense cycles', 'dispense/add',
         tool='1 mL Hamilton glass syringe (TEOS), then 10 mL syringe'),
    step('Rinse 10 mL syringe in 4 post-TEOS ethanol vials', 'rinse/clean', tool='10 mL plastic syringe'),
    step('Particle growth at ambient conditions, no stirring', 'wait/age', duration_s=7200,
         comment='Sample ready for measurement two hours after TEOS addition.'),
]
PROT_PREP_ID = protocol_id('silica-solgel-stock-solutions', '1.0')
PROT_PREP = B.write(f'protocols/{PROT_PREP_ID}.archive.yaml', {
    'm_def': core('PRGProtocol'), 'name': 'Stock solutions for binary-surfactant sol-gel silica',
    'lab_id': PROT_PREP_ID, 'version': '1.0', 'step_templates': PREP_STEPS,
    'description': f'Manual preparation of the TEOS, CTAB and F127 stocks ({PAPER}, section 2.3).',
})
PROT_ID = protocol_id('mesoporous-silica-Jubilee-batch', '1.0')
PROTOCOL = B.write(f'protocols/{PROT_ID}.archive.yaml', {
    'm_def': core('PRGProtocol'), 'name': 'Binary-surfactant mesoporous silica on Science-Jubilee (batch mode)',
    'lab_id': PROT_ID, 'version': '1.0', 'step_templates': SYNTH_STEPS,
    'description': f'10 mL syntheses in 20 mL septum-capped scintillation vials at ambient conditions, about '
                   f'20 min of robot time per sample ({PAPER}, sections 2.1-2.3). Composition is the design variable.',
    'literature_reference': 'https://doi.org/10.1021/cm1017344',
    'code_reference': 'https://doi.org/10.5281/zenodo.16994907',
})

# ------------------------------------------------------------------ stocks
def stock(desc, comps, description):
    sid = ID.sample(desc, RUN_DATE)
    return B.write(f'samples/stocks/{sid}.archive.yaml', {
        'm_def': core('PRGSample'), 'name': sid, 'lab_id': sid, 'sample_label': desc,
        'kind': 'stock', 'status': 'complete', 'description': description, 'components': comps,
        'issues': [issue('missing information', 'Preparation date not recorded; the ID uses the campaign start date.',
                         'lab_id date')],
    })


def comp(system, source='translated from existing records', **amounts):
    return component(system, source, **amounts)


STOCK = {
    'teos': stock('TEOS-in-EtOH-1to1.85', [comp(SUB['teos'], volume_fraction=round(1 / 2.85, 4)),
                                           comp(SUB['etoh'], volume_fraction=round(1.85 / 2.85, 4))],
                  'TEOS diluted with ethanol, 1:1.85 by volume (dilution ratio 2.85). Held in two vials on the deck.'),
    'ctab': stock('CTAB-aq-15mgmL', [comp(SUB['ctab'], mass_concentration=15.0), comp(SUB['water'])],
                  'CTAB in water, 15 mg/mL, dissolved with light heating; re-heated during the campaign. '
                  'Four vials on the deck, swapped for fresh warm solution every two samples.'),
    'f127': stock('F127-aq-50mgmL', [comp(SUB['f127'], mass_concentration=50.0), comp(SUB['water'])],
                  'Pluronic F127 in water, 50 mg/mL. Three vials on the deck.'),
}

# ------------------------------------------------------------------ samples
table = list(csv.DictReader(open(DATA / 'sample_composition_information.csv')))
planned = {r['uuid']: (i, r) for i, r in enumerate(csv.DictReader(open(BATCH / 'Mesoporous_SobolBaseline_APS_BatchMode_3_29_25.csv')))}
CONTROL_NOTES = {
    '1': 'Synthesized at the start of the campaign.', '2': 'Synthesized at the start of the campaign. '
    'ESI Fig. S2: different high-q scattering from the other controls (different internal porous structure).',
    '3': 'Synthesized at the start of the campaign.',
    '4': 'Synthesized partway through the campaign (about 25 samples, 8.5 h, after the start).',
    '5': 'Synthesized later in the campaign. ESI Fig. S2: different low-q behaviour indicating aggregation, '
         'attributed to a sample-specific discrepancy.',
}
# Design variables (paper Table 1): quantity, substance, column of the robot sample table, unit
DESIGN = [('volume fraction', 'teos', 'TEOS volume fraction', None),
          ('volume fraction', 'nh4oh', 'Ammonium hydroxide volume fraction', None),
          ('volume fraction', 'water', 'Water volume fraction', None),
          ('volume fraction', 'etoh', 'Ethanol volume fraction', None),
          ('mass concentration', 'ctab', 'CTAB concentration [mg/mL]', 'mg/mL'),
          ('mass concentration', 'f127', 'Pluronic F127 concentration [mg/mL]', 'mg/mL')]
VOLUMES = [('ethanol_volume', 'etoh'), ('water_volume', 'water'), ('ammonia_volume', 'nh4oh'),
           ('ctab_volume', 'ctab'), ('F127_volume', 'f127'), ('teos_volume', 'teos')]
# Sample descriptor = the composition, so names say what differs between samples:
#   T<TEOS vol%>-N<NH4OH solution vol%>-E<ethanol vol%>-C<CTAB mg/mL>-F<F127 mg/mL>, 2 significant
#   figures, water is the balance. Controls (one fixed composition) get -ctrl<n> in synthesis order.
LEGEND = ('Name gives the composition: T = TEOS vol%, N = ammonium hydroxide solution vol%, E = ethanol vol%, '
          'C = CTAB mg/mL, F = Pluronic F127 mg/mL; water is the balance.')


def sig2(x):
    return f'{x:.2g}'


def composition_descriptor(row):
    d = '-'.join([f"T{sig2(100 * float(row['TEOS volume fraction']))}",
                  f"N{sig2(100 * float(row['Ammonium hydroxide volume fraction']))}",
                  f"E{sig2(100 * float(row['Ethanol volume fraction']))}",
                  f"C{sig2(float(row['CTAB concentration [mg/mL]']))}",
                  f"F{sig2(float(row['Pluronic F127 concentration [mg/mL]']))}"])
    if '_control_' in row['Sample Name']:
        d += f"-ctrl{row['Sample Name'].rsplit('_', 1)[1]}"
    return d


samples = []
for row in table:
    uid, name = row['Sample UUID'], row['Sample Name']
    desc = composition_descriptor(row)
    sid = ID.sample(desc, RUN_DATE)
    order, plan = planned[uid]
    is_control = '_control_' in name
    comps = []
    for col, key in VOLUMES:
        target = STOCK[key] if key in STOCK else SUB[key]
        comps.append(comp(target, volume=round(float(plan[col]), 3), source='planned'))
    aliases = [alias('robot uuid', uid), alias('lab label', name)]
    if row['Sample reference number in manuscript']:
        aliases.append(alias('publication label', f'Sample {row["Sample reference number in manuscript"]} in {PAPER}'))
    description = 'Reproducibility control (ESI Table S1 composition). ' + CONTROL_NOTES[name.rsplit('_', 1)[1]] \
        if is_control else 'Composition chosen by constrained Sobol sampling within the bounds of Table 1.'
    issues = [DATE_ISSUE, PLANNED_ISSUE]
    if row['SAXS filename'] == 'None':
        issues.append(issue('missing information', 'No laboratory SAXS curve in the published dataset.', 'measurements'))
    path = B.write(f'samples/{sid}.archive.yaml', {
        'm_def': core('PRGSample'), 'name': sid, 'lab_id': sid, 'sample_label': desc,
        'kind': 'reference/control' if is_control else 'final', 'status': 'complete',
        'description': f'{description} {LEGEND}',
        'total_volume': TARGET_ML,
        'components': comps,
        'aliases': aliases,
        'parameters': [param(quantity=q, subject=subject_of(SUB[k]), value=float(row[col]), unit=u, role='design',
                             source='translated from existing records') for q, k, col, u in DESIGN]
                      + [param(quantity='order position', condition='planned synthesis order, 0-based row of the robot sample table',
                               value=order, role='observed', source='translated from existing records')],
        'issues': issues,
    })
    samples.append(dict(path=path, lab_id=sid, label=desc, uuid=uid, row=row))
by_uuid = {s['uuid']: s for s in samples}

SET_ID = ID.sample_set('Sobol-batch-APS-2025-03')
SET = B.write(f'samplesets/{SET_ID}.archive.yaml', {
    'm_def': core('PRGSampleSet'), 'name': 'Sobol batch, APS 2025-03 (63 compositions + 5 controls)',
    'lab_id': SET_ID, 'design_files': DESIGN_FILES,
    'purpose': '<p>Space-filling screen of the composition space (Table 1 bounds): constrained Sobol rejection '
               'sampling selected 80 valid compositions, of which 63 were synthesized in the available beam time, '
               'plus 5 reproducibility controls of one fixed composition.</p>',
    'entities': [{'reference': ref(s['path']), 'lab_id': s['lab_id']} for s in samples],
})

# -------------------------------------------------------------------- runs
PREP_ID = ID.run('stock-preparation', RUN_DATE)
PREP = B.write(f'runs/{PREP_ID}.archive.yaml', {
    'm_def': core('PRGSynthesisRun'), 'name': 'Stock solution preparation', 'lab_id': PREP_ID,
    'mode': 'manual', 'protocol': ref(PROT_PREP), 'method': 'stock preparation',
    'input_materials': [ref(SUB[k]) for k in ('teos', 'etoh', 'ctab', 'f127', 'water')],
    'instruments': [{'reference': ref(INST['hotplate'])}],
    'samples': [{'reference': ref(p)} for p in STOCK.values()],
    'steps': PREP_STEPS,
    'issues': [issue('missing information', 'Preparation date and operator not recorded.', 'datetime')],
}, workflow={'inputs': [link(stem(SUB[k]), SUB[k]) for k in ('teos', 'etoh', 'ctab', 'f127', 'water')]})

SYN_ID = ID.run('Jubilee-batch-synthesis', RUN_DATE)
syn_inputs = list(STOCK.values()) + [SUB['nh4oh'], SUB['water'], SUB['etoh']]
SYN = B.write(f'runs/{SYN_ID}.archive.yaml', {
    'm_def': core('PRGSynthesisRun'), 'name': 'Robotic batch synthesis on Science-Jubilee (APS campaign)',
    'lab_id': SYN_ID, 'mode': 'hybrid', 'protocol': ref(PROTOCOL), 'method': 'sol-gel synthesis',
    'description': 'About 24 h campaign run at the beamline from the control notebook, one sample at a time. '
                   'Hybrid: the notebook asks the operator to re-home the robot before each sample and to swap '
                   'in warm CTAB stock every two samples.',
    'input_materials': [ref(p) for p in syn_inputs],
    'instruments': [{'reference': ref(INST['jubilee'])}],
    'samples': [{'reference': ref(s['path']), 'lab_id': s['lab_id']} for s in samples],
    'steps': SYNTH_STEPS,
    'code_version': 'automated-mesoporous-silica (Zenodo 10.5281/zenodo.16994907); science-jubilee library',
    'run_files': RUN_FILES,
    'issues': [DATE_ISSUE, PLANNED_ISSUE,
               issue('missing information', 'Operator not recorded.', 'operator')],
}, workflow={'inputs': [link(stem(p), p) for p in syn_inputs]})

# ------------------------------------------------------------ measurements
# USAXS (APS): reduced curves in plain columns, unreduced fly scans as HDF5. Files are linked to
# samples through the published table (the instrument recorded only the cartridge well, e.g. 'A3_1').
# SAXS (Xeuss): XSACT exports whose header carries the robot UUID, so they link by header (rule G2).
meas = {'USAXS': [], 'SAXS': []}


def usaxs_background(inst_id):
    if inst_id < 2081:
        return 'A2_1_2035.h5'
    if inst_id >= 2109:
        return 'A3_0_c2_2108.h5'
    return None


usaxs_raw = {}
for s in samples:
    r = s['row']
    red, unred = r['Reduced USAXS filename'], r['Unreduced USAXS filename']
    if red == 'None':
        continue
    with h5py.File(SCAT / 'usaxs_raw_data' / unred) as f:
        stamp = f['entry/metadata/timeStamp'][()][0].decode()
        title = f['entry/title'][()][0].decode()
        wl = float(f['entry/instrument/monochromator/wavelength'][()][0])
        exp_id = f['entry/experiment_identifier'][()][0].decode()
    mid = ID.measurement('USAXS', s['label'], stamp[:10])
    # one folder per measurement: NOMAD warns when many parsed files share a folder
    dat = B.copy(SCAT / 'usaxs_reduced_data' / red, f'instrument_data/usaxs/{mid}/{red}')
    h5 = B.copy(SCAT / 'usaxs_raw_data' / unred, f'instrument_data/usaxs/{mid}/{unred}')
    usaxs_raw[unred] = h5
    inst_id = int(unred.rsplit('_', 1)[1].split('.')[0])
    cols, q, i, di = read_columns(B.out / dat)
    B.add_sample_scattering(s['path'], 'USAXS', f'{mid} (cartridge cell; desmeared)', q, i)   # shown on the sample's entry
    nxs = dat[:-4] + '.nxs'
    write_nxcansas(B.out / nxs, q, i, di, sample_name=s['lab_id'], title=f'USAXS {s["label"]}', run=unred,
                   instrument='USAXS, APS 12-ID-E', radiation='Synchrotron X-ray Source', wavelength_angstrom=wl,
                   sample_details=f'robot uuid {s["uuid"]}; cartridge well {title}',
                   process_name='Igor Pro (Indra/Irena): background-subtracted, desmeared',
                   process_date=stamp, process_description=f'USAXS 1D curve converted from {red}; columns {" ".join(cols)}')
    bg = usaxs_background(inst_id)
    issues = [issue('missing information', f'Background file {bg} named in the dataset README is not in the '
                    'published dataset.' if bg else 'Background for instrument IDs 2081-2108 is not specified '
                    'in the dataset README.', 'background'),
              issue('missing information', 'Intensity units of the reduced curve are not stated in the file.', 'data_file')]
    path = B.write(f'measurements/usaxs/{mid}.archive.yaml', {
        'm_def': core('ScatteringCurveMeasurement'), 'name': mid, 'lab_id': mid,
        'technique': 'USAXS', 'measurement_mode': 'ex situ', 'method': 'USAXS',
        'datetime': local_time(stamp, APS_TZ),
        'samples': [{'reference': ref(s['path']), 'lab_id': s['lab_id']}],
        'instruments': [{'reference': ref(INST['usaxs'])}],
        'holder_position': title.split('_')[0], 'header_sample_name': title,
        'sample_environment': 'custom liquid cartridge cell (batch mode)',
        'wavelength': wl * 1e-10,
        'data_reduction': 'Igor Pro 8.04 (APS USAXS package): instrumental and empty-container background '
                          f'subtracted, desmeared ({PAPER}, section 2.5)',
        'background': bg or 'not specified',
        'aliases': [alias('instrument run number', inst_id), alias('facility id', f'APS experiment {exp_id}'),
                    alias('file stem', Path(unred).stem)],
        'data_file': dat, 'nexus_file': nxs, 'raw_files': [h5],
        'results': [{'name': f'USAXS curve {s["lab_id"]}', 'nexus_entry': ref(nxs),
                     'q_min': float(q.min()), 'q_max': float(q.max()), 'n_points': int(len(q))}],
        'issues': issues,
    })
    meas['USAXS'].append(dict(path=path, sample=s, lab_id=mid))

# Raw USAXS scans that the published table does not assign to any sample: kept, not linked.
UNASSIGNED = [B.copy(f, f'instrument_data/usaxs/unassigned/{f.name}')
              for f in sorted((SCAT / 'usaxs_raw_data').glob('*.h5')) if f.name not in usaxs_raw]

for f in sorted((SCAT / 'SAXS_reduced_data').glob('*.dat')):
    h = {}
    for line in open(f, encoding='utf-8', errors='replace'):
        if line.startswith('#') and len(line.split(None, 2)) == 3:
            h.setdefault(line.split(None, 2)[1], line.split(None, 2)[2].strip())
    s = by_uuid[h['Comment']]                       # linked by the UUID in the header
    assert s['row']['SAXS filename'] == f.name, f'{f.name}: header UUID and published table disagree'
    mid = ID.measurement('SAXS', s['label'], h['Date'][:10])
    dat = B.copy(f, f'instrument_data/saxs/{mid}/{f.name}')
    nxs = dat[:-4] + '.nxs'
    _h, _c, _q, _i, _e = read_xsact(B.out / dat)
    B.add_sample_scattering(s['path'], 'SAXS', f'{mid} (BioCube; merged configurations)', _q, _i)   # shown on the sample's entry
    _, q = xsact_to_nxcansas(B.out / dat, B.out / nxs, s['lab_id'], f'SAXS {s["label"]}', 'SAXS',
                             process_name='XSACT 2.10: empty-container subtracted, configurations merged',
                             include_sdd=False)
    path = B.write(f'measurements/saxs/{mid}.archive.yaml', {
        'm_def': core('ScatteringCurveMeasurement'), 'name': mid, 'lab_id': mid,
        'technique': 'SAXS', 'measurement_mode': 'ex situ', 'method': 'SAXS',
        'datetime': local_time(h['Date'], XEUSS_TZ),
        'samples': [{'reference': ref(s['path']), 'lab_id': s['lab_id']}],
        'instruments': [{'reference': ref(INST['xeuss'])}],
        'holder_position': h.get('BIO_WELL'), 'header_sample_name': h['Comment'],
        'sample_environment': f'Xenocs {h.get("SampleEnvPN", "")} (SN {h.get("SampleEnvSN", "?")})'.strip(),
        'configuration': 'merged configurations',
        'wavelength': float(h['Wavelength']), 'exposure_time': float(h['ExposureTime']),
        'data_reduction': f'XSACT 2.10: empty-container background subtracted, configurations merged ({PAPER}, section 2.5)',
        'background': h.get('Background', 'not recorded'),
        'aliases': [alias('instrument run number', h.get('BIO_RUN_NUMBER', '')), alias('file stem', f.stem)],
        'data_file': dat, 'nexus_file': nxs,
        'results': [{'name': f'SAXS curve {s["lab_id"]}', 'nexus_entry': ref(nxs),
                     'q_min': float(q.min()), 'q_max': float(q.max()), 'n_points': int(len(q))}],
    })
    meas['SAXS'].append(dict(path=path, sample=s, lab_id=mid))

# --------------------------------------------------------------- campaign
sub_links = [link(stem(SUB[k]), SUB[k]) for k in SUB]
stock_links = [link(stem(p), p) for p in STOCK.values()]
sample_links = [link(s['lab_id'], s['path']) for s in samples]


def curve(m, technique):
    return link(f'{technique} curve {m["sample"]["lab_id"]}', ref(m['path'], 'data/results/0'))


syn_in = stock_links + [link(stem(SUB[k]), SUB[k]) for k in ('nh4oh', 'water', 'etoh')]
tasks = [subworkflow('Synthesis (stocks, then robot batch)', sub_links, sample_links, [
    task(PREP, [link(stem(SUB[k]), SUB[k]) for k in ('teos', 'etoh', 'ctab', 'f127', 'water')],
         stock_links),
    task(SYN, syn_in, sample_links),
])]
curves = []
for technique, title in (('USAXS', 'USAXS at APS 12-ID-E'), ('SAXS', 'SAXS on Xeuss 3.0')):
    ms = meas[technique]
    outs = [curve(m, technique) for m in ms]
    tasks.append(subworkflow(title, [link(m['sample']['lab_id'], m['sample']['path']) for m in ms], outs,
                             [task(m['path'], [link(m['sample']['lab_id'], m['sample']['path'])], [o])
                              for m, o in zip(ms, outs)]))
    curves += outs

CAMP_ID = ID.campaign('mesoporous-silica-Sobol-screen')
CAMP_NAME = 'Automated sol-gel mesoporous silica: Sobol composition screen with SAXS/USAXS'
saxs_dates = sorted(m['lab_id'][-8:] for m in meas['SAXS'])
B.write(f'campaign/{CAMP_ID}.archive.yaml', {
    'm_def': core('PRGCampaign'), 'name': CAMP_NAME, 'lab_id': CAMP_ID, 'project': 'SILICA', 'readme': B.readme,
    'goal': '<p>Map how precursor composition (TEOS, ammonia, water, ethanol, CTAB, Pluronic F127) controls '
            'particle size, dispersity and internal mesoporous order of sol-gel silica, using an open-hardware '
            'robot with integrated X-ray scattering.</p>',
    'description': f'Synthesis on {RUN_DATE} at the APS; USAXS at APS 12-ID-E on 2025-03-30/31; laboratory SAXS on '
                   f'the Xeuss 3.0 from {saxs_dates[0]} to {saxs_dates[-1]}. A separate fully automated run on '
                   '2025-03-28 (NIST-AFL loader, one sample at a time) is in the dataset as code only and is not '
                   'translated here. Model fits (SasView, ESI section S2) are not yet recorded as analyses.',
    'sample_sets': [ref(SET)],
    'publications': [{'DOI_number': '10.1039/d5dd00274e'}],
    'related_data': ['https://doi.org/10.5281/zenodo.16994907',
                     'https://github.com/pozzo-research-group/automated-mesoporous-silica',
                     'https://github.com/pozzo-research-group/AFL-sample-loader'],
    'issues': [
        DATE_ISSUE,
        issue('conflict', 'Ammonium hydroxide supplier: Sigma in the paper, Fisher Scientific (lot 146981) in the '
              'robot constants file.', 'inventory/substances'),
        issue('missing information', f'{len(UNASSIGNED)} unreduced USAXS scans are not assigned to any sample in the '
              'published table; kept in instrument_data/usaxs/unassigned/: ' + ', '.join(Path(u).name for u in UNASSIGNED),
              'instrument_data/usaxs/unassigned'),
        issue('missing information', 'USAXS empty-container background files named in the dataset README are not '
              'in the published dataset.', 'measurements/usaxs'),
        issue('conflict', 'USAXS wavelength: 0.5895 A in the paper, 0.5904 A in the raw files (recorded here).',
              'measurements/usaxs/wavelength'),
    ],
}, workflow=workflow(CAMP_NAME, sub_links, curves, tasks))

print(f'{len(SUB)} substances, {len(STOCK)} stocks, {len(samples)} samples, 2 runs, '
      f'{len(meas["USAXS"])} USAXS + {len(meas["SAXS"])} SAXS measurements, {len(UNASSIGNED)} unassigned scans -> {OUT}')
B.finish()
