"""Build a NOMAD upload for the RRa-P3HT / SIS film series (Scheiwiller et al., Soft Matter 2024).

Project P3HT. A translator: it turns the legacy records published in the paper's ESI
(Sample_Info.csv tables + XSACT .dat exports) into PRG ELN entries. Everything that is not
specific to these records comes from the shared toolkit (tools/prg_eln) and core schema.

  - mints one lab ID per physical sample; every legacy identifier is kept as an alias
  - writes substances, instruments, a protocol, synthesis runs, a sample set, a campaign
  - links each instrument file to its sample from the file header (well code / sample name)
  - records what the old records leave open as issues (data rule G7)

Usage:
    python build_upload.py <ESI RawData dir> <ESI pdf> <output upload dir>
"""

import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'tools'))
from prg_eln.builder import (UploadBuilder, alias, component, issue, link, local_time, param,  # noqa: E402
                             ref, step, subject_of, subworkflow, task, workflow)
from prg_eln.ids import Minter, instrument_id, protocol_id, substance_id  # noqa: E402
from prg_eln.nxcansas import read_xsact, xsact_to_nxcansas  # noqa: E402

ESI, OUT = Path(sys.argv[1]), Path(sys.argv[2])
B = UploadBuilder(OUT, translator=__file__, readme=HERE.parent / 'project/README.md', schema_upload=True,
                  generated_by='examples/p3ht-sis-preview/tools/build_upload.py from the Scheiwiller 2024 ESI.')
ID = Minter('P3HT')
core = B.core
OPERATOR = 'S. C. Scheiwiller'
SAXS_DIR = ESI / 'SAXS_solid/Radially_Aligned/RRa-P3HT'
USAXS_DIR = ESI / 'USAXS_solid/150_RRa_P3HT'
XEUSS_TZ = 'America/Los_Angeles'


def header(path):
    h = {}
    for line in open(path, encoding='utf-8', errors='replace'):
        if not line.startswith('#'):
            break
        m = re.match(r'#\s*(\S+)\s+(.*\S)\s*$', line)
        if m and m.group(1) not in h:
            h[m.group(1)] = m.group(2)
    return h


# The paper's ESI PDF is not copied into the upload: it is published under the journal's licence, while
# NOMAD publishes everything under CC BY 4.0. Entries cite it by the paper's DOI instead.
ESI_REF = 'ESI of Scheiwiller et al., Soft Matter 2024, https://doi.org/10.1039/d4sm00495g'

# ----------------------------------------------------------------- inventory
def substance(key, sid, **d):
    return B.write(f'inventory/substances/{sid}.archive.yaml',
                   {'m_def': core('PRGSubstance'), 'name': sid, 'lab_id': sid, **d})


