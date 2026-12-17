"""Build a NOMAD upload for the sonochemical CdSe campaign (Politi et al., Digital Discovery 2023).

Project CDSE. A translator: it turns the published dataset (Zenodo 10.5281/zenodo.7709445 and the
SHAP repository) into PRG ELN entries with the shared toolkit and core schema.

  chemicals -> precursor stocks (per replicate) -> plate runs (OT-2 formulation, sonication)
  -> 1875 samples (625 compositions x 3 replicates; replicate 1 also has its 625 pre-sonication
  mixtures, which were measured) -> UV-Vis and PL plate reads (one entry per plate, one spectrum
  per well) -> published optical analysis and SHAP
  + SAXS subset: 10 compositions, sonicated and not, UV-Vis, SAXS/MAXS/WAXS as made and diluted,
  McSAS fits.

Usage:
    python build_upload.py <dataset dir (Politi_HT_Sonochemical_MAP_Supplementary_Data)> <SHAP repo dir> <output upload dir> [<outgoing dir>]
"""

import csv
import datetime as dt
import sys
from collections import OrderedDict
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'tools'))
from prg_eln.batch import descriptor_from_template  # noqa: E402
from prg_eln.builder import (UploadBuilder, alias, component, entry_stem, issue, link, local_time, param, subject_of,  # noqa: E402
                             ref, step, subworkflow, task, workflow)
from prg_eln.ids import PROJECTS, Minter, instrument_id, protocol_id, substance_id  # noqa: E402
from prg_eln.nxcansas import read_xsact, xsact_to_nxcansas  # noqa: E402
from prg_eln.nxoptical import write_nxoptical  # noqa: E402
from prg_eln.spectra import axis_range, read_biotek, read_plate_columns, spectra_figure, spectrum  # noqa: E402

DATA, SHAP, OUT = (Path(a) for a in sys.argv[1:4])
OUTGOING = Path(sys.argv[4]) if len(sys.argv) > 4 else None   # new or changed files, to `add` to the living upload
SPEC = DATA / 'Spectral_Data'
FILES = SPEC / 'Spectral_Data_Files'
SAXS = DATA / 'SAXS_Data'
B = UploadBuilder(OUT, translator=__file__, readme=HERE.parent / 'project/README.md', schema_upload=True,
                  generated_by='examples/cdse-sonochem/tools/build_upload.py from Zenodo 10.5281/zenodo.7709445.')
ID = Minter('CDSE')
core = B.core
PAPER = 'Politi et al., Digital Discovery 2023, 2, 1042'
TZ = 'America/Los_Angeles'
TEMPLATE = PROJECTS['CDSE']['descriptor']
stem = entry_stem

# The paper's ESI PDF is not copied into the upload: it is published under the journal's licence, while
# NOMAD publishes everything under CC BY 4.0. Entries cite it by the paper's DOI instead.

# ------------------------------------------------------------------ chemicals
LOT_ISSUE = issue('missing information', 'Lot, date received and storage not recorded.', 'lot_number')


def chemical(substance, supplier, grade, pubchem, **extra):
    sid = substance_id(substance, supplier)
    d = {'m_def': core('PRGSubstance'), 'name': sid, 'lab_id': sid, 'source_type': 'purchased',
         'supplier': supplier.replace('SigmaAldrich', 'Sigma-Aldrich').replace('DeconLabs', 'Decon Laboratories'),
         'provenance_note': f'Supplier and grade from {PAPER}, section 2.1.1 ("used as received").',
         'issues': [LOT_ISSUE], **extra}
    if grade:
        d['grade'] = grade
    if pubchem:
        d['pure_substance'] = {'m_def': 'nomad.datamodel.metainfo.basesections.PubChemPureSubstanceSection', 'name': pubchem}
    return B.write(f'inventory/substances/{sid}.archive.yaml', d)


CHEM = {
    'Cd': chemical('cadmium-acetate', 'SigmaAldrich', 'anhydrous, 99.995%', 'cadmium acetate'),
    'Se': chemical('selenium', 'SigmaAldrich', 'pellets, 99.99%', 'selenium'),
    'TOP': chemical('trioctylphosphine', 'SigmaAldrich', '97%', 'trioctylphosphine'),
    'OA': chemical('oleic-acid', 'SigmaAldrich', '90%, technical grade', 'oleic acid'),
    'OAm': chemical('oleylamine', 'SigmaAldrich', '70%, technical grade', 'oleylamine'),
    'ODE': chemical('1-octadecene', 'SigmaAldrich', '90%, technical grade', '1-octadecene'),
    'decane': chemical('n-decane', 'SigmaAldrich', None, 'decane'),
    'hexanol': chemical('hexanol', 'SigmaAldrich', '>= 98%, FCC', '1-hexanol'),
    'EtOH': chemical('ethanol', 'DeconLabs', '100 proof (as written in the paper)', 'ethanol'),
}

# ---------------------------------------------------------------- instruments
def instrument(desc, name, **d):
    iid = instrument_id(desc)
    return B.write(f'inventory/instruments/{iid}.archive.yaml', {'m_def': core('PRGInstrument'), 'name': name, 'lab_id': iid, **d})


INST_NAME = {'epoch': 'BioTek Epoch 2', 'synergy': 'BioTek Synergy H1'}
INST = {
    'ot2': instrument('OT-2', 'Opentrons OT-2 liquid handler', manufacturer='Opentrons', model='OT-2', acts_as_agent=True,
                      documentation='https://doi.org/10.5281/zenodo.24486012'),
    'sono': instrument('sonication-station', 'Sonication station (Jubilee with QSonica Q125, 2 mm probe)', acts_as_agent=True,
                       model='Jubilee motion platform + QSonica Q125 sonicator, 5/64 in (2 mm) probe #4423',
                       documentation='https://github.com/machineagency/sonication_station'),
    'epoch': instrument('BioTek-Epoch-2', 'BioTek Epoch 2 microplate spectrophotometer', manufacturer='BioTek',
                        model='Epoch 2', time_zone=TZ, description='Serial number 20031018 (from a Gen5 export).'),
    'synergy': instrument('BioTek-Synergy-H1', 'BioTek Synergy H1 multimode plate reader', manufacturer='BioTek',
                          model='Synergy H1', time_zone=TZ),
    'xeuss': instrument('Xeuss-3.0', 'Xenocs Xeuss 3.0 SAXS/USAXS (UW)', manufacturer='Xenocs (Grenoble, France)',
                        model='Xeuss 3.0', time_zone=TZ,
                        description='Cu K-alpha microfocus source; SAXS/ESAXS configurations and Bonse-Hart USAXS module.'),
    'hotplate': instrument('hot-plate', 'Laboratory hot plate', description='Model not recorded.'),
}

