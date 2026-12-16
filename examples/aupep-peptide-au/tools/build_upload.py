"""Build a NOMAD upload for the peptide-directed Au nanoparticle campaign (Lachowski et al., Digital Discovery 2022).

Project AUPEP. A translator: it turns the published dataset (Zenodo 10.5281/zenodo.6588769) into PRG ELN
entries with the shared toolkit. The upload uses the shared PRG schema upload (schema/shared_upload.yaml):
its entries point at the schema there instead of carrying a copy.

  chemicals (HAuCl4, HEPES, water, 7 peptides) -> OT-2 plate syntheses
  -> UV-Vis series: 7 peptides x 64 conditions = 448 samples -> 14 plate reads (Epoch 2), water-subtracted spectra
  -> USAXS series: 6 peptides x 40 conditions = 240 samples (separate syntheses) -> USAXS at APS 9-ID-C
     (desmeared curves as NXcanSAS) -> AUTORG Guinier analysis (Rg per sample)

Not yet included (added later with `add`): UV-Vis kinetics, pyrene fluorescence (CMC), the MZ2 SAXS
cylinder fit, electron microscopy.

Usage:
    python build_upload.py <dataset dir (Data_Share)> <output upload dir> [<outgoing dir>]
"""

import csv
import sys
from collections import OrderedDict
from pathlib import Path

import h5py
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'tools'))
from prg_eln.batch import descriptor_from_template  # noqa: E402
from prg_eln.builder import (UploadBuilder, alias, component, entry_stem, issue, link, local_time, param, subject_of,  # noqa: E402
                             ref, step, subworkflow, task, workflow)
from prg_eln.chemistry import sequence_structure  # noqa: E402
from prg_eln.ids import PROJECTS, Minter, instrument_id, protocol_id, substance_id  # noqa: E402
from prg_eln.nxcansas import write_nxcansas  # noqa: E402
from prg_eln.nxoptical import write_nxoptical  # noqa: E402
from prg_eln.spectra import axis_range, spectra_figure  # noqa: E402

DATA, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUTGOING = Path(sys.argv[3]) if len(sys.argv) > 3 else None
UV = DATA / 'Data/2021_12_30_Prepared_UV_Vis_Data'
SAS = DATA / 'Data/USAXS'
B = UploadBuilder(OUT, translator=__file__, readme=HERE.parent / 'project/README.md',
                  generated_by='examples/aupep-peptide-au/tools/build_upload.py from Zenodo 10.5281/zenodo.6588769.',
                  schema_upload=True)
ID = Minter('AUPEP')
core = B.core
PAPER = 'Lachowski et al., Digital Discovery 2022, 1, 427'
DOI = 'https://doi.org/10.1039/d2dd00017b'
LAB_TZ, APS_TZ = 'America/Los_Angeles', 'America/Chicago'
TEMPLATE = PROJECTS['AUPEP']['descriptor']
stem = entry_stem


def need(rows, cols, source):
    """Stop if a source table lacks an expected column (translators fail loudly)."""
    missing = [c for c in cols if c not in rows[0]]
    if missing:
        sys.exit(f'{source}: missing columns {missing}')
    return rows


# ------------------------------------------------------------------ chemicals
LOT_ISSUE = issue('missing information', 'Lot, date received and storage not recorded.', 'lot_number')


def chemical(substance, supplier, grade=None, pubchem=None, **extra):
    sid = substance_id(substance, supplier)
    d = {'m_def': core('PRGSubstance'), 'name': sid, 'lab_id': sid, 'source_type': 'purchased',
         'supplier': supplier.replace('SigmaAldrich', 'Sigma-Aldrich').replace('EMDChemicals', 'EMD Chemicals'),
         'provenance_note': f'Supplier and grade from {PAPER}, section 2.1.', 'issues': [LOT_ISSUE], **extra}
    if grade:
        d['grade'] = grade
    if pubchem:
        d['pure_substance'] = {'m_def': 'nomad.datamodel.metainfo.basesections.PubChemPureSubstanceSection', 'name': pubchem}
    return B.write(f'inventory/substances/{sid}.archive.yaml', d)