SUB = {
    'rra': substance('rra', substance_id('RRa-P3HT', 'RiekeMetals', '4007'),
        source_type='purchased',
        supplier_product_name='Regio-random poly(3-hexylthiophene-2,5-diyl), product 4007',
        provenance_note='Supplier, product and properties from Scheiwiller et al., Soft Matter 2024 (section 2a); '
                        'lot, date received and storage not recorded.',
        description='Regio-random poly(3-hexylthiophene). Supplier GPC and NMR are in ESI Fig. S2/S3 (' + ESI_REF + ').',
        supplier='Rieke Metals (Lincoln, NE, USA)', catalog_number='4007',
        number_average_molecular_weight=63.0, dispersity=2.4,
        pure_substance={'name': 'poly(3-hexylthiophene-2,5-diyl) repeat unit', 'molecular_formula': 'C10H14S'},
        bigsmiles='{[][$]C1=C(CCCCCC)C=C([$])S1[]}',  # non-directional [$]: regio-random couplings
        issues=[issue('missing information', 'Lot number, date received and storage were not recorded.', 'lot_number')]),
    'sis': substance('sis', substance_id('PS-PI-PS', 'Aldrich'),
        source_type='purchased',
        supplier_product_name='Polystyrene-block-polyisoprene-block-polystyrene, 22 wt% styrene',
        provenance_note='Supplier and GPC characterization from Scheiwiller et al., Soft Matter 2024 (section 2a, ESI Fig. S1); '
                        'catalog number, lot, date received and storage not recorded.',
        description='22 wt% styrene, A229-B2490-A229 triblock; Mw 217 000 Da and Mn 150 204 Da by GPC '
                    '(ESI Fig. S1; ' + ESI_REF + ').',
        supplier='Aldrich Chemistry (St. Louis, MO, USA)', number_average_molecular_weight=150.204,
        properties=[param(quantity='molecular weight', condition='weight-average', statistic='mean', value=217.0,
                          unit='kg/mol', method='GPC', role='result', source='translated from existing records')],
        bigsmiles='{[][$]CC([$])c1ccccc1[$]}{[$][$]CC=C(C)C[$],[$]CC([$])C(C)=C,[$]CC(C)([$])C=C[$]}'
                  '{[$][$]CC([$])c1ccccc1[]}',
        issues=[issue('missing information', 'Catalog number, lot, date received and storage were not recorded.',
                      'catalog_number'),
                issue('missing information', 'Polyisoprene microstructure not recorded: the BigSMILES lists the '
                      '1,4, 3,4 and 1,2 units of the middle block as alternatives.', 'bigsmiles')]),
    'cf': substance('cf', substance_id('chloroform', 'FisherChemical'),
        source_type='purchased', supplier_product_name='Chloroform',
        provenance_note='Supplier from Scheiwiller et al., Soft Matter 2024 (section 2a); '
                        'grade, catalog number, lot, date received and storage not recorded.',
        supplier='Fisher Chemical (Waltham, MA, USA)',
        pure_substance={'m_def': 'nomad.datamodel.metainfo.basesections.PubChemPureSubstanceSection',
                        'name': 'chloroform'}),
}


def instrument(desc, name, **d):
    iid = instrument_id(desc)
    return B.write(f'inventory/instruments/{iid}.archive.yaml',
                   {'m_def': core('PRGInstrument'), 'name': name, 'lab_id': iid, **d})


INST = {
    'xeuss': instrument('Xeuss-3.0', 'Xenocs Xeuss 3.0 SAXS/USAXS (UW)', manufacturer='Xenocs (Grenoble, France)',
                        model='Xeuss 3.0', time_zone=XEUSS_TZ,
                        description='Cu K-alpha microfocus source; SAXS/ESAXS configurations and Bonse-Hart USAXS module.'),
    'press': instrument('GeoKnight-D16', 'Geo Knight D16 Digital Combo Swing-Away Press',
                        manufacturer='Geo Knight & Co (Brockton, MA)', model='D16'),
    'hotplate': instrument('hot-plate', 'Laboratory hot plate', description='Model not recorded.'),
}

CAST_STEPS = [
    step('Co-dissolve CP and PS-PI-PS in chloroform', 'mix/stir', temperature_c=50),
    step('Pour onto borosilicate watch glass on hot plate', 'cast/coat/deposit', temperature_c=50),
    step('Slow evaporation under loose Al foil', 'dry/evaporate', duration_s=3600),
    step('Peel film; dry in fume hood overnight', 'dry/evaporate', comment='overnight'),
]


def press_steps(t_c):
    return [
        step('Press 1 in 15 mm circular shim (254 um), Kapton + steel plates', 'press', 300, t_c),
        step('Cut and restack', 'cut/stack'),
        step('Press 2', 'press', 300, t_c),
        step('Cut and restack', 'cut/stack'),
        step('Press 3', 'press', 900, t_c),
        step('Cool slowly to room temperature', 'cool', 3600),
    ]


PROT_ID = protocol_id('heat-pressed-blend-film-radial', '1.0')
PROTOCOL = B.write(f'protocols/{PROT_ID}.archive.yaml', {
    'm_def': core('PRGProtocol'),
    'name': 'Heat-pressed blend film, radial 3-press', 'lab_id': PROT_ID, 'version': '1.0',
    'description': 'Solution co-dissolution and casting followed by three radial heat presses '
                   '(Scheiwiller et al., Soft Matter 2024, section 2b). Press temperature is a design variable.',
    'literature_reference': 'https://doi.org/10.1039/d4sm00495g',
    'step_templates': CAST_STEPS + press_steps(150),
})