# ------------------------------------------------------------------ protocols
STOCK_STEPS = [
    step('Cd(OAc)2 in TOP, 0.5 M: 1.729 g cadmium acetate + 15 mL TOP, stir at 125 C until dissolved (about 4 h)',
         'dissolve', duration_s=4 * 3600, temperature_c=125, comment='In a glovebox (TOP is air- and water-sensitive).'),
    step('Se in TOP, 1.0 M: 1.201 g selenium pellets + 15 mL TOP, stir at room temperature (about 10 h)', 'dissolve',
         duration_s=10 * 3600),
    step('Seal both vials and place them on the OT-2 deck', 'seal'),
]
FORM_STEPS = [
    step('Dispense Cd/TOP and Se/TOP stocks, oleic acid and oleylamine into a deep-well plate', 'dispense/add', tool='OT-2'),
    step('Add 1-octadecene to 0.5 mL total per well', 'dispense/add', tool='OT-2'),
]
SONO_STEPS = [
    step('Sonicate each well: 50 % amplitude (100 W, 20 kHz), pulses 7.5 s on / 7.5 s off, 5 min on (10 min total)',
         'sonicate', duration_s=600, tool='QSonica Q125, 2 mm probe'),
    step('Clean probe: 4 hexanol baths and 2 ethanol baths, 30 s each at full power', 'rinse/clean'),
    step('Dry probe in air', 'dry/evaporate', duration_s=60),
]


def protocol(desc, name, steps, description):
    pid = protocol_id(desc, '1.0')
    return B.write(f'protocols/{pid}.archive.yaml', {
        'm_def': core('PRGProtocol'), 'name': name, 'lab_id': pid, 'version': '1.0', 'step_templates': steps,
        'description': description, 'literature_reference': 'https://doi.org/10.1039/d3dd00033h'})


PROT = {
    'stocks': protocol('CdSe-TOP-precursor-stocks', 'Cd and Se precursor stocks in TOP', STOCK_STEPS,
                       f'Glovebox preparation of the metal and chalcogenide stocks ({PAPER}, section 3.1).'),
    'form': protocol('CdSe-OT2-formulation', 'Plate formulation on the OT-2', FORM_STEPS,
                     f'Formulation of 96 wells of 0.5 mL in a deep-well plate ({PAPER}, section 3.2).'),
    'sono': protocol('CdSe-sonochemical-synthesis', 'Sonochemical synthesis on the sonication station', SONO_STEPS,
                     f'Well-by-well sonication with probe cleaning ({PAPER}, section 3.3).'),
    'plate': protocol('CdSe-sonochemical-plate', 'Plate formulation and sonication', FORM_STEPS + SONO_STEPS,
                      f'Formulation (OT-2) then sonication (sonication station) of one plate ({PAPER}, sections 3.2-3.3).'),
}

# --------------------------------------------------------------- conditions
info = list(csv.DictReader(open(SPEC / 'CdSe_sample_info.csv')))
summary = {r['Sample.Code']: r for r in csv.DictReader(open(SPEC / 'CdSe_Summary_Final.csv'))}
codes = [r['Sample Code'] for r in info]
COND = {r['Sample Code']: dict(
    cd_acetate_M=float(r['CdAc concentration molarity']), se_M=float(r['Se concentration molarity']),
    oleic_acid_M=float(r['OleicAc concentration molarity']), oleylamine_M=float(r['Oleylamine concentration molarity']),
    plate=int(r['Plate']), well=r['Well'], uid=r['UID'], labware=r['Labware']) for r in info}

# Dates. Replicate 1: the OT-2 sample UIDs carry the formulation date of each plate. Replicates 2
# and 3: no dates in the records; the earliest documented date is the date of their export files.
R1_DATE = {}
for c, v in COND.items():
    m, d, y = v['uid'].rsplit('_', 1)[1].split('-')
    R1_DATE.setdefault(v['plate'], f'{y}-{m}-{d}')


def file_date(*names):
    return min(dt.date.fromtimestamp((FILES / n).stat().st_mtime) for n in names).isoformat()


REP_DATE = {2: file_date('CdSe_Run_2_UV_Vis_post_sonication.csv', 'CdSe_Run_2_PL_post_sonication.csv'),
            3: file_date('CdSe_Run_3_UV_Vis_post_sonication.csv', 'CdSe_Run_3_PL_post_sonication.csv')}


def plate_date(rep, plate):
    return R1_DATE[plate] if rep == 1 else REP_DATE[rep]


def date_issue(rep):
    if rep == 1:
        return None
    return issue('missing information', f'Synthesis date of replicate {rep} not recorded; the ID uses the date of '
                 f'its earliest data file ({REP_DATE[rep]}), an export date, so synthesis was on or before it.', 'lab_id date')


# ------------------------------------------------------------------- stocks
stocks = {}
stock_runs = []
for rep in (1, 2, 3):
    date = R1_DATE[1] if rep == 1 else REP_DATE[rep]
    made = {}
    for key, conc, label in (('Cd', 0.5, f'Cd-TOP-0.5M-r{rep}'), ('Se', 1.0, f'Se-TOP-1M-r{rep}')):
        sid = ID.sample(label, date)
        made[key] = B.write(f'samples/stocks/{sid}.archive.yaml', {
            'm_def': core('PRGSample'), 'name': sid, 'lab_id': sid, 'sample_label': label, 'kind': 'stock',
            'status': 'complete', 'description': f'{key} precursor in trioctylphosphine for replicate {rep} '
                                                 '(fresh stocks were made for each replicate).',
            'components': [component(CHEM[key], 'translated from existing records', molar_concentration=conc),
                           component(CHEM['TOP'], 'translated from existing records')],
            'issues': [issue('missing information', 'Preparation date not recorded; the ID uses the replicate date.',
                             'lab_id date')]})
    stocks[rep] = made
    rid = ID.run(f'precursor-stocks-r{rep}', date)
    stock_runs.append(B.write(f'runs/{rid}.archive.yaml', {
        'm_def': core('PRGSynthesisRun'), 'name': f'Precursor stocks, replicate {rep}', 'lab_id': rid, 'mode': 'manual',
        'protocol': ref(PROT['stocks']), 'method': 'stock preparation',
        'input_materials': [ref(CHEM[k]) for k in ('Cd', 'Se', 'TOP')],
        'instruments': [{'reference': ref(INST['hotplate'])}],
        'samples': [{'reference': ref(p)} for p in made.values()], 'steps': STOCK_STEPS},
        workflow={'inputs': [link(stem(CHEM[k]), CHEM[k]) for k in ('Cd', 'Se', 'TOP')]}))