CHEM = {
    'HAuCl4': chemical('HAuCl4-trihydrate', 'SigmaAldrich', '>= 99.9%', 'Gold(III) chloride trihydrate'),
    'HEPES': chemical('HEPES', 'EMDChemicals', None, 'HEPES'),
}
water_id = substance_id('water', 'Millipore-DirectQ3UV')
CHEM['water'] = B.write(f'inventory/substances/{water_id}.archive.yaml', {
    'm_def': core('PRGSubstance'), 'name': water_id, 'lab_id': water_id, 'source_type': 'made on site',
    'description': 'Ultrapure water, 18.2 MOhm cm, Direct-Q 3 UV system (Millipore Corporation).',
    'provenance_note': f'{PAPER}, section 2.2.',
    'pure_substance': {'m_def': 'nomad.datamodel.metainfo.basesections.PubChemPureSubstanceSection', 'name': 'water'}})

# Peptides (Table 1 of the paper; molecular weights as used by the OT-2 script, Synthesis_Protocol/Example.ipynb).
# All from Biomatik, HPLC-purified to > 95 %, lyophilized trifluoroacetate salt.
PEPTIDES = OrderedDict([
    ('Z2', ('RMRMKMK', None, 980.3)), ('MZ2', ('RMRMKMK', 'myristoyl', 1190.7)), ('MZ2R', (None, 'myristoyl', 1190)),
    ('PZ2', ('RMRMKMK', 'palmitoyl', 1218.72)), ('Z2M6I', ('RMRMKIK', None, 962)), ('Z2M246I', ('RIRIKIK', None, 926)),
    ('AG3', ('AYSSGAPPMPPF', None, 1221.6)),
])
for name, (seq, tail, mw) in PEPTIDES.items():
    desc = (f'Peptide {name}: sequence {seq or "see issue"}' + (f', N-terminal {tail} tail' if tail else '')
            + f'. Molecular weight used by the OT-2 script: {mw} g/mol. HPLC-purified to > 95 % by the supplier; '
            'lyophilized trifluoroacetate salt used without further purification.')
    issues = [LOT_ISSUE]
    if name == 'MZ2R':
        issues.append(issue('conflict', 'Sequence: the paper (Table 1) gives KMKRMRM; the dataset README gives KMKMRMR. '
                            'The paper text calls MZ2R "a reversed sequence" of Z2 (RMRMKMK), whose reverse is KMKMRMR. '
                            'Not resolved here.', 'description'))
    # Structure from the sequence: free termini (not stated in the sources) reproduce the script's molecular
    # weights within 1 g/mol, so they are used and recorded as an inferred value. MZ2R's two candidate
    # sequences have the same composition: formula and mass are known, SMILES is not.
    struct = sequence_structure(seq or PEPTIDES['MZ2'][0], 'peptide', tail)
    if abs(struct['molar_mass'] - mw) > 1.0:  # the script rounds some values (MZ2R 1190)
        raise SystemExit(f'{name}: molar mass from the sequence {struct["molar_mass"]} differs from the script\'s {mw}')
    pure = {'name': f'peptide {name}', 'molecular_formula': struct['molecular_formula'], 'molar_mass': struct['molar_mass'],
            'monoisotopic_mass': struct['monoisotopic_mass']}
    if seq:
        pure.update(smile=struct['smile'], inchi=struct['inchi'], inchi_key=struct['inchi_key'])
    issues.append(issue('other', f'Inferred: termini are not stated; formula, mass and structure assume a free N-terminus'
                        f'{" (after the " + tail + " group)" if tail else ""} and a free C-terminal acid, which give '
                        f'{struct["molar_mass"]} g/mol against {mw} g/mol in the OT-2 script. The trifluoroacetate '
                        'counter-ions are not included.', 'pure_substance'))
    sid = substance_id(f'peptide-{name}', 'Biomatik')
    d = {'m_def': core('PRGSubstance'), 'name': sid, 'lab_id': sid, 'source_type': 'purchased', 'supplier': 'Biomatik Corporation',
         'grade': 'HPLC > 95 %, trifluoroacetate salt', 'description': desc,
         'provenance_note': f'{PAPER}, section 2.1 and Table 1. Formula and structure computed from the sequence (RDKit).',
         'sequence_type': 'peptide', 'pure_substance': pure, 'issues': issues, 'aliases': [alias('lab label', name)]}
    if seq:
        d['sequence'] = seq
    if tail:
        d['sequence_modifications'] = f'N-terminal {tail}'
    CHEM[name] = B.write(f'inventory/substances/{sid}.archive.yaml', d)