# ------------------------------------------------- legacy tables -> samples
legacy = list(csv.DictReader(open(SAXS_DIR / 'Sample_Info.csv', encoding='utf-8-sig')))
usaxs_tab = {r['Sample']: r for r in csv.DictReader(open(USAXS_DIR.parent / 'Sample_Info.csv', encoding='utf-8-sig'))}

saxs_files = {}
for f in sorted(SAXS_DIR.glob('*/*.dat')):
    h = header(f)
    well = h['Comment'].split(' - ')[0]
    group = 'Runs' if f.name.startswith('Runs') else 'Overnight_Run'
    saxs_files[(group, well)] = (f, h)

usaxs_files = {header(f)['Sample']: (f, header(f)) for f in sorted(USAXS_DIR.glob('*.dat'))}

# Sample IDs carry the date the sample was made. The legacy records do not contain synthesis
# dates, so translated samples use the series' earliest documented date (first SAXS measurement)
# and say so, in the description and as an issue.
SERIES_DATE = min(h['Date'] for _, h in saxs_files.values())[:10]
DATE_NOTE = (f'ID date {SERIES_DATE.replace("-", "")} is the earliest documented date of this series '
             '(first SAXS measurement); the synthesis date was not recorded.')
DATE_ISSUE = issue('missing information', 'Synthesis date not recorded; the ID uses the earliest documented '
                   'date of the series (first SAXS measurement).', 'lab_id date')
USAXS_NAME = {(1, 150): '1wtp_RRa_60kDa_150_SIS', (5, 150): '5wtp_RRa_60kDa_150_SIS',
              (10, 150): '10wtp_RRa_60kDa_150_SIS', (0, 150): '150_SIS'}
USAXS_LEGACY = {(float(r['wtp']), float(r['Temperature'])): s for s, r in usaxs_tab.items() if r['CP'] in ('RRa', 'None')}

samples, design_rows = [], []


def components(wt, source='translated from existing records'):
    comps = [component(SUB['sis'], source, mass_fraction=round(1 - wt / 100, 4))]
    if wt:
        comps.insert(0, component(SUB['rra'], source, mass_fraction=round(wt / 100, 4)))
    return comps


def film_params(cp, wt, mode, t_c):
    """Design and processing of a film as parameters (rule G10): roles of the substances, P3HT mass fraction, pressing."""
    T = dict(role='design', source='translated from existing records')
    out = [param(quantity='role', subject=subject_of(SUB['sis']), text='matrix', **T),
           param(quantity='role', subject=subject_of(SUB['cf']), text='solvent', **T)]
    if cp != 'none':
        out.append(param(quantity='role', subject=subject_of(SUB['rra']), text='conjugated polymer', **T))
    out.append(param(quantity='mass fraction', subject=subject_of(SUB['rra']), value=round(wt / 100, 6), **T))
    out.append(param(quantity='mode', condition='press', text=mode, **T))
    if t_c is not None:
        out += [param(quantity='temperature', condition='press', value=float(t_c), unit='degC', **T)]
        out += [param(quantity='duration', condition=c, value=v, unit='minute', **T)
                for c, v in (('press 1', 5.0), ('press 2', 5.0), ('press 3', 15.0), ('rest', 30.0))]
    return out