# ------------------------------------------------------------------ samples
# Sample field -> column(s) of CdSe_Summary_Final.csv. The table names the 300/320/340 nm mean `Run_1_abs_avg`
# but `Run_2_peak_abs_avg` and `Run_3_peak_abs_avg`; every listed field must be found, or the build stops.
RESULT_COLS = [('abs_peak_wavelength', ('Run_{r}_peak_position',)),
               ('abs_mean_300_340nm', ('Run_{r}_abs_avg', 'Run_{r}_peak_abs_avg')),
               ('estimated_diameter', ('Run_{r}_Diameter',)), ('pl_peak_wavelength', ('Run_{r}_Pl_Peak_Position',)),
               ('pl_peak_intensity', ('Run_{r}_Pl_Peak_Intensity',)), ('stokes_shift', ('Run_{r}_Stokes_shift',))]
PUBLISHED = 'published analysis (CdSe_Summary_Final.csv)'
# result field -> parameter (rule G10; schema/parameters.yaml); descriptions from the former CdSeSample schema
RESULT_PARAM = {
    'abs_peak_wavelength': dict(quantity='peak wavelength', subject='absorbance', condition='first excitonic peak', unit='nm'),
    'abs_mean_300_340nm': dict(quantity='absorbance', condition='mean 300-340 nm'),
    'estimated_diameter': dict(quantity='diameter', subject='particles', unit='nm',
                               method='estimated from the first excitonic peak (published analysis)'),
    'pl_peak_wavelength': dict(quantity='peak wavelength', subject='photoluminescence', condition='excitation 325 nm', unit='nm'),
    'pl_peak_intensity': dict(quantity='peak intensity', subject='photoluminescence', condition='diluted 1:100'),
    'stokes_shift': dict(quantity='Stokes shift', unit='nm'),
}


def design_params(cd, se, oa, oam, sonicated, rep=None):
    """Design variables of a sample as parameters: molar concentrations, sonication, replicate."""
    out = [param(quantity='molar concentration', subject=subject_of(CHEM[k]), value=float(v), unit='mol/L', role='design',
                 source='translated from existing records') for k, v in (('Cd', cd), ('Se', se), ('OA', oa), ('OAm', oam))]
    out.append(param(quantity='treatment', condition='sonication', text='yes' if sonicated else 'no', role='design',
                     source='translated from existing records'))
    if rep is not None:
        out.append(param(quantity='replicate number', value=rep, role='design', source='translated from existing records'))
    return out
_summary_cols = set(next(iter(summary.values())))
for _field, _cols in RESULT_COLS:
    for _r in (1, 2, 3):
        if not any(c.format(r=_r) in _summary_cols for c in _cols):
            sys.exit(f'CdSe_Summary_Final.csv: no column for {_field}, replicate {_r} (tried {_cols})')


def components_for(cond, rep):
    out = []
    for key, col in (('Cd', 'cd_acetate_M'), ('Se', 'se_M')):
        if cond[col] > 0:
            out.append(component(stocks[rep][key] if rep in stocks else CHEM[key], 'planned', molar_concentration=cond[col]))
    for key, col in (('OA', 'oleic_acid_M'), ('OAm', 'oleylamine_M')):
        if cond[col] > 0:
            out.append(component(CHEM[key], 'planned', molar_concentration=cond[col]))
    out.append(component(CHEM['ODE'], 'planned'))   # balance to 0.5 mL
    return out


samples = {}   # (rep, code, stage) -> record; stage 'formulated' (replicate 1 only) or 'sonicated'


def make_sample(rep, code, stage):
    c = COND[code]
    design = {k: c[k] for k in ('cd_acetate_M', 'se_M', 'oleic_acid_M', 'oleylamine_M')}
    label = descriptor_from_template(TEMPLATE, design) + f'-r{rep}' + ('-formulated' if stage == 'formulated' else '')
    date = plate_date(rep, c['plate'])
    sid = ID.sample(label, date)
    # one folder per plate (<= 96 entries): NOMAD warns when a folder holds many entry files
    sub = (f'r1-formulated/plate{c["plate"]}' if stage == 'formulated' else f'r{rep}/plate{c["plate"]}')
    d = {'m_def': core('PRGSample'), 'name': sid, 'lab_id': sid, 'sample_label': label,
         'kind': 'intermediate' if stage == 'formulated' else 'final', 'status': 'complete',
         'description': (f'Precursor mixture in well {code} of replicate {rep}, measured before sonication.'
                         if stage == 'formulated' else f'Well {code} of replicate {rep}.'),
         'total_volume': 0.5,
         'parameters': design_params(c['cd_acetate_M'], c['se_M'], c['oleic_acid_M'], c['oleylamine_M'],
                                     stage == 'sonicated', rep),
         'components': components_for(c, rep),
         'location': {'container': f'CDSE-r{rep}-plate{c["plate"]}', 'position': c['well']},
         'aliases': [alias('lab label', code), alias('plate and well', f'r{rep}-plate{c["plate"]}:{c["well"]}')]}
    if rep == 1:
        d['aliases'].append(alias('lab label', c['uid']))
    if stage == 'sonicated':
        s = summary[code]
        for field, cols in RESULT_COLS:
            col = next(c.format(r=rep) for c in cols if c.format(r=rep) in s)
            v = s[col]
            if v not in ('NA', ''):
                spec = dict(RESULT_PARAM[field])
                spec.setdefault('method', PUBLISHED)
                d['parameters'].append(param(**spec, value=float(v), role='result', source='derived'))
    if rep == 1 and stage == 'sonicated':
        d['derived_from'] = [ref(samples[(1, code, 'formulated')]['path'])]
    iss = date_issue(rep)
    if iss:
        d['issues'] = [iss]
    path = B.write(f'samples/{sub}/{sid}.archive.yaml', d)
    rec = dict(path=path, id=sid, label=label, code=code, rep=rep, plate=c['plate'], well=c['well'])
    samples[(rep, code, stage)] = rec
    return rec


for code in codes:
    make_sample(1, code, 'formulated')
for rep in (1, 2, 3):
    for code in codes:
        make_sample(rep, code, 'sonicated')

# --------------------------------------------------------------------- runs
PLATES = sorted({c['plate'] for c in COND.values()})
runs = {}   # (rep, plate, kind) -> path


def run_entry(rep, plate, kind, protocol_key, inst_keys, outs, ins, title):
    date = plate_date(rep, plate)
    rid = ID.run(f'{kind}-r{rep}-plate{plate}', date)
    d = {'m_def': core('PRGSynthesisRun'), 'name': title, 'lab_id': rid, 'mode': 'robotic',
         'protocol': ref(PROT[protocol_key]), 'method': 'sonochemical synthesis',
         'input_materials': [ref(p) for p in ins],
         'instruments': [{'reference': ref(INST[k])} for k in inst_keys],
         'samples': [{'reference': ref(s['path']), 'lab_id': s['id']} for s in outs],
         'steps': {'form': FORM_STEPS, 'sono': SONO_STEPS, 'plate': FORM_STEPS + SONO_STEPS}[protocol_key],
         'code_version': 'OT2-DOE v1.1 (Zenodo 10.5281/zenodo.24486012); sonication_station (GitHub machineagency)'}
    iss = date_issue(rep)
    if iss:
        d['issues'] = [iss]
    path = B.write(f'runs/{rid}.archive.yaml', d, workflow={'inputs': [link(stem(p), p) for p in ins]})
    runs[(rep, plate, kind)] = dict(path=path, ins=ins, outs=[s['path'] for s in outs])
    return path