# ---------------------------------------------------------------- instruments
def instrument(desc, name, **d):
    iid = instrument_id(desc)
    return B.write(f'inventory/instruments/{iid}.archive.yaml', {'m_def': core('PRGInstrument'), 'name': name, 'lab_id': iid, **d})


INST = {
    'ot2': instrument('OT-2', 'Opentrons OT-2 liquid handler', manufacturer='Opentrons', model='OT-2', acts_as_agent=True,
                      description='Single-channel P300 and P50 pipettes (OT-2 script in the dataset).'),
    'epoch': instrument('BioTek-Epoch-2', 'BioTek Epoch 2 microplate spectrophotometer', manufacturer='BioTek',
                        model='Epoch 2', time_zone=LAB_TZ),
    'usaxs': instrument('APS-9IDC-USAXS', 'USAXS instrument, APS beamline 9-ID-C',
                        facility='Advanced Photon Source (Argonne National Laboratory), beamline 9-ID-C', time_zone=APS_TZ,
                        description='Bonse-Hart ultra-small-angle X-ray scattering; 21 keV, beam 0.8 mm x 0.8 mm, '
                                    f'90 s per sample ({PAPER}, section 2.5).'),
}

# ------------------------------------------------------------------ protocol
SYN_STEPS = [
    step('Prepare stocks in ultrapure water: peptide 5e-2 wt% (about 0.5 mM), HEPES 1e-1 or 1e-2 wt% (4.18 or 0.418 mM), '
         'HAuCl4 1e-1 wt% (about 2.93 mM)', 'dissolve'),
    step('Dispense peptide stock into the 48-well plate', 'dispense/add', tool='OT-2'),
    step('Dispense HEPES stock', 'dispense/add', tool='OT-2'),
    step('Dispense water to volume', 'dispense/add', tool='OT-2'),
    step('Dispense HAuCl4 stock last and pipette up and down to mix', 'dispense/add', tool='OT-2'),
    step('Cover the plate and let react at room temperature', 'wait/age'),
]
pid = protocol_id('AuNP-peptide-OT2-synthesis', '1.0')
PROT = B.write(f'protocols/{pid}.archive.yaml', {
    'm_def': core('PRGProtocol'), 'name': 'Au nanoparticle synthesis with peptide and HEPES on the OT-2', 'lab_id': pid,
    'version': '1.0', 'step_templates': SYN_STEPS, 'literature_reference': DOI,
    'description': f'{PAPER}, section 2.2; order of addition from the OT-2 script (Synthesis_Protocol/Example.ipynb).'})

VOLUME_ISSUE = issue('missing information', 'Reaction volume per well not recorded for these plates (the example OT-2 '
                     'script in the dataset uses 0.8 mL, for a later run).', 'total_volume')

# ------------------------------------------------------------------ samples
def sample_record(row, series):
    """row: concentrations in mol/L, peptide name, UID. series: 'uvvis' or 'usaxs'."""
    pep = row['peptide_name']
    uM = lambda c: float(f'{float(c) * 1e6:.12g}')   # mol/L -> umol/L without float noise (6.84e-5 -> 68.4)
    design = dict(peptide=pep, peptide_uM=uM(row['peptide']), haucl4_uM=uM(row['HAuCl4']), hepes_uM=uM(row['hepes']))
    label = descriptor_from_template(TEMPLATE, design)
    uid = row['UID']
    date = uid[:10]
    sid = ID.sample(label, date)
    comps = []
    if design['peptide_uM'] > 0:
        comps.append(component(CHEM[pep], 'planned', molar_concentration=float(row['peptide'])))
    comps.append(component(CHEM['HAuCl4'], 'planned', molar_concentration=float(row['HAuCl4'])))
    if design['hepes_uM'] > 0:
        comps.append(component(CHEM['HEPES'], 'planned', molar_concentration=float(row['hepes'])))
    comps.append(component(CHEM['water'], 'planned'))
    slot, well = uid.split('_')[-2][1:], uid.split('_')[-1]
    conc = [param(quantity='molar concentration', subject=subject_of(CHEM[k]), value=design[f'{c}_uM'], unit='umol/L',
                  role='design', source='translated from existing records')
            for k, c in ((pep, 'peptide'), ('HAuCl4', 'haucl4'), ('HEPES', 'hepes'))]
    d = {'m_def': core('PRGSample'), 'name': sid, 'lab_id': sid, 'sample_label': label, 'kind': 'final',
         'status': 'complete', 'parameters': conc,
         'description': (f'Well {well} (deck slot {slot}) of the {pep} batch of {date}'
                         + (' (no-peptide control of this batch).' if design['peptide_uM'] == 0 else '.')),
         'components': comps,
         'location': {'container': f'AUPEP-{date}-{pep}-slot{slot}', 'position': well},
         'aliases': [alias('lab label', uid)], 'issues': [VOLUME_ISSUE]}
    path = B.write(f'samples/{series}/{date}_{pep}/{sid}.archive.yaml', d)
    return dict(path=path, id=sid, label=label, uid=uid, date=date, pep=pep, slot=slot, well=well, data=d)