def make_sample(cp, wt, mode, t_c, legacy_row, group, well):
    label = f"{'RRa' if cp == 'RRa-P3HT' else 'SIS'}-{int(wt):02d}wt-{'cast' if t_c is None else f'{int(t_c)}C'}"
    if cp == 'none':
        label = f'SIS-control-{int(t_c)}C'
    lab_id = ID.sample(label, SERIES_DATE)
    aliases = []
    if legacy_row:
        aliases += [alias('legacy sample number', f"SAXS table #{legacy_row['Sample']}"),
                    alias('lab label', legacy_row['Name'])]
    u = USAXS_LEGACY.get((float(wt), float(t_c or 0)))
    if u and t_c == 150:
        aliases += [alias('legacy sample number', f'USAXS table #{u}'), alias('lab label', usaxs_tab[u]['Name'])]
    if (int(wt), t_c) in USAXS_NAME:
        aliases.append(alias('file stem', USAXS_NAME[(int(wt), t_c)]))
    if well:
        aliases.append(alias('plate and well', f'{group}:{well}'))
    d = {
        'm_def': core('PRGSample'),
        'name': lab_id,              # displayed name follows the ID convention; descriptor in sample_label
        'lab_id': lab_id,
        'kind': 'reference/control' if cp == 'none' else 'final',
        'status': 'complete',
        'sample_label': label,
        'parameters': film_params(cp, wt, mode, t_c),
        'components': components(wt),
        'aliases': aliases,
        'description': DATE_NOTE,
        'issues': [DATE_ISSUE],
    }
    if well:
        d['location'] = {'container': f'SAXS holder ({group})', 'position': well}
    if legacy_row and legacy_row.get('Align'):
        d['parameters'].append(param(quantity='legacy column', subject='Align', value=legacy_row['Align'], role='observed',
                                     source='translated from existing records'))
        d['issues'].append(issue('undocumented meaning', 'The legacy sample table has an "Align" column whose '
                                 'meaning is not documented; its value is kept as a parameter.', 'parameters/Align'))
    path = B.write(f'samples/{lab_id}.archive.yaml', d)
    design_rows.append({'sample_label': label, 'matrix': 'PS-PI-PS', 'solvent': 'chloroform',
                        'conjugated_polymer': cp, 'cp_weight_percent': wt, 'press_mode': mode,
                        'press_temperature_C': '' if t_c is None else t_c,
                        'press_time_1_min': '' if t_c is None else 5, 'press_time_2_min': '' if t_c is None else 5,
                        'press_time_3_min': '' if t_c is None else 15, 'rest_time_min': '' if t_c is None else 30,
                        'holder': f'SAXS holder ({group})' if well else '', 'position': well or ''})
    rec = dict(path=path, lab_id=lab_id, label=label, wt=wt, t=t_c, group=group, well=well, cp=cp)
    samples.append(rec)
    return rec


for row in sorted(legacy, key=lambda r: (int(r['Temperature']), float(r['wtp']))):
    t_c = None if row['press'] == 'dc' else float(row['Temperature'])
    mode = 'as cast' if t_c is None else 'radial 3-press'
    group = 'Runs' if row['Runs'] == 'Runs' else 'Overnight_Run'
    make_sample('RRa-P3HT', float(row['wtp']), mode, t_c, row, group, row['Well'])
make_sample('none', 0.0, 'radial 3-press', 150.0, None, None, None)  # SIS control (USAXS only)

# Each pressed film was first solution-cast (paper section 2b). Those cast films are recorded as
# intermediate samples so the provenance chain is explicit:
#   casting run -> cast film (intermediate) -> press run -> pressed film -> measurements.
# They have no numbers in the legacy tables, so they get new IDs and no aliases.
intermediates, cast_of = [], {}
for fin in [x for x in samples if x['t'] is not None]:
    label = f"{fin['label']}-castfilm"
    lab_id = ID.sample(label, SERIES_DATE)
    path = B.write(f'samples/{lab_id}.archive.yaml', {
        'm_def': core('PRGSample'),
        'name': lab_id, 'lab_id': lab_id, 'kind': 'intermediate', 'status': 'complete',
        'description': f"Solution-cast film before heat pressing into {fin['lab_id']}. "
                       'Not numbered in the legacy records; added from the published protocol. ' + DATE_NOTE,
        'sample_label': label, 'parameters': film_params(fin['cp'], fin['wt'], 'as cast', None),
        'components': components(fin['wt']),
        'issues': [DATE_ISSUE],
    })
    rec = dict(path=path, lab_id=lab_id, label=label, wt=fin['wt'], t=None, group=None, well=None, cp=fin['cp'])
    intermediates.append(rec)
    cast_of[fin['path']] = rec
    doc = B.read(fin['path'])
    doc['data']['derived_from'] = [ref(path)]
    B.write(fin['path'], doc['data'])
as_cast = [x for x in samples if x['t'] is None]