for rep in (1, 2, 3):
    chem_in = [stocks[rep]['Cd'], stocks[rep]['Se'], CHEM['OA'], CHEM['OAm'], CHEM['ODE']]
    for plate in PLATES:
        plate_codes = [c for c in codes if COND[c]['plate'] == plate]
        finals = [samples[(rep, c, 'sonicated')] for c in plate_codes]
        if rep == 1:
            mixes = [samples[(1, c, 'formulated')] for c in plate_codes]
            run_entry(1, plate, 'formulation', 'form', ['ot2'], mixes, chem_in, f'OT-2 formulation, replicate 1, plate {plate}')
            run_entry(1, plate, 'sonication', 'sono', ['sono'], finals, [m['path'] for m in mixes] + [CHEM['hexanol'], CHEM['EtOH']],
                      f'Sonication, replicate 1, plate {plate}')
        else:
            run_entry(rep, plate, 'synthesis', 'plate', ['ot2', 'sono'], finals, chem_in + [CHEM['hexanol'], CHEM['EtOH']],
                      f'Formulation and sonication, replicate {rep}, plate {plate}')

# -------------------------------------------------------------- plate reads
# One entry per plate and read; each well's spectrum is a result linked to its sample. The
# assembled exports hold all 625 wells of one replicate; the file is attached to every plate entry.
READS = [  # rep, technique, stage, file, axis if missing in the file, axis note
    (1, 'UV-Vis absorbance', 'formulated', 'CdSe_Run_1_UV_Vis_pre_sonication.csv', None, None),
    (1, 'photoluminescence', 'formulated', 'CdSe_Run_1_PL_pre_sonication.csv', None, None),
    (1, 'UV-Vis absorbance', 'sonicated', 'CdSe_Run_1_UV_Vis_post_sonication.csv', list(range(300, 901)),
     'The file has no wavelength column. Its 601 rows match the 300-900 nm, 1 nm axis of the other UV-Vis exports '
     'of this dataset, which is used here.'),
    (1, 'photoluminescence', 'sonicated', 'CdSe_Run_1_PL_post_sonication.csv', 'index->370',
     'The first column holds row numbers 0-330 instead of wavelengths. The 331 rows match the 370-700 nm, 1 nm axis '
     'of the other PL exports, which is used here.'),
    (2, 'UV-Vis absorbance', 'sonicated', 'CdSe_Run_2_UV_Vis_post_sonication.csv', None, None),
    (2, 'photoluminescence', 'sonicated', 'CdSe_Run_2_PL_post_sonication.csv', None, None),
    (3, 'UV-Vis absorbance', 'sonicated', 'CdSe_Run_3_UV_Vis_post_sonication.csv', None, None),
    (3, 'photoluminescence', 'sonicated', 'CdSe_Run_3_PL_post_sonication.csv', None, None),
]
PREP = {'UV-Vis absorbance': ('epoch', 'UVVIS', 10, 'absorbance', 'dimensionless',
                              'Diluted 1:10 in 1-octadecene in a clear flat-bottom 96-well plate (Fisherbrand 12-565-501); '
                              'read about 24 h after synthesis.', 'Fisherbrand clear flat-bottom 96-well, 360 uL'),
        'photoluminescence': ('synergy', 'PL', 100, 'PL intensity', 'a.u.',
                              'Diluted 1:100 in 1-octadecene in a black flat-bottom 96-well plate (Fisherbrand); '
                              'read about 24 h after synthesis.', 'Fisherbrand black flat-bottom 96-well, 360 uL')}
reads = []
for rep, tech, stage, fname, axis_fix, note in READS:
    if axis_fix == 'index->370':
        plate_data = read_plate_columns(FILES / fname)
        plate_data.columns = {k: [(370 + i, v) for i, v in pts] for k, pts in plate_data.columns.items()}
        plate_data.axis = [370 + a for a in plate_data.axis]
    elif axis_fix:
        plate_data = read_plate_columns(FILES / fname, axis=axis_fix)
    else:
        plate_data = read_plate_columns(FILES / fname)
    inst, code_t, dil, sig, unit, prep, plate_type = PREP[tech]
    data_file = B.copy(FILES / fname, f'instrument_data/plate_reads/{fname}')
    start, stop, stepw = axis_range(plate_data.axis)
    for plate in PLATES:
        wells = [c for c in codes if COND[c]['plate'] == plate]
        results, measured, per_sample = [], [], []
        for c in wells:
            pts = plate_data.columns.get(c, [])
            if not pts:
                continue
            s = samples[(rep, c, stage)]
            x, y = spectrum(pts)
            results.append({'name': f'{c}', 'sample': ref(s['path']), 'sample_lab_id': s['id'], 'position': COND[c]['well'],
                            'wavelength': x, 'signal': y, 'signal_label': sig, 'signal_unit': unit})
            measured.append(s)
            per_sample.append((s, x, y))
        date = plate_date(rep, plate)
        mid = ID.measurement(code_t, f'r{rep}-plate{plate}' + ('-formulated' if stage == 'formulated' else ''), date)
        rows = [(r['wavelength'], r['signal']) for r in results]
        for s, x, y in per_sample:   # each sample's own page shows its spectra, labelled by read and preparation
            B.add_sample_spectrum(s['path'], tech, f'{mid} (diluted 1:{dil} in 1-octadecene, {INST_NAME[inst]})', x, y,
                                  'PL intensity (a.u.)' if tech == 'photoluminescence' else 'Absorbance')
        nxs = f'instrument_data/plate_reads/{mid}/{mid}.nxs'
        (B.out / nxs).parent.mkdir(parents=True, exist_ok=True)
        write_nxoptical(B.out / nxs, plate_data.axis, rows,
                        experiment_type='photoluminescence' if tech == 'photoluminescence' else 'transmission spectroscopy',
                        signal_name='intensity' if tech == 'photoluminescence' else 'absorbance',
                        signal_units='a.u.' if tech == 'photoluminescence' else '',
                        title=f'{tech}, replicate {rep}, plate {plate}' + (' (before sonication)' if stage == 'formulated' else ''),
                        instrument=INST_NAME[inst], sample_name=f'CDSE-r{rep}-plate{plate} ({len(results)} wells)',
                        sample_ids=[r['sample_lab_id'] for r in results], positions=[r['position'] for r in results],
                        excitation_wavelength=325.0 if tech == 'photoluminescence' else None,
                        description=prep)
        figures = spectra_figure(rows, [f"{r['position']} {r['sample_lab_id']}" for r in results],
                                 f'{tech}: replicate {rep}, plate {plate}' + (' (before sonication)' if stage == 'formulated' else ''),
                                 ylabel='PL intensity (a.u.)' if tech == 'photoluminescence' else 'Absorbance')
        issues = [issue('missing information', 'Read date not recorded; the ID uses the synthesis date (the paper says '
                        'reads were done about 24 h after synthesis).', 'datetime')]
        if note:
            issues.append(issue('data quality', note, 'data_file'))
        short = [c for c in wells if len(plate_data.columns.get(c, [])) < len(plate_data.axis)]
        if short:
            issues.append(issue('data quality', f'{len(short)} wells have empty cells in the export (e.g. {short[0]}); '
                                'only the recorded points are kept.', 'results'))
        d = {'m_def': core('SpectroscopyMeasurement'), 'name': mid, 'lab_id': mid, 'technique': tech,
             'method': tech, 'measurement_mode': 'ex situ',
             'samples': [{'reference': ref(s['path']), 'lab_id': s['id']} for s in measured],
             'instruments': [{'reference': ref(INST[inst])}], 'container': f'CDSE-r{rep}-plate{plate}',
             'sample_preparation': prep, 'dilution_factor': float(dil), 'plate_type': plate_type,
             'data_file': data_file, 'nexus_file': nxs, 'nexus_entry': ref(nxs), 'figures': figures,
             'wavelength_start': start, 'wavelength_stop': stop,
             'description': (f'{tech} of the {"precursor mixtures before sonication" if stage == "formulated" else "sonicated samples"} '
                             f'of replicate {rep}, plate {plate}. Values as in the export: no blank was subtracted '
                             'in this upload, and the export does not state whether the reader subtracted one.'),
             'results': results, 'issues': issues}
        if stepw:
            d['wavelength_step'] = stepw
        if tech == 'photoluminescence':
            d['excitation_wavelength'] = 325.0
        path = B.write(f'measurements/{code_t.lower()}/{mid}.archive.yaml', d)
        reads.append(dict(path=path, rep=rep, plate=plate, stage=stage, tech=tech, samples=measured, id=mid))