uv_rows = need(list(csv.DictReader(open(UV / '4x4x4_SI.csv'))),
               ['peptide', 'HAuCl4', 'hepes', 'Slot', 'LabwareType', 'WellCode', 'UID', 'peptide_name'], '4x4x4_SI.csv')
sas_rows = need(list(csv.DictReader(open(SAS / 'USAXS_SI.csv'))),
                ['peptide', 'HAuCl4', 'hepes', 'UID', 'peptide_name', 'Filename'], 'USAXS_SI.csv')
uv_samples = [dict(sample_record(r, 'uvvis'), row=r) for r in uv_rows]
sas_samples = [dict(sample_record(r, 'usaxs'), row=r) for r in sas_rows]
if len(uv_samples) != 448 or len(sas_samples) != 240:
    sys.exit(f'expected 448 UV-Vis and 240 USAXS samples, found {len(uv_samples)} and {len(sas_samples)}')

# --------------------------------------------------------------------- runs
runs = OrderedDict()   # (series, date, peptide) -> path


def make_run(series, date, pep, members):
    rid = ID.run(f'{pep}-{series}', date)
    ins = [CHEM[pep], CHEM['HAuCl4'], CHEM['HEPES'], CHEM['water']]
    slots = sorted({m['slot'] for m in members})
    path = B.write(f'runs/{rid}.archive.yaml', {
        'm_def': core('PRGSynthesisRun'), 'name': f'{pep} batch, {date} ({"UV-Vis series" if series == "uvvis" else "USAXS series"})',
        'lab_id': rid, 'mode': 'robotic', 'protocol': ref(PROT), 'method': 'peptide-directed Au nanoparticle synthesis',
        'input_materials': [ref(p) for p in ins], 'instruments': [{'reference': ref(INST['ot2'])}],
        'samples': [{'reference': ref(m['path']), 'lab_id': m['id']} for m in members], 'steps': SYN_STEPS,
        'description': f'{len(members)} wells on deck slot(s) {", ".join(slots)} '
                       f'({members[0]["row"].get("LabwareType") or "48-well plate"}).',
        'code_version': 'OT-2 script in the dataset (Synthesis_Protocol/Example.ipynb)',
        'issues': [issue('missing information', 'Which stock (concentrated or dilute) was used for each well, and the '
                         'start time, are not recorded.', 'steps')]},
        workflow={'inputs': [link(stem(p), p) for p in ins]})
    runs[(series, date, pep)] = dict(path=path, ins=ins, outs=[m['path'] for m in members], id=rid)


for series, group in (('uvvis', uv_samples), ('usaxs', sas_samples)):
    keys = OrderedDict()
    for s in group:
        keys.setdefault((s['date'], s['pep']), []).append(s)
    for (date, pep), members in keys.items():
        make_run(series, date, pep, members)

# -------------------------------------------------------------- UV-Vis plate reads
# One entry per synthesis plate (deck slot) and read; one result per well. The files hold the raw
# absorbance and the absorbance after subtracting water; the water-subtracted one (used in the paper)
# is the signal here, and both stay in the kept files.
reads = []
plates = OrderedDict()
for s in uv_samples:
    plates.setdefault((s['date'], s['pep'], s['slot']), []).append(s)