(B.out / 'samplesets').mkdir(exist_ok=True)
with open(B.out / 'samplesets/design_table_RRa-P3HT_series.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(design_rows[0]))
    w.writeheader()
    w.writerows(design_rows)

SET_ID = ID.sample_set('RRa-P3HT-SIS-series')
SET = B.write(f'samplesets/{SET_ID}.archive.yaml', {
    'm_def': core('PRGSampleSet'),
    'name': 'RRa-P3HT / SIS film series (as cast, 110, 150, 250 C)', 'lab_id': SET_ID,
    'purpose': '<p>Effect of RRa-P3HT loading (1-15 wt%) and press temperature on PS-PI-PS morphology.</p>',
    'design_files': ['samplesets/design_table_RRa-P3HT_series.csv'],
    'entities': [{'reference': ref(s['path']), 'lab_id': s['lab_id']} for s in samples + intermediates],
})

# ----------------------------------------------------------- synthesis runs
REST_ISSUE = issue('conflict', 'The sample table lists a 30 min rest time; the paper states 60 min cooling. '
                   'Which one was used is not recorded.', 'steps/Cool slowly to room temperature')
runs = []
cast_id = ID.run('solution-cast', SERIES_DATE)
runs.append(B.write(f'runs/{cast_id}.archive.yaml', {
    'm_def': core('PRGSynthesisRun'),
    'name': 'Solution casting of RRa-P3HT/SIS and SIS-only films',
    'lab_id': cast_id, 'mode': 'manual', 'operator': OPERATOR, 'protocol': ref(PROTOCOL),
    'method': 'solution casting',
    'input_materials': [ref(SUB['rra']), ref(SUB['sis']), ref(SUB['cf'])],
    'instruments': [{'reference': ref(INST['hotplate'])}],
    'samples': [{'reference': ref(s['path']), 'lab_id': s['lab_id']} for s in as_cast + intermediates],
    'steps': CAST_STEPS,
    'issues': [DATE_ISSUE],
},
    # NOMAD's Process normalizer fills only workflow outputs (samples); inputs are given here.
    workflow={'inputs': [link('RRa-P3HT', SUB['rra']), link('PS-PI-PS', SUB['sis']), link('Chloroform', SUB['cf'])]}))
for t_c in [110.0, 150.0, 250.0]:
    batch = [s for s in samples if s['t'] == t_c]
    rid = ID.run(f'heat-press-{int(t_c)}C', SERIES_DATE)
    runs.append(B.write(f'runs/{rid}.archive.yaml', {
        'm_def': core('PRGSynthesisRun'),
        'name': f'Radial 3-press at {int(t_c)} C',
        'lab_id': rid, 'mode': 'manual', 'operator': OPERATOR, 'protocol': ref(PROTOCOL),
        'method': 'heat pressing',
        'instruments': [{'reference': ref(INST['press'])}],
        'samples': [{'reference': ref(s['path']), 'lab_id': s['lab_id']} for s in batch],
        'steps': press_steps(t_c)[:-1] + [dict(press_steps(t_c)[-1], deviation=(
            'Sample table lists rest time 30 min; paper states 60 min cooling. Unresolved in legacy records.'))],
        'issues': [REST_ISSUE, DATE_ISSUE],
    }, workflow={'inputs': [link(cast_of[s['path']]['lab_id'], cast_of[s['path']]['path']) for s in batch]}))

# -------------------------------------------- measurements (header-linked)
# Each curve is kept as produced (.dat) and converted to NeXus NXcanSAS (.nxs), the standard
# for reduced SAS data. NOMAD parses the .nxs as its own entry; the ELN measurement links to it.
meas, meas_info = [], []


def add_measurement(technique, s, f, h, dest_dir, extra):
    dest = B.copy(f, f'{dest_dir}/{f.name}')
    nxs = dest[:-4] + '.nxs'
    xsact_to_nxcansas(B.out / dest, B.out / nxs, sample_name=s['lab_id'], title=f'{technique} {s["label"]}',
                      technique=technique)
    _, _, q, i_q, _ = read_xsact(B.out / dest)
    mid = ID.measurement(technique, s['label'], h['Date'][:10] if 'Date' in h else SERIES_DATE)
    B.add_sample_scattering(s['path'], technique, mid, q, i_q)   # shown on the sample's own entry
    path = B.write(f'measurements/{mid}.archive.yaml', {
        'm_def': core('ScatteringCurveMeasurement'),
        'name': mid, 'lab_id': mid,
        'technique': technique, 'measurement_mode': 'ex situ', 'method': technique,
        **({'datetime': local_time(h['Date'], XEUSS_TZ)} if 'Date' in h else {}),
        'samples': [{'reference': ref(s['path']), 'lab_id': s['lab_id']}],
        'instruments': [{'reference': ref(INST['xeuss'])}],
        'data_reduction': 'Xenocs XSACT (merged configurations, q-range selected)',
        **extra,
        'data_file': dest,
        'nexus_file': nxs,
        'results': [{'name': f'{technique} curve {s["lab_id"]}',
                     'nexus_entry': ref(nxs),
                     'q_min': float(q.min()), 'q_max': float(q.max()), 'n_points': int(len(q))}],
    })
    meas.append(path)
    meas_info.append(dict(path=path, sample=s, technique=technique))


for s in samples:
    if s['well'] and (s['group'], s['well']) in saxs_files:
        f, h = saxs_files[(s['group'], s['well'])]
        add_measurement('SAXS', s, f, h, f'instrument_data/saxs/{f.parent.name.replace(" ", "_")}', {
            'holder_position': s['well'],
            'configuration': h['Comment'].split(' - ')[1],
            'sample_detector_distance': float(h['SampleDistance']),
            'wavelength': float(h['Wavelength']),
            'exposure_time': float(h['ExposureTime']),
        })
    key = USAXS_NAME.get((int(s['wt']), s['t']))
    if key and key in usaxs_files:
        f, h = usaxs_files[key]
        add_measurement('USAXS', s, f, h, 'instrument_data/usaxs/150_RRa_P3HT', {
            'header_sample_name': h['Sample'],
            'transmission': float(h['Transmission']),
        })

# --------------------------------------------------------------- campaign
# The campaign's workflow2 is written explicitly: every task carries its inputs and outputs, so
# NOMAD can connect substances -> runs -> samples -> measurements -> curves, grouped by condition.
sub_links = [link('RRa-P3HT', SUB['rra']), link('PS-PI-PS', SUB['sis']), link('Chloroform', SUB['cf'])]
sample_link = {s['path']: link(s['lab_id'], s['path']) for s in samples + intermediates}


def curve_link(m):
    return link(f'{m["technique"]} curve {m["sample"]["lab_id"]}', ref(m['path'], 'data/results/0'))


# Top level: the casting run, then one sub-workflow per processing condition.
tasks = [task(runs[0], sub_links, [sample_link[s['path']] for s in as_cast + intermediates])]
curve_links = []
groups = [('As cast', None, None)] + [(f'Pressed {int(t)} °C', r, t) for r, t in zip(runs[1:], [110.0, 150.0, 250.0])]
for title, run, t_c in groups:
    finals = [x for x in samples if x['t'] == t_c]
    sub_tasks = []
    if run is None:  # as-cast films go straight to measurement
        sub_in = [sample_link[x['path']] for x in finals]
    else:
        sub_in = [sample_link[cast_of[x['path']]['path']] for x in finals]
        sub_tasks.append(task(run, sub_in, [sample_link[x['path']] for x in finals]))
    sub_out = []
    for m in [m for m in meas_info if m['sample']['t'] == t_c]:
        out = curve_link(m)
        sub_out.append(out)
        sub_tasks.append(task(m['path'], [sample_link[m['sample']['path']]], [out]))
    curve_links += sub_out
    tasks.append(subworkflow(title, sub_in, sub_out, sub_tasks))

CAMP_ID = ID.campaign('RRa-P3HT-SIS-films')
CAMP_NAME = 'Morphology of RRa-P3HT / SIS heat-pressed films'
B.write(f'campaign/{CAMP_ID}.archive.yaml', {
    'm_def': core('PRGCampaign'),
    'name': CAMP_NAME, 'lab_id': CAMP_ID, 'project': 'P3HT', 'readme': B.readme,
    'goal': '<p>Determine how regio-random P3HT loading and press temperature change the '
            'nanostructure of PS-PI-PS elastomer films (SAXS and USAXS).</p>',
    'sample_sets': [ref(SET)],
    'publications': [{'DOI_number': '10.1039/d4sm00495g'}],
    'issues': [DATE_ISSUE, REST_ISSUE],
}, workflow=workflow(CAMP_NAME, sub_links, curve_links, tasks))

print(f'{len(samples)} samples (+{len(intermediates)} intermediate cast films), {len(runs)} runs, '
      f'{len(meas)} measurements -> {OUT}')
B.finish()