# ---------------------------------------------------- published optical analysis
post_reads = [r for r in reads if r['stage'] == 'sonicated']
an_files = [B.copy(SPEC / n, f'analysis/optical/{n}') for n in (
    'CdSe_Summary_Final.csv', 'CdSe_sample_info.csv', 'Grid_Plots_Post_Sonication.ipynb', 'Grid_Plots_Pre_Sonication.ipynb',
    'Scatter_Plots_Visualization.ipynb')]
aid = ID.analysis('optical-peaks', REP_DATE[3])
OPT = B.write(f'analysis/{aid}.archive.yaml', {
    'm_def': core('PRGAnalysis'), 'name': 'Optical features per sample (published analysis)', 'lab_id': aid,
    'method': 'spectral feature extraction',
    'description': 'First excitonic absorption peak position, mean absorbance at 300/320/340 nm, diameter estimated from the peak '
                   'position, PL peak position and intensity, and Stokes shift, per sample and replicate, with '
                   'averages and standard deviations per composition (CdSe_Summary_Final.csv). The per-sample values '
                   'are also written to each sample (source: derived). NA in the table = no peak found: left blank.',
    'software': 'R / Python notebooks in the dataset', 'code_reference': 'https://doi.org/10.5281/zenodo.7709445',
    'inputs': [{'name': r['id'], 'reference': ref(r['path'])} for r in post_reads],
    'result_files': an_files,
    'issues': [issue('missing information', 'The sizing curve used to estimate diameters from the peak position is not '
                     'stated in the dataset; see the paper (ref. 55).', 'estimated_diameter'),
               issue('missing information', 'Analysis date not recorded; the ID uses the latest replicate date.', 'lab_id date')]})
shap_files = [B.copy(SHAP / n, f'analysis/shap/{Path(n).name}') for n in (
    'SHAP_Analysis_CdSe_QDots.ipynb', 'data/inputs.csv', 'data/outputs.csv', 'README.md')]
sid_shap = ID.analysis('SHAP', REP_DATE[3])
SHAPA = B.write(f'analysis/{sid_shap}.archive.yaml', {
    'm_def': core('PRGAnalysis'), 'name': 'SHAP analysis of synthesis conditions vs optical features', 'lab_id': sid_shap,
    'method': 'machine learning (model-agnostic SHAP)',
    'description': 'Relates the four concentrations to the optical features (inputs.csv, outputs.csv).',
    'code_reference': 'https://github.com/pozzo-research-group/papers/tree/main/qdots', 'software': 'Python, SHAP',
    'inputs': [{'name': aid, 'reference': ref(OPT)}], 'result_files': shap_files})

# ---------------------------------------------------------------- SAXS subset
comp_rows = list(openpyxl.load_workbook(SAXS / 'SAXS_Sample_Composition.xlsx', data_only=True).active.iter_rows(values_only=True))
SX = OrderedDict()
for r in comp_rows[1:]:
    if r[0]:
        SX[r[0]] = dict(oa=r[1], oam=r[2], cd=r[3], se=r[4], well_pre=r[5], well_post=r[6], peak=r[7], diam=r[8])
uvsx = read_biotek(SAXS / 'UV-Vis_Data/CdSe_SAXS_Samples_Pre_Post_Sonication.xlsx', sheet='Plate 1 - Sheet1')
SX_DATE = uvsx.meta['datetime'][:10]
SX_ISSUE = issue('missing information', f'Synthesis date not recorded; the ID uses the earliest documented date of '
                 f'this subset (UV-Vis read on {SX_DATE}).', 'lab_id date')
sx_samples = {}
for name, v in SX.items():
    design = dict(cd_acetate_M=v['cd'], se_M=v['se'], oleic_acid_M=v['oa'], oleylamine_M=v['oam'])
    for sonicated, well in ((False, v['well_pre']), (True, v['well_post'])):
        label = descriptor_from_template(TEMPLATE, design) + '-sx' + ('' if sonicated else '-unsonicated')
        sid = ID.sample(label, SX_DATE)
        path = B.write(f'samples/saxs_subset/{sid}.archive.yaml', {
            'm_def': core('PRGSample'), 'name': sid, 'lab_id': sid, 'sample_label': label,
            'kind': 'final' if sonicated else 'reference/control', 'status': 'complete',
            'description': f'SAXS subset sample {name}, {"sonicated" if sonicated else "formulated but not sonicated"} '
                           f'(well {well}). The subset was made again for SAXS ({PAPER}, section 3.4).',
            'total_volume': 0.5,
            'parameters': design_params(v['cd'], v['se'], v['oa'], v['oam'], sonicated),
            'components': components_for({'cd_acetate_M': v['cd'], 'se_M': v['se'], 'oleic_acid_M': v['oa'],
                                          'oleylamine_M': v['oam']}, rep=None),
            'location': {'container': 'CDSE-saxs-subset-plate', 'position': well},
            'aliases': [alias('lab label', name), alias('plate and well', f'saxs-subset:{well}')],
            'issues': [SX_ISSUE, issue('missing information', 'Precursor stocks of this subset not recorded; ingredients '
                                       'refer to the chemicals.', 'components')]})
        sx_samples[(name, sonicated)] = dict(path=path, id=sid, label=label, well=well)