for (date, pep, slot), members in plates.items():
    mid = ID.measurement('UVVIS', f'{pep}-slot{slot}', date)
    folder = f'instrument_data/uvvis/{mid}'
    results, rows = [], []
    axis = None
    for s in members:
        f = UV / f'{s["uid"]}.txt'
        a = np.loadtxt(f, delimiter=',', skiprows=1)
        header = open(f).readline().strip().split(',')
        if header != ['wavelength', 'absorbance', 'subtracted_absorbance']:
            sys.exit(f'{f}: unexpected columns {header}')
        B.copy(f, f'{folder}/{f.name}')
        x, y = a[:, 0].tolist(), a[:, 2].tolist()
        axis = axis or x
        rows.append((x, y))
        results.append({'name': s['well'], 'sample': ref(s['path']), 'sample_lab_id': s['id'], 'position': s['well'],
                         'wavelength': x, 'signal': y, 'signal_label': 'absorbance (water subtracted)',
                         'signal_unit': 'dimensionless'})
        B.add_sample_spectrum(s['path'], 'UV-Vis absorbance', f'{mid} (water subtracted, BioTek Epoch 2)', x, y, 'Absorbance')
    nxs = f'{folder}/{mid}.nxs'
    write_nxoptical(B.out / nxs, axis, rows, experiment_type='transmission spectroscopy', signal_name='absorbance',
                    signal_units='', title=f'UV-Vis absorbance, {pep} batch {date}, deck slot {slot}', instrument='BioTek Epoch 2',
                    sample_name=f'AUPEP-{date}-{pep}-slot{slot} ({len(results)} wells)',
                    sample_ids=[r['sample_lab_id'] for r in results], positions=[r['position'] for r in results],
                    description='Absorbance minus the absorbance of water, as in the published files.')
    start, stop, stepw = axis_range(axis)
    d = {'m_def': core('SpectroscopyMeasurement'), 'name': mid, 'lab_id': mid, 'technique': 'UV-Vis absorbance',
         'method': 'UV-Vis absorbance', 'measurement_mode': 'ex situ',
         'samples': [{'reference': ref(s['path']), 'lab_id': s['id']} for s in members],
         'instruments': [{'reference': ref(INST['epoch'])}], 'container': f'AUPEP-{date}-{pep}-slot{slot}',
         'plate_type': members[0]['row']['LabwareType'],
         'sample_preparation': 'Read in the synthesis plate, undiluted, 24 h after synthesis.',
         'data_file': f'{folder}/{members[0]["uid"]}.txt', 'nexus_file': nxs, 'nexus_entry': ref(nxs),
         'figures': spectra_figure(rows, [f'{r["position"]} {r["sample_lab_id"]}' for r in results],
                                   f'UV-Vis absorbance: {pep} batch {date}, deck slot {slot}', ylabel='Absorbance (water subtracted)'),
         'wavelength_start': start, 'wavelength_stop': stop,
         'description': f'{len(results)} wells, one text file per well in {folder}/ (wavelength, absorbance, absorbance '
                        'minus water). The results hold the water-subtracted absorbance.',
         'results': results,
         'issues': [issue('missing information', 'Read date and time not recorded; the ID uses the synthesis date (the paper '
                          'says samples were measured 24 h after synthesis).', 'datetime'),
                    issue('missing information', 'Plate reads are kept as one text file per well; the reader\'s own export '
                          'is not in the dataset.', 'data_file')]}
    if stepw:
        d['wavelength_step'] = stepw
    path = B.write(f'measurements/uvvis/{mid}.archive.yaml', d)
    reads.append(dict(path=path, id=mid, samples=members, key=(date, pep)))

# -------------------------------------------------------------------- USAXS
def note(group, key):
    if key not in group:
        return None
    v = group[key][()]
    v = v[0] if isinstance(v, np.ndarray) and v.shape else v
    return v.decode() if isinstance(v, bytes) else v


def holder_well(stem_):
    """File stems name the USAXS holder plate and well as A2_P16_0290 or P1_A2_0301."""
    a, b, scan = stem_.split('_')
    return (b, a, scan) if a[0] != 'P' else (a, b, scan)


rg_rows = need(list(csv.DictReader(open(SAS / 'dsm_rg.csv'))), ['File', 'Rg', 'Rg StDev', 'Aggregated'], 'dsm_rg.csv')
RG = {r['File'].replace('_SubBack.txt', ''): r for r in rg_rows}
usaxs = []
for s in sas_samples:
    fname = s['row']['Filename']
    fstem = Path(fname).stem
    holder, hwell, scan = holder_well(fstem)
    with h5py.File(SAS / 'DSM_Nexus' / fname) as h:
        e = list(h)[0]
        g = h[e][e]
        q, i, di = g['Q'][()], g['I'][()], g['Idev'][()]
        if g['Q'].attrs.get('units') != '1/angstrom' or g['I'].attrs.get('units') != '1/cm':
            sys.exit(f'{fname}: unexpected units {dict(g["Q"].attrs)} {dict(g["I"].attrs)}')
        n = g['IGORWaveNote']
        stamp, wl, thick = str(note(n, 'DATE')), float(note(n, 'DCM_wavelength')), note(n, 'SampleThickness')
        datafile, comment = note(n, 'DATAFILE'), note(n, 'COMMENT')
    mid = ID.measurement('USAXS', s['label'], stamp[:10])
    folder = f'instrument_data/usaxs/{mid}'
    dsm = B.copy(SAS / 'DSM_Nexus' / fname, f'{folder}/desmeared_{fname}')
    smr = B.copy(SAS / 'SMR_Nexus' / fname, f'{folder}/smeared_{fname}')
    sub = B.copy(SAS / 'DSM_sub_AUTORG' / f'{fstem}_SubBack.txt', f'{folder}/{fstem}_SubBack.txt')
    nxs = f'{folder}/{mid}.nxs'
    write_nxcansas(B.out / nxs, q, i, di, sample_name=s['id'], title=f'USAXS {s["label"]}', run=fstem,
                   instrument='USAXS, APS 9-ID-C', radiation='Synchrotron X-ray Source', i_units='1/cm',
                   wavelength_angstrom=wl, sample_details=f'holder plate {holder}, well {hwell}',
                   process_name='Indra (APS USAXS) reduction, Lake desmearing (Irena, Igor Pro)', process_date=stamp,
                   process_description=f'Desmeared USAXS curve converted from {fname} (NXcanSAS exported by Igor Pro).')
    good = (i > 0) & (q > 0)
    B.add_sample_scattering(s['path'], 'USAXS', f'{mid} (desmeared, APS 9-ID-C)', q[good], i[good])
    usaxs.append(dict(sample=s, id=mid, path=B.write(f'measurements/usaxs/{s["pep"]}/{mid}.archive.yaml', {
        'm_def': core('ScatteringCurveMeasurement'), 'name': mid, 'lab_id': mid, 'technique': 'USAXS', 'method': 'USAXS',
        'measurement_mode': 'ex situ', 'datetime': local_time(stamp, APS_TZ),
        'samples': [{'reference': ref(s['path']), 'lab_id': s['id']}], 'instruments': [{'reference': ref(INST['usaxs'])}],
        'holder_position': f'{holder}:{hwell}', 'header_sample_name': comment,
        'sample_environment': f'Custom 48-well plate assembly between two Kapton windows; sample thickness {thick} '
                              f'(file value; the paper gives 10 mm) ({PAPER}, section 2.5)',
        'wavelength': wl * 1e-10,
        'data_reduction': 'Indra (beamline standard reduction); desmeared by the Lake method with the Igor macros '
                          f'({PAPER}, section 2.5). The *_SubBack.txt file has a flat high-q background subtracted, for AUTORG.',
        'aliases': [alias('file stem', fstem), alias('instrument run number', int(scan)), alias('lab label', s['uid'])],
        'data_file': dsm, 'nexus_file': nxs, 'raw_files': [smr, sub],
        'results': [{'name': f'USAXS curve {s["id"]}', 'nexus_entry': ref(nxs), 'q_min': float(q.min()),
                     'q_max': float(q.max()), 'n_points': int(len(q))}],
        'description': f'Desmeared curve (absolute intensity, 1/cm), smeared curve and the background-subtracted curve '
                       f'used for AUTORG. Instrument file {datafile}.',
        'issues': [issue('missing information', 'Blank (empty cell) measurement not in the dataset.', 'background')]})))