sx_run_id = ID.run('saxs-subset-synthesis', SX_DATE)
SX_RUN = B.write(f'runs/{sx_run_id}.archive.yaml', {
    'm_def': core('PRGSynthesisRun'), 'name': 'SAXS subset: formulation of 20 wells, sonication of row B', 'lab_id': sx_run_id,
    'mode': 'robotic', 'protocol': ref(PROT['plate']), 'method': 'sonochemical synthesis',
    'input_materials': [ref(CHEM[k]) for k in ('Cd', 'Se', 'TOP', 'OA', 'OAm', 'ODE')],
    'instruments': [{'reference': ref(INST['ot2'])}, {'reference': ref(INST['sono'])}],
    'samples': [{'reference': ref(s['path']), 'lab_id': s['id']} for s in sx_samples.values()],
    'description': 'Row A wells (formulated, not sonicated) and row B wells (sonicated), same 10 compositions.',
    'issues': [SX_ISSUE]}, workflow={'inputs': [link(stem(CHEM[k]), CHEM[k]) for k in ('Cd', 'Se', 'TOP', 'OA', 'OAm', 'ODE')]})

# UV-Vis of the subset: the plate reader's own export, with its metadata
uv_file = B.copy(SAXS / 'UV-Vis_Data/CdSe_SAXS_Samples_Pre_Post_Sonication.xlsx', 'instrument_data/saxs_subset/uv-vis/CdSe_SAXS_Samples_Pre_Post_Sonication.xlsx')
by_well = {s['well']: s for s in sx_samples.values()}
sx_uv_results = []
for well, pts in uvsx.columns.items():
    if well in by_well and pts:
        s = by_well[well]
        x, y = spectrum(pts)
        sx_uv_results.append({'name': well, 'sample': ref(s['path']), 'sample_lab_id': s['id'], 'position': well,
                              'wavelength': x, 'signal': y, 'signal_label': 'absorbance', 'signal_unit': 'dimensionless'})
uvid = ID.measurement('UVVIS', 'saxs-subset-plate', SX_DATE)
for r in sx_uv_results:
    B.add_sample_spectrum(by_well[r['position']]['path'], 'UV-Vis absorbance', f'{uvid} (BioTek Epoch 2; dilution not recorded)',
                          r['wavelength'], r['signal'], 'Absorbance')
sx_rows = [(r['wavelength'], r['signal']) for r in sx_uv_results]
sx_nxs = f'instrument_data/saxs_subset/uv-vis/{uvid}.nxs'
write_nxoptical(B.out / sx_nxs, uvsx.axis, sx_rows, experiment_type='transmission spectroscopy', signal_name='absorbance',
                signal_units='', title='UV-Vis absorbance, SAXS subset', instrument='BioTek Epoch 2',
                sample_name='CDSE-saxs-subset-plate (20 wells)', sample_ids=[r['sample_lab_id'] for r in sx_uv_results],
                positions=[r['position'] for r in sx_uv_results], start_time=local_time(uvsx.meta['datetime'], TZ))
SX_UV = B.write(f'measurements/uvvis/{uvid}.archive.yaml', {
    'm_def': core('SpectroscopyMeasurement'), 'name': uvid, 'lab_id': uvid, 'technique': 'UV-Vis absorbance',
    'method': 'UV-Vis absorbance', 'measurement_mode': 'ex situ', 'datetime': local_time(uvsx.meta['datetime'], TZ),
    'samples': [{'reference': ref(s['path']), 'lab_id': s['id']} for s in sx_samples.values()],
    'instruments': [{'reference': ref(INST['epoch'])}], 'container': 'CDSE-saxs-subset-plate',
    'plate_type': uvsx.meta.get('Plate Type'), 'data_file': uv_file, 'nexus_file': sx_nxs, 'nexus_entry': ref(sx_nxs),
    'figures': spectra_figure(sx_rows, [f"{r['position']} {r['sample_lab_id']}" for r in sx_uv_results],
                              'UV-Vis absorbance: SAXS subset', ylabel='Absorbance'),
    'wavelength_start': uvsx.meta.get('start_nm'), 'wavelength_stop': uvsx.meta.get('stop_nm'),
    'wavelength_step': uvsx.meta.get('step_nm'),
    'description': f'BioTek Gen5 {uvsx.meta.get("Software Version")} export, reader serial {uvsx.meta.get("Reader Serial Number")}.',
    'results': sx_uv_results,
    'issues': [issue('missing information', 'Dilution for this read not recorded.', 'dilution_factor')]})

# SAXS: merged curves (as made, and diluted in n-decane), with their per-configuration files
saxs_meas = {}
DIL = 'Diluted in n-decane. The paper states 5-fold; the file names say "dil2". Not resolved.'
for name in SX:
    for sonicated in (False, True):
        for diluted in (False, True):
            if sonicated:
                merged = f'Dilutions_Dil2_{name}.dat' if diluted else f'CdSe_POST_{name}.dat'
                rawdir, rawprefix = ('POST-Dilution', f'Dilutions_Dil2_{name}_') if diluted else ('POST', f'CdSe_pre_post_POST_{name}_')
            else:
                merged = f'PRE_dil2_{name}.dat' if diluted else f'CdSe_PRE_{name}.dat'
                rawdir, rawprefix = ('PRE-Dilution', f'PRE_dil2_{name}_') if diluted else ('PRE', f'CdSe_pre_post_PRE_{name}_')
            f = SAXS / 'Processed_Data' / merged
            if not f.exists():
                continue
            s = sx_samples[(name, sonicated)]
            h = read_xsact(f)[0]
            mid = ID.measurement('SAXS', s['label'] + ('-diluted' if diluted else ''), h['Date'][:10])
            folder = f'instrument_data/saxs_subset/saxs/{mid}'
            dat = B.copy(f, f'{folder}/{f.name}')
            raws = [B.copy(p, f'{folder}/{p.name}') for p in sorted((SAXS / 'Reduced_Raw_Data' / rawdir).glob(f'{rawprefix}*'))]
            nxs = dat[:-4] + '.nxs'
            _h, _c, _q, _i, _e = read_xsact(B.out / dat)
            B.add_sample_scattering(s['path'], 'SAXS', f'{mid} ({"diluted in n-decane" if diluted else "as synthesized"})', _q, _i)
            _, q = xsact_to_nxcansas(B.out / dat, B.out / nxs, s['id'], f'SAXS {s["label"]}{" diluted" if diluted else ""}',
                                     'SAXS', process_name='XSACT: background subtracted, configurations merged',
                                     include_sdd=False)
            bg = next((line.split(None, 3)[3].strip() for line in open(f, encoding='utf-8', errors='replace')
                       if line.startswith('# Data 2')), '')
            d = {'m_def': core('ScatteringCurveMeasurement'), 'name': mid, 'lab_id': mid, 'technique': 'SAXS',
                 'method': 'SAXS', 'measurement_mode': 'ex situ', 'datetime': local_time(h['Date'], TZ),
                 'samples': [{'reference': ref(s['path']), 'lab_id': s['id']}],
                 'instruments': [{'reference': ref(INST['xeuss'])}],
                 'sample_environment': '1.5 mm boron-rich glass capillary (Charles Supper 15BG)',
                 'configuration': 'WAXS (50 mm), MAXS (370 mm) and SAXS (900 mm) merged',
                 'data_reduction': 'XSACT: solvent and empty capillary subtracted, configurations merged; not on absolute scale',
                 'sample_preparation': DIL if diluted else 'As synthesized.', 'background': bg,
                 'data_file': dat, 'nexus_file': nxs, 'raw_files': raws,
                 'results': [{'name': f'SAXS curve {s["id"]}', 'nexus_entry': ref(nxs), 'q_min': float(q.min()),
                              'q_max': float(q.max()), 'n_points': int(len(q))}]}
            if diluted:
                d['issues'] = [issue('conflict', DIL, 'sample_preparation')]
            path = B.write(f'measurements/saxs/{mid}.archive.yaml', d)
            saxs_meas[(name, sonicated, diluted)] = dict(path=path, id=mid, sample=s, nxs=nxs)