# AUTORG: Rg per sample from dsm_rg.csv, written to the samples (source: derived)
AUTORG = 'Guinier fit (ATSAS AUTORG), dsm_rg.csv'
no_rg = []
for m in usaxs:
    s = m['sample']
    r = RG.get(Path(s['row']['Filename']).stem)
    pars = []
    if r and r['Rg'] not in ('', 'nan'):
        pars = [param(quantity='radius of gyration', value=float(r['Rg']), unit='angstrom', uncertainty=float(r['Rg StDev']),
                      method=AUTORG, role='result', source='derived'),
                param(quantity='fit quality', condition='Guinier', value=float(r['Quality']), method=AUTORG,
                      role='result', source='parsed'),
                param(quantity='legacy column', subject='Aggregated', value=float(r['Aggregated']), method=AUTORG,
                      role='result', source='parsed')]
        s['data']['parameters'] = s['data']['parameters'] + pars
        s['data']['issues'] = s['data']['issues'] + [issue('other', 'Inferred: Rg unit taken as angstrom because q is in 1/angstrom; '
                                                           'dsm_rg.csv states no unit.', 'radius of gyration')]
        B.write(s['path'], s['data'])
    else:
        no_rg.append(s['id'])
unmatched = sorted(set(RG) - {Path(s['row']['Filename']).stem for s in sas_samples})
rg_files = [B.copy(SAS / n, f'analysis/autorg/{n}') for n in ('dsm_rg.csv', 'USAXS_SI.csv')]
rg_files.append(B.copy(DATA / 'Notebooks/USAXS.ipynb', 'analysis/autorg/USAXS.ipynb'))
last = max(m_['id'].rsplit('_', 1)[1] for m_ in usaxs)
aid = ID.analysis('AUTORG-Guinier', f'{last[:4]}-{last[4:6]}-{last[6:]}')
AN = B.write(f'analysis/{aid}.archive.yaml', {
    'm_def': core('PRGAnalysis'), 'name': 'Automated Guinier analysis (AUTORG) of the USAXS curves', 'lab_id': aid,
    'method': 'Guinier analysis', 'software': 'AUTORG (ATSAS)', 'code_reference': 'https://doi.org/10.5281/zenodo.6588769',
    'description': f'Radius of gyration from the desmeared curves after subtraction of a flat high-q background ({PAPER}, '
                   f'section 2.5). Results for {len(usaxs) - len(no_rg)} of {len(usaxs)} samples are written to the samples '
                   '(parameter "radius of gyration", source: derived); AUTORG gave no result for the others.',
    'inputs': [{'name': m['id'], 'reference': ref(m['path'])} for m in usaxs], 'result_files': rg_files,
    'issues': [issue('undocumented meaning', 'dsm_rg.csv column "Aggregated" (values -1 to 1) is not described in the dataset; '
                     'kept as a parameter on each sample ("legacy column of Aggregated").', 'parameters'),
               issue('missing information', f'No AUTORG result for {len(no_rg)} samples.', 'radius of gyration')]
    + ([issue('data quality', f'dsm_rg.csv has results for files not in USAXS_SI.csv: {", ".join(unmatched)}; not linked.',
              'result_files')] if unmatched else [])
    + [issue('missing information', 'Analysis date not recorded; the ID uses the last USAXS measurement date.', 'lab_id date')]})

# ---------------------------------------------------------------- campaign
sets = []
PURPOSE = {'uvvis': '<p>Peptide (0, 40, 89, 200 uM), HAuCl4 (40, 68, 117, 200 uM) and HEPES (0, 10, 100, 1000 uM): '
                    'a logarithmic 4 x 4 x 4 grid per peptide, with no-peptide and no-HEPES conditions.</p>',
           'usaxs': '<p>Peptide (40, 60, 89, 134, 200 uM) x HAuCl4 (40, 68, 117, 200 uM) x HEPES (0 or 1000 uM): '
                    '5 x 4 x 2 = 40 conditions per peptide, made separately for USAXS.</p>'}