for p in sorted((SAXS / 'Reduced_Raw_Data/Solvent').glob('*')):
    B.copy(p, f'instrument_data/saxs_subset/solvent/{p.name}')

# McSAS fits of the diluted curves
fitpar = {}
for r in openpyxl.load_workbook(SAXS / 'SAXS_Sample_McSAS_Fitting_Parameters.xlsx', data_only=True).active.iter_rows(values_only=True):
    if r[0] in ('Post-Diluted', 'Pre-Diluted'):
        fitpar[(r[0], f'CdSe{r[1]}')] = r[2:]
fits = []
for stage, sonicated in (('POST', True), ('PRE', False)):
    for d in sorted((SAXS / 'McSAS_Fit_Data' / stage).iterdir()):
        name = d.name
        m = saxs_meas.get((name, sonicated, True))
        if not m:
            continue
        files = sorted(d.iterdir())
        fid = ID.analysis(f'McSAS-{m["sample"]["label"]}', files[0].name.split(' ')[-1][:10])
        copied = [B.copy(f, f'analysis/mcsas/{fid}/{f.name.replace(" ", "_")}') for f in files]
        stats = next(f for f in files if 'stats_radius' in f.name)
        lines = [line.split() for line in open(stats) if line.strip()]
        st = dict(zip(lines[0], lines[1]))
        R = dict(quantity='radius', subject='particles', method='McSAS (spheres)', source='parsed')
        pars = [param(**R, statistic='mean', condition='volume-weighted', value=float(st['mean']) * 1e9, unit='nm',
                      uncertainty=float(st['meanStd']) * 1e9, role='result'),
                param(**R, statistic='variance', condition='volume-weighted', value=float(st['variance']) * 1e18, unit='nm^2', role='result'),
                param(**R, statistic='skewness', condition='volume-weighted', value=float(st['skew']), role='result'),
                param(**R, statistic='kurtosis', condition='volume-weighted', value=float(st['kurtosis']), role='result'),
                param(quantity='fit setting', subject='histogram radius range', method='McSAS (spheres)', source='parsed',
                      text=f'{float(st["lower"]) * 1e9:g}-{float(st["upper"]) * 1e9:g} nm', role='fixed')]
        fp = fitpar.get(('Post-Diluted' if sonicated else 'Pre-Diluted', name))
        if fp and isinstance(fp[0], (int, float)):
            T = dict(role='fixed', source='translated from existing records')
            pars += [param(quantity='other', subject='fit q-range start, unit not stated', value=fp[0], **T),   # q-range: see issue
                     param(quantity='other', subject='fit q-range end, unit not stated', value=fp[1], **T),
                     param(quantity='convergence criterion', condition='X2', value=fp[2], **T),
                     param(quantity='fit setting', subject='background fitted', text=str(fp[3]), **T)]
        fits.append(B.write(f'analysis/{fid}.archive.yaml', {
            'm_def': core('PRGAnalysis'), 'name': fid, 'lab_id': fid, 'method': 'McSAS size-distribution fit',
            'software': 'McSAS', 'code_reference': 'https://github.com/BAMresearch/McSAS',
            'description': f'Monte Carlo size distribution (spheres) of the diluted SAXS curve of {m["sample"]["label"]}.',
            'inputs': [{'name': m['id'], 'reference': ref(m['path'])}], 'result_files': copied, 'parameters': pars,
            'issues': [issue('missing information', 'q-range units in the fitting-parameter table are not stated.',
                             'parameters')]}))
no_fit = [n for (stage, n), v in fitpar.items() if not isinstance(v[0], (int, float))]

cmp_files = [B.copy(SAXS / n, f'analysis/saxs_subset/{n}') for n in (
    'SAXS_Sample_Composition.xlsx', 'SAXS_Sample_McSAS_Fitting_Parameters.xlsx', 'SAXS_Data_Visualization.ipynb',
    'Sample_UV-Vis_SAXS_Comparison.ipynb')]
cmp_id = ID.analysis('saxs-subset-uvvis-sizes', SX_DATE)
CMP = B.write(f'analysis/{cmp_id}.archive.yaml', {
    'm_def': core('PRGAnalysis'), 'name': 'SAXS subset: UV-Vis peak positions and sizes vs SAXS', 'lab_id': cmp_id,
    'method': 'comparison of UV-Vis sizing and SAXS',
    'description': 'Peak position and diameter per subset composition (SAXS_Sample_Composition.xlsx), compared with SAXS.',
    'inputs': [{'name': uvid, 'reference': ref(SX_UV)}] + [{'name': m['id'], 'reference': ref(m['path'])} for m in saxs_meas.values()],
    'result_files': cmp_files,
    'parameters': [param(quantity='peak wavelength', subject='absorbance', condition=n, value=v['peak'], unit='nm',
                         role='result', source='translated from existing records') for n, v in SX.items()]
                  + [param(quantity='diameter', subject='particles', condition=n, value=v['diam'], unit='nm',
                           role='result', source='translated from existing records') for n, v in SX.items()],
    'issues': [issue('undocumented meaning', 'The table does not say whether peak position and diameter refer to the '
                     'sonicated or the unsonicated well; they are kept per composition here.', 'parameters')]})