for series, group, title in (('uvvis', uv_samples, 'UV-Vis series: 7 peptides x 64 conditions'),
                             ('usaxs', sas_samples, 'USAXS series: 6 peptides x 40 conditions')):
    set_id = ID.sample_set(f'{series}-series')
    sets.append(B.write(f'samplesets/{set_id}.archive.yaml', {
        'm_def': core('PRGSampleSet'), 'name': title, 'lab_id': set_id, 'purpose': PURPOSE[series],
        'entities': [{'reference': ref(s['path']), 'lab_id': s['id']} for s in group]}))

groups = []
uv_tasks, uv_outs = [], []
for (series, date, pep), r in runs.items():
    if series != 'uvvis':
        continue
    uv_tasks.append(task(r['path'], [link(stem(p), p) for p in r['ins']], [link(stem(p), p) for p in r['outs']]))
    for m in [m for m in reads if m['key'] == (date, pep)]:
        out = link(m['id'], m['path'])
        uv_tasks.append(task(m['path'], [link(s['id'], s['path']) for s in m['samples']], [out]))
        uv_outs.append(out)
groups.append(subworkflow('UV-Vis series', [link(stem(p), p) for p in CHEM.values()], uv_outs, uv_tasks))
sx_tasks, sx_outs = [], []
for (series, date, pep), r in runs.items():
    if series == 'usaxs':
        sx_tasks.append(task(r['path'], [link(stem(p), p) for p in r['ins']], [link(stem(p), p) for p in r['outs']]))
for m in usaxs:
    out = link(f'USAXS curve {m["sample"]["id"]}', ref(m['path'], 'data/results/0'))
    sx_tasks.append(task(m['path'], [link(m['sample']['id'], m['sample']['path'])], [out]))
    sx_outs.append(out)
sx_tasks.append(task(AN, sx_outs, [link(aid, AN)]))
groups.append(subworkflow('USAXS series', [link(stem(p), p) for p in CHEM.values()], [link(aid, AN)], sx_tasks))

CAMP_ID = ID.campaign('peptide-AuNP-synthesis-screen')
CAMP_NAME = 'Peptide-directed Au nanoparticles: 7 peptides on a 64-condition grid with UV-Vis and USAXS'
B.write(f'campaign/{CAMP_ID}.archive.yaml', {
    'm_def': core('PRGCampaign'), 'name': CAMP_NAME, 'lab_id': CAMP_ID, 'project': 'AUPEP', 'readme': B.readme,
    'goal': '<p>Compare how gold-binding peptides and their modifications (lipid tails, sequence order, amino-acid '
            'substitutions) change the nucleation and growth of Au nanoparticles reduced by HEPES, over a large grid '
            'of peptide, HAuCl4 and HEPES concentrations.</p>',
    'sample_sets': [ref(p) for p in sets],
    'publications': [{'DOI_number': '10.1039/d2dd00017b'}],
    'related_data': ['https://doi.org/10.5281/zenodo.6588769', 'https://doi.org/10.5281/zenodo.5899659'],
    'issues': [
        issue('missing information', 'Reaction volume per well and the stock used for each well not recorded.', 'samples'),
        issue('missing information', 'UV-Vis read times not recorded (24 h after synthesis, per the paper).', 'measurements/uvvis'),
        issue('conflict', 'MZ2R sequence differs between the paper (KMKRMRM) and the dataset README (KMKMRMR).',
              'inventory/substances'),
        issue('missing information', 'The USAXS series are separate syntheses from the UV-Vis series (different dates and '
              'sample IDs); AG3 was not measured by USAXS.', 'samples/usaxs'),
        issue('missing information', 'Not yet translated: UV-Vis kinetics, pyrene fluorescence (CMC), the MZ2 SAXS cylinder '
              'fit and electron microscopy (in the dataset; added later).', 'campaign'),
        issue('missing information', 'Lots of all chemicals not recorded.', 'inventory/substances'),
    ],
}, workflow=workflow(CAMP_NAME, [link(stem(p), p) for p in CHEM.values()], uv_outs + [link(aid, AN)], groups))

written, unchanged, removed = B.finish(OUTGOING)
print(f'{len(CHEM)} chemicals, {len(uv_samples)} UV-Vis + {len(sas_samples)} USAXS samples, {len(runs)} runs, '
      f'{len(reads)} plate reads, {len(usaxs)} USAXS curves, 1 analysis ({len(usaxs) - len(no_rg)} Rg values) -> {OUT}')