# ---------------------------------------------------------------- campaign
groups = []
top = [task(p, [link(stem(CHEM[k]), CHEM[k]) for k in ('Cd', 'Se', 'TOP')],
            [link(stem(s), s) for s in stocks[i + 1].values()]) for i, p in enumerate(stock_runs)]
for rep in (1, 2, 3):
    tasks, ins, outs = [], [], []
    for plate in PLATES:
        for kind in ('formulation', 'sonication', 'synthesis'):
            r = runs.get((rep, plate, kind))
            if r:
                tasks.append(task(r['path'], [link(stem(p), p) for p in r['ins']], [link(stem(p), p) for p in r['outs']]))
                ins += [p for p in r['ins'] if p not in ins and 'samples/r1-formulated' not in p]
        for m in [m for m in reads if m['rep'] == rep and m['plate'] == plate]:
            out = link(m['id'], m['path'])
            tasks.append(task(m['path'], [link(s['id'], s['path']) for s in m['samples']], [out]))
            outs.append(out)
    groups.append(subworkflow(f'Replicate {rep}', [link(stem(p), p) for p in ins], outs, tasks))
groups.append(subworkflow('Optical analysis', [link(r['id'], r['path']) for r in post_reads],
                          [link(aid, OPT), link(sid_shap, SHAPA)],
                          [task(OPT, [link(r['id'], r['path']) for r in post_reads], [link(aid, OPT)]),
                           task(SHAPA, [link(aid, OPT)], [link(sid_shap, SHAPA)])]))
sx_tasks = [task(SX_RUN, [link(stem(CHEM[k]), CHEM[k]) for k in ('Cd', 'Se', 'TOP', 'OA', 'OAm', 'ODE')],
                 [link(s['id'], s['path']) for s in sx_samples.values()]),
            task(SX_UV, [link(s['id'], s['path']) for s in sx_samples.values()], [link(uvid, SX_UV)])]
for m in saxs_meas.values():
    sx_tasks.append(task(m['path'], [link(m['sample']['id'], m['sample']['path'])],
                         [link(f'SAXS curve {m["sample"]["id"]}', ref(m['path'], 'data/results/0'))]))
for f in fits:
    sx_tasks.append(task(f, [], [link(stem(f), f)]))
sx_tasks.append(task(CMP, [link(uvid, SX_UV)], [link(cmp_id, CMP)]))
groups.append(subworkflow('SAXS subset', [link(stem(CHEM[k]), CHEM[k]) for k in ('Cd', 'Se', 'TOP', 'OA', 'OAm', 'ODE')],
                          [link(stem(f), f) for f in fits] + [link(cmp_id, CMP)], sx_tasks))

sets = []
for rep in (1, 2, 3):
    set_id = ID.sample_set(f'replicate-{rep}')
    members = [s for (r, c, st), s in samples.items() if r == rep]
    sets.append(B.write(f'samplesets/{set_id}.archive.yaml', {
        'm_def': core('PRGSampleSet'), 'name': f'Replicate {rep}: 625 compositions' + (' (+ 625 precursor mixtures)' if rep == 1 else ''),
        'lab_id': set_id, 'purpose': '<p>Full factorial design: Cd acetate and Se 0-0.1 M, oleic acid and oleylamine '
                                     '0-0.5 M, 5 levels each (5^4 = 625 conditions).</p>',
        'entities': [{'reference': ref(s['path']), 'lab_id': s['id']} for s in members]}))
set_id = ID.sample_set('saxs-subset')
sets.append(B.write(f'samplesets/{set_id}.archive.yaml', {
    'm_def': core('PRGSampleSet'), 'name': 'SAXS subset: 10 compositions, sonicated and not', 'lab_id': set_id,
    'entities': [{'reference': ref(s['path']), 'lab_id': s['id']} for s in sx_samples.values()]}))

CAMP_ID = ID.campaign('sonochemical-CdSe-screen')
CAMP_NAME = 'Sonochemical CdSe nanocrystals: 625-condition screen in triplicate with UV-Vis, PL and SAXS'
labware = {v['labware'] for v in COND.values()}
B.write(f'campaign/{CAMP_ID}.archive.yaml', {
    'm_def': core('PRGCampaign'), 'name': CAMP_NAME, 'lab_id': CAMP_ID, 'project': 'CDSE', 'readme': B.readme,
    'goal': '<p>Map how precursor (Cd acetate, Se) and ligand (oleic acid, oleylamine) concentrations control the '
            'optical properties and size of sonochemically synthesized CdSe nanocrystals, using an open-hardware '
            'high-throughput platform.</p>',
    'sample_sets': [ref(p) for p in sets],
    'publications': [{'DOI_number': '10.1039/d3dd00033h'}],
    'related_data': ['https://doi.org/10.5281/zenodo.7709445', 'https://github.com/pozzo-research-group/papers/tree/main/qdots',
                     'https://doi.org/10.5281/zenodo.24486012', 'https://github.com/machineagency/sonication_station'],
    'issues': [
        issue('conflict', 'UV-Vis range: the paper says 300-700 nm; the replicate 1 and 2 exports run to 900 nm (kept as recorded).', 'measurements/uvvis'),
        issue('conflict', 'PL range: the paper says 300-700 nm (excitation 325 nm); the exports start at 370 nm.', 'measurements/pl'),
        issue('conflict', f'Synthesis plates: the paper names NEST 2.2 mL deep-well plates; the OT-2 sample table says '
              f'"{", ".join(sorted(labware))}".', 'samples/location'),
        issue('missing information', 'Synthesis dates of replicates 2 and 3 not recorded (IDs use their export dates).', 'samples'),
        issue('missing information', 'Lots of all chemicals not recorded.', 'inventory/substances'),
        issue('missing information', f'No McSAS fit for: {", ".join(no_fit) or "none"} (parameter table: "no signal from SAXS data").', 'analysis'),
        issue('missing information', 'Background measurement of n-decane (diluted SAXS) is named in the file headers but '
              'not in the dataset; only the 1-octadecene solvent files are.', 'instrument_data/saxs_subset/solvent'),
    ],
}, workflow=workflow(CAMP_NAME, [link(stem(p), p) for p in CHEM.values()],
                     [link(aid, OPT), link(sid_shap, SHAPA)] + [link(stem(f), f) for f in fits], top + groups))

written, unchanged, removed = B.finish(OUTGOING)
print(f'{len(written)} files written, {unchanged} unchanged, {removed} removed' + (f'; changed files in {OUTGOING}' if OUTGOING else ''))
print(f'{len(CHEM)} chemicals, {sum(len(v) for v in stocks.values())} stocks, {len(samples)} plate samples '
      f'+ {len(sx_samples)} SAXS-subset samples, {len(runs) + len(stock_runs) + 1} runs, {len(reads) + 1} plate reads, '
      f'{len(saxs_meas)} SAXS curves, {len(fits) + 3} analyses -> {OUT}')
