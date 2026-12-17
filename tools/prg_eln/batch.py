"""Campaign workbook -> NOMAD upload folder (the no-code path for students).

The student keeps one workbook per campaign and adds rows after every batch (docs/SPREADSHEET.md).
`build()` checks the workbook, reports problems by sheet and row, and writes the whole upload
folder: substances, instruments, protocols, runs, samples (with IDs), measurements (with files,
NXcanSAS for scattering curves), a sample set and the campaign with its workflow graph. Because
the build is reproducible, only rows that are new or changed produce new files; those are also
copied to an "outgoing" folder, ready for `nomad_client.py add <upload_id> <outgoing>`.
"""

import datetime as _dt
import re
import shutil
from collections import OrderedDict
from pathlib import Path

import yaml

from . import workbook as wbk
from .builder import (CORE_SCHEMA, REPO, UploadBuilder, alias, component, issue, link, local_time, param, ref, step,
                      subworkflow, task, workflow)
from .vocabulary import check_parameter, parse_column, terms
from .ids import PROJECTS, Minter, check, instrument_id, protocol_id, substance_id, ymd
from .substances import subject_problem
from .nxcansas import read_columns, read_xsact, write_nxcansas, xsact_to_nxcansas
from .nxoptical import write_nxoptical
from .spectra import axis_range, read_biotek, read_plate_columns, spectra_figure, spectrum

SCATTERING = {'SAXS', 'USAXS', 'WAXS', 'SANS', 'USANS'}
SPECTROSCOPY = {'UV-Vis absorbance', 'plate-reader absorbance', 'photoluminescence', 'fluorescence'}
RADIATION = {'SAXS': 'Fixed Tube X-ray', 'USAXS': 'Fixed Tube X-ray', 'WAXS': 'Fixed Tube X-ray',
             'SANS': 'Pulsed Reactor Neutron Source', 'USANS': 'Pulsed Reactor Neutron Source'}
PLACEHOLDERS = {'n/a', 'na', 'none', '-', '--', 'nan', 'null', '?', 'tbd'}
AMOUNT = re.compile(r'^amount\s+(.+?)\s*\[(.+)\]\s*$', re.I)
ALIAS = re.compile(r'^alias\s+(.+)$', re.I)
SOURCES = {'planned': 'planned', 'dispensed': 'dispensed (robot log)', 'dispensed (robot log)': 'dispensed (robot log)',
           'robot': 'dispensed (robot log)', 'weighed': 'weighed', 'measured': 'measured volume',
           'measured volume': 'measured volume', 'derived': 'derived', 'translated': 'translated from existing records',
           'translated from existing records': 'translated from existing records'}


class WorkbookError(Exception):
    pass


def _core_enum(section, quantity):
    s = yaml.safe_load(open(CORE_SCHEMA))['definitions']['sections'][section]['quantities'][quantity]['type']
    return s['type_data']


def _design_columns(schema_path, section):
    """{column header: (quantity name, type)} from the project schema's `tabular` names."""
    q = yaml.safe_load(open(schema_path))['definitions']['sections'][section]['quantities']
    out = {}
    for name, d in q.items():
        col = (d.get('m_annotations', {}).get('tabular') or {}).get('name', name)
        out[col] = (name, str(d.get('type')))
    return out


def _sig2(x):
    return f'{x:.2g}'


def descriptor_from_template(template, values):
    """'{col}', '{col:pct}' (x100, 2 significant figures), '{col:sig}' (2 s.f.), '{col:g}' (shortest exact
    form, e.g. 0.125, 0.1, 0), '{col:int}'."""
    def sub(m):
        col, fmt = m.group(1), m.group(2)
        v = values.get(col, '')
        if v == '':
            raise KeyError(col)
        if fmt == 'pct':
            return _sig2(float(v) * 100)
        if fmt == 'sig':
            return _sig2(float(v))
        if fmt == 'g':
            return f'{float(v):g}'
        if fmt == 'int':
            return str(int(round(float(v))))
        return str(v)
    return re.sub(r'\{([^}:]+)(?::(\w+))?\}', sub, template)


def _amount(unit, value):
    """Spreadsheet amount -> PRGComponent fields (in schema units: uL, kg, mg/mL)."""
    u = unit.strip().lower().replace('µ', 'u')
    v = float(value)
    table = {'ul': ('volume', 1), 'ml': ('volume', 1e3), 'l': ('volume', 1e6),
             'mg': ('mass', 1e-6), 'g': ('mass', 1e-3), 'kg': ('mass', 1),
             'mg/ml': ('mass_concentration', 1), 'g/l': ('mass_concentration', 1),
             'fraction': ('mass_fraction', 1), 'mass fraction': ('mass_fraction', 1), 'wt%': ('mass_fraction', 0.01),
             'volume fraction': ('volume_fraction', 1), 'vol fraction': ('volume_fraction', 1),
             'vol%': ('volume_fraction', 0.01),
             'm': ('molar_concentration', 1), 'mol/l': ('molar_concentration', 1), 'mm': ('molar_concentration', 1e-3)}
    if u not in table:
        raise ValueError(f'unit [{unit}] not understood (use uL, mL, mg, g, mg/mL, M, mM, wt%, vol%, fraction, volume fraction)')
    field, f = table[u]
    return field, v * f


def _num(v):
    return float(v)


class _Build:
    def __init__(self, workbook, out, outgoing):
        self.wb_path = Path(workbook)
        self.data = wbk.read(self.wb_path)
        self.out, self.outgoing = out, outgoing
        self.errors, self.warnings = [], []
        self.base = self.wb_path if self.wb_path.is_dir() else self.wb_path.parent

    # -------------------------------------------------------------- messages
    def err(self, sheet, row, msg):
        self.errors.append(f'{sheet} row {row.get("_row", "?") if isinstance(row, dict) else row}: {msg}')

    def warn(self, sheet, row, msg):
        self.warnings.append(f'{sheet} row {row.get("_row", "?") if isinstance(row, dict) else row}: {msg}')

    def _structure(self, sheet, r, e):
        """Structure columns of a chemicals row: `pubchem_name` (PubChem fills the fields), `smiles`,
        `bigsmiles` (polymers), or a `sequence` with `sequence_type` (peptide, DNA, RNA: formula and structure
        computed). False on error."""
        from .chemistry import ACYL, FLAVOR, bigsmiles_fields, sequence_structure
        bigsmiles = self.text(sheet, r, 'bigsmiles')
        if bigsmiles:
            try:
                unit = bigsmiles_fields(bigsmiles)
            except ValueError as err:
                self.err(sheet, r, str(err))
                return False
            e['bigsmiles'] = bigsmiles
            if unit and not (r.get('pubchem_name') or self.text(sheet, r, 'smiles')):
                e['pure_substance'] = {'name': f'{r["substance"]} repeat unit', **unit}
                return True
        seq, kind, mods = (self.text(sheet, r, c) for c in ('sequence', 'sequence_type', 'sequence_modifications'))
        smiles = self.text(sheet, r, 'smiles')
        if seq:
            if kind not in ('peptide', 'peptoid', 'DNA', 'RNA', 'other'):
                self.err(sheet, r, 'sequence_type must be peptide, peptoid, DNA, RNA or other')
                return False
            e.update(sequence=seq, sequence_type=kind)
            if mods:
                e['sequence_modifications'] = mods
        if r.get('pubchem_name'):
            e['pure_substance'] = {'m_def': 'nomad.datamodel.metainfo.basesections.PubChemPureSubstanceSection',
                                   'name': r['pubchem_name']}
            if smiles:
                e['pure_substance']['smile'] = smiles
        elif smiles:
            from .chemistry import smiles_fields
            try:
                e['pure_substance'] = {'name': r['substance'], **smiles_fields(smiles)}
            except ValueError as err:
                self.err(sheet, r, str(err))
                return False
        elif seq and kind in FLAVOR:
            acyl = None
            if mods:
                m = re.fullmatch(r'N-terminal (\w+)', mods)
                if not (m and m.group(1) in ACYL and kind == 'peptide'):
                    e['issues'].append(issue('missing information', f'No structure computed: the modifications '
                                             f'"{mods}" are not ones the tools can add; give the SMILES.', 'pure_substance'))
                    return True
                acyl = m.group(1)
            try:
                e['pure_substance'] = {'name': r['substance'], **sequence_structure(seq, kind, acyl)}
            except ValueError as err:
                self.err(sheet, r, str(err))
                return False
            if not mods:
                e['issues'].append(issue('other', 'Inferred: modifications not recorded; formula and structure '
                                         'computed for free termini, no counter-ions.', 'pure_substance'))
        elif seq:
            e['issues'].append(issue('missing information', f'No structure: the tools cannot build a {kind} from its '
                                     'sequence; give the SMILES.', 'pure_substance'))
        return True

    def need(self, sheet, row, *cols):
        ok = True
        for c in cols:
            if not row.get(c):
                self.err(sheet, row, f'"{c}" is required')
                ok = False
        return ok

    def text(self, sheet, row, col):
        v = row.get(col, '')
        if v.lower() in PLACEHOLDERS:
            self.err(sheet, row, f'"{col}" is "{v}": leave the cell empty when a value is unknown or does not apply')
            return ''
        return v

    def file(self, sheet, row, rel):
        p = (self.files / rel).resolve()
        if not p.is_file():
            self.err(sheet, row, f'file not found: {rel} (looked in {self.files})')
            return None
        return p

    # ----------------------------------------------------------------- build
    def run(self):
        d = self.data
        camp = {r.get('field', ''): r.get('value', '') for r in d['campaign']}
        project = camp.get('project', '')
        if project not in PROJECTS:
            raise WorkbookError(f'campaign sheet: project "{project}" is not registered in schema/projects.yaml')
        cfg = PROJECTS[project]
        for f in ('campaign', 'title'):
            if not camp.get(f):
                self.err('campaign', {'_row': '-'}, f'field "{f}" is required')
        self.files = self.base / (camp.get('files_folder') or 'files')
        readme = self.base / (camp.get('readme') or 'README.md')
        if not readme.is_file():
            self.warn('campaign', {'_row': '-'}, f'no project README at {readme.name}; write one from docs/templates/PROJECT_README.md')
            readme = None
        # Projects with a project schema (older uploads) write design columns as its fields; all others are on the
        # shared schema upload (rule G10) and write parameter columns (header = parameter name [unit]).
        schema = REPO / cfg['schema'] if cfg.get('schema') else None
        section = cfg.get('sample_section') if schema else None
        design = _design_columns(schema, section) if section else {}
        try:
            self.B = B = UploadBuilder(self.out, project_schema=schema, readme=readme, schema_upload=schema is None,
                                       versions=self.base / 'versions.yaml',
                                       generated_by='tools/prg_batch.py from the campaign workbook')
        except ValueError as e:   # versions.yaml missing or older than the core: prg_batch build --changes
            raise WorkbookError(f'versions.yaml: {e}') from e
        ID = Minter(project)
        actions = set(_core_enum('PRGProcessStep', 'action'))
        kinds = set(_core_enum('PRGSample', 'kind'))
        modes = set(_core_enum('PRGSynthesisRun', 'mode'))
        techniques = set(_core_enum('PRGMeasurement', 'technique'))
        aliases_ok = set(_core_enum('PRGAlias', 'scheme'))
        core = B.core

        # ---------------------------------------------------------- chemicals
        chem = {}
        for r in d['chemicals']:
            if not self.need('chemicals', r, 'key'):
                continue
            if r.get('id'):
                sid = r['id']
                try:
                    check('substance', sid)
                except ValueError as e:
                    self.err('chemicals', r, str(e))
                    continue
            else:
                if not self.need('chemicals', r, 'substance', 'supplier'):
                    continue
                sid = substance_id(r['substance'], r['supplier'], r.get('product') or None, r.get('lot') or None)
                if subject_problem(r['substance']):
                    self.warn('chemicals', r, subject_problem(r['substance']))
            e = {'m_def': core('PRGSubstance'), 'name': sid, 'lab_id': sid,
                 'source_type': r.get('source_type') or 'purchased'}
            for col, key in (('supplier', 'supplier'), ('product', 'catalog_number'), ('lot', 'lot_number'),
                             ('grade', 'grade'), ('received_by', 'received_by'), ('storage', 'storage_location'),
                             ('notes', 'description')):
                v = self.text('chemicals', r, col)
                if v:
                    e[key] = v
            if r.get('date_received'):
                day = ymd(r['date_received'])
                e['date_received'] = f'{day[:4]}-{day[4:6]}-{day[6:]}'
            if r.get('density_g_per_mL'):
                e['density'] = _num(r['density_g_per_mL'])
            e['issues'] = [issue('other', r['issue'])] if r.get('issue') else []
            if not self._structure('chemicals', r, e):
                continue
            if not e['issues']:
                del e['issues']
            if r['key'] in chem:
                self.err('chemicals', r, f'key "{r["key"]}" is used twice')
            chem[r['key']] = B.write(f'inventory/substances/{sid}.archive.yaml', e)

        # --------------------------------------------------------- instruments
        inst, inst_tz, inst_name = {}, {}, {}
        for r in d['instruments']:
            if not self.need('instruments', r, 'key', 'name'):
                continue
            iid = instrument_id(r.get('id_descriptor') or r['name'])
            e = {'m_def': core('PRGInstrument'), 'name': r['name'], 'lab_id': iid}
            for col in ('manufacturer', 'model', 'facility', 'documentation'):
                if r.get(col):
                    e[col] = r[col]
            if r.get('time_zone'):
                e['time_zone'] = r['time_zone']
            if r.get('robot', '').lower() in ('yes', 'y', 'true', '1'):
                e['acts_as_agent'] = True
            if r.get('notes'):
                e['description'] = r['notes']
            inst[r['key']] = B.write(f'inventory/instruments/{iid}.archive.yaml', e)
            inst_tz[r['key']] = r.get('time_zone') or 'UTC'
            inst_name[r['key']] = r['name']

        # ----------------------------------------------------------- protocols
        steps_of = OrderedDict()
        for r in d['steps']:
            if not self.need('steps', r, 'protocol', 'step', 'action'):
                continue
            if r['action'] not in actions:
                self.err('steps', r, f'action "{r["action"]}" is not one of: {", ".join(sorted(actions))}')
                continue
            steps_of.setdefault(r['protocol'], []).append(step(
                r['step'], r['action'],
                duration_s=_num(r['duration_min']) * 60 if r.get('duration_min') else None,
                temperature_c=_num(r['temperature_C']) if r.get('temperature_C') else None,
                comment=r.get('comment') or None, tool=r.get('tool') or None))
        prot = {}
        for r in d['protocols']:
            if not self.need('protocols', r, 'key', 'name', 'descriptor', 'version'):
                continue
            pid = protocol_id(r['descriptor'], r['version'])
            e = {'m_def': core('PRGProtocol'), 'name': r['name'], 'lab_id': pid, 'version': r['version'],
                 'step_templates': steps_of.get(r['key'], [])}
            for col, key in (('description', 'description'), ('reference', 'literature_reference'),
                             ('code_reference', 'code_reference')):
                if r.get(col):
                    e[key] = r[col]
            prot[r['key']] = (B.write(f'protocols/{pid}.archive.yaml', e), steps_of.get(r['key'], []))
        for k in steps_of:
            if k not in prot:
                self.err('steps', {'_row': '-'}, f'protocol "{k}" has steps but is not in the protocols sheet')

        # ---------------------------------------------------------------- runs
        runs = OrderedDict()
        for r in d['runs']:
            if not self.need('runs', r, 'key', 'descriptor', 'date'):
                continue
            try:
                date = ymd(r['date'])
                _dt.date(int(date[:4]), int(date[4:6]), int(date[6:]))
            except ValueError:
                self.err('runs', r, f'date "{r["date"]}" is not a date (use YYYY-MM-DD)')
                continue
            if r.get('mode') and r['mode'] not in modes:
                self.err('runs', r, f'mode "{r["mode"]}" is not one of: {", ".join(sorted(modes))}')
            if r.get('protocol') and r['protocol'] not in prot:
                self.err('runs', r, f'protocol "{r["protocol"]}" is not in the protocols sheet')
            for k in _split(r.get('instruments')):
                if k not in inst:
                    self.err('runs', r, f'instrument "{k}" is not in the instruments sheet')
            for k in _split(r.get('materials')):
                if k not in chem:
                    self.err('runs', r, f'material "{k}" is not a chemical key (materials lists chemicals the run uses '
                                        'that are not ingredients of its samples, e.g. solvents)')
            runs[r['key']] = dict(row=r, date=date, samples=[], id=ID.run(r['descriptor'], date))

        # ------------------------------------------------------------- samples
        samples = OrderedDict()
        for r in d['samples']:
            if not self.need('samples', r, 'run'):
                continue
            if r['run'] not in runs:
                self.err('samples', r, f'run "{r["run"]}" is not in the runs sheet')
                continue
            values, extra_cols, params, total_volume = {}, [], [], None
            for col, v in r.items():
                if col.startswith('_') or col in wbk.COLUMNS['samples'] or col in wbk.SAMPLE_TAIL:
                    continue
                if AMOUNT.match(col) or ALIAS.match(col):
                    continue
                if col == 'total_volume_mL':
                    if v:
                        try:
                            total_volume = float(v)
                        except ValueError:
                            self.err('samples', r, f'"{col}" must be a number, not "{v}"')
                    continue
                pc = None if col in design else parse_column(col)
                if pc:
                    name, fields, unit = pc
                    if v.lower() in PLACEHOLDERS and v.lower() != 'none':
                        self.err('samples', r, f'"{col}" is "{v}": leave it empty when unknown or not applicable')
                    elif v != '':
                        values[name] = (None, v)                     # for the name template
                        text = terms()[fields['quantity']]['unit'] == 'text'
                        try:
                            num = None if text else float(v)
                        except ValueError:
                            num = None
                            if terms()[fields['quantity']]['unit'] != 'any':
                                self.err('samples', r, f'"{col}" must be a number, not "{v}"')
                                continue
                        p = param(**{k: x for k, x in fields.items() if x}, value=num, unit=unit or None,
                                  text=None if num is not None else v, role='design', source='entered')
                        for problem in check_parameter(p):
                            self.err('samples', r, f'"{col}": {problem}')
                        params.append(p)
                    continue
                if col in design:
                    numeric = 'float' in design[col][1] or 'int' in design[col][1]
                    if v.lower() in PLACEHOLDERS and (numeric or v.lower() != 'none'):   # 'none' can be a real text value
                        self.err('samples', r, f'"{col}" is "{v}": leave it empty when unknown or not applicable')
                    elif v != '':
                        qname, qtype = design[col]
                        if qtype == 'bool':
                            b = {'true': True, 'yes': True, 'y': True, '1': True, '1.0': True,
                                 'false': False, 'no': False, 'n': False, '0': False, '0.0': False}.get(v.lower())
                            if b is None:
                                self.err('samples', r, f'"{col}" must be yes or no (true/false), not "{v}"')
                            else:
                                values[col] = (qname, b)
                            continue
                        try:
                            values[col] = (qname, float(v) if 'float' in qtype else int(float(v)) if 'int' in qtype else v)
                        except ValueError:
                            self.err('samples', r, f'"{col}" must be a number, not "{v}"')
                elif v:
                    extra_cols.append(col)
            for col in extra_cols:
                self.warn('samples', r, f'column "{col}" is not a parameter name from schema/parameters.yaml'
                          + (' or a field of the project schema' if design else '') + '; ignored (rename it or remove it)')
            label = r.get('sample_label', '')
            if not label:
                if not cfg.get('descriptor'):
                    self.err('samples', r, '"sample_label" is required for this project (no descriptor template)')
                    continue
                try:
                    label = descriptor_from_template(cfg['descriptor'], {c: v for c, (q, v) in values.items()})
                except KeyError as e:
                    self.err('samples', r, f'"sample_label" is empty and the name template needs column {e}')
                    continue
            kind = r.get('kind') or 'final'
            if kind not in kinds:
                self.err('samples', r, f'kind "{kind}" is not one of: {", ".join(sorted(kinds))}')
            if label in samples:
                self.err('samples', r, f'sample "{label}" appears twice; labels must be unique in the workbook')
                continue
            run = runs[r['run']]
            sid = ID.sample(label, run['date'])
            samples[label] = dict(row=r, label=label, kind=kind, run=r['run'], values=values, params=params,
                                  total_volume=total_volume, id=sid,
                                  path=f'samples/{"stocks/" if kind == "stock" else ""}{sid}.archive.yaml')
            run['samples'].append(label)

        for label, s in samples.items():
            r = s['row']
            comps, used = [], []
            src = SOURCES.get((r.get('amount_source') or '').lower())
            if r.get('amount_source') and not src:
                self.err('samples', r, f'amount_source "{r["amount_source"]}" is not one of: planned, dispensed, weighed, measured, derived, translated')
            for col, v in r.items():
                m = AMOUNT.match(col)
                if not m or v == '':
                    continue
                key, unit = m.group(1), m.group(2)
                target = chem.get(key) or (samples[key]['path'] if key in samples else None)
                if not target:
                    self.err('samples', r, f'"{col}": "{key}" is neither a chemical key nor a sample label')
                    continue
                used.append(target)
                if v.lower() in ('balance', 'present', 'yes', 'x'):
                    comps.append(component(target, src or 'planned'))
                    continue
                try:
                    field, amount = _amount(unit, v)
                except ValueError as e:
                    self.err('samples', r, f'"{col}": {e}' if 'unit' in str(e) else f'"{col}" must be a number, not "{v}"')
                    continue
                default = {'mass': 'weighed', 'volume': 'measured volume'}.get(field, 'planned')
                comps.append(component(target, src or default, **{field: round(amount, 12)}))
            parents = []
            for p in _split(r.get('derived_from')):
                if p not in samples:
                    self.err('samples', r, f'derived_from "{p}" is not a sample label in this workbook')
                else:
                    parents.append(samples[p]['path'])
            al = []
            for col, v in r.items():
                m = ALIAS.match(col)
                if m and v:
                    scheme = m.group(1).strip()
                    if scheme not in aliases_ok:
                        self.err('samples', r, f'"{col}": alias type must be one of: {", ".join(sorted(aliases_ok))}')
                    else:
                        al.append(alias(scheme, v))
            sec = cfg.get('sample_section')
            e = {'m_def': B.proj(sec) if sec and s['values'] else core('PRGSample'),
                 'name': s['id'], 'lab_id': s['id'], 'sample_label': label, 'kind': s['kind'], 'status': 'complete'}
            e.update({q: v for q, v in s['values'].values() if q is not None})
            if s['total_volume'] is not None:
                e['total_volume'] = s['total_volume']
            if s['params']:
                e['parameters'] = s['params']
            if r.get('holder') or r.get('position'):
                e['location'] = {k: r[c] for k, c in (('container', 'holder'), ('position', 'position')) if r.get(c)}
            if comps:
                e['components'] = comps
            if parents:
                e['derived_from'] = [ref(p) for p in parents]
            if al:
                e['aliases'] = al
            if r.get('notes'):
                e['description'] = r['notes']
            if r.get('issue'):
                e['issues'] = [issue('other', r['issue'])]
            s['inputs'] = used + parents
            B.write(s['path'], e)

        # ---------------------------------------------------------- run entries
        run_paths = {}
        for key, run in runs.items():
            r = run['row']
            produced = {samples[l]['path'] for l in run['samples']}
            inputs = [chem[k] for k in _split(r.get('materials')) if k in chem]
            for l in run['samples']:
                for p in samples[l]['inputs']:
                    if p not in produced and p not in inputs:
                        inputs.append(p)
            steps = list(prot[r['protocol']][1]) if r.get('protocol') in prot else []
            e = {'m_def': core('PRGSynthesisRun'), 'name': r.get('notes') or r['descriptor'], 'lab_id': run['id'],
                 'samples': [{'reference': ref(samples[l]['path']), 'lab_id': samples[l]['id']} for l in run['samples']],
                 'input_materials': [ref(p) for p in inputs]}
            if r.get('mode'):
                e['mode'] = r['mode']
            if r.get('operator'):
                e['operator'] = r['operator']
            if r.get('protocol') in prot:
                e['protocol'] = ref(prot[r['protocol']][0])
            if _split(r.get('instruments')):
                e['instruments'] = [{'reference': ref(inst[k])} for k in _split(r['instruments']) if k in inst]
            if r.get('code_version'):
                e['code_version'] = r['code_version']
            files = []
            for rel in _split(r.get('files')):
                f = self.file('runs', r, rel)
                if f:
                    files.append(B.copy(f, f'run_files/{run["id"]}/{f.name}'))
            if files:
                e['run_files'] = files
            if steps:
                e['steps'] = steps
            if r.get('deviation'):
                e['description'] = f'Deviation from protocol: {r["deviation"]}'
            issues = []
            if r.get('issue'):
                issues.append(issue('other', r['issue']))
            if r.get('deviation'):
                issues.append(issue('deviation', r['deviation']))
            if issues:
                e['issues'] = issues
            if not run['samples']:
                self.warn('runs', r, 'no samples in the samples sheet belong to this run')
            run_paths[key] = B.write(f'runs/{run["id"]}.archive.yaml', e,
                                     workflow={'inputs': [link(_stem(p), p) for p in inputs]})
            run['inputs'], run['outputs'] = inputs, sorted(produced)

        # -------------------------------------------------------- measurements
        meas = []
        for r in d['measurements']:
            if not self.need('measurements', r, 'technique', 'instrument', 'file'):
                continue
            if r['technique'] in SPECTROSCOPY:
                m = self._spectroscopy(r, samples, inst, inst_tz, inst_name, ID)
                if m:
                    meas.append(m)
                continue
            if not self.need('measurements', r, 'sample'):
                continue
            s = samples.get(r['sample'])
            if not s:
                self.err('measurements', r, f'sample "{r["sample"]}" is not a sample label in the samples sheet')
                continue
            if r['instrument'] not in inst:
                self.err('measurements', r, f'instrument "{r["instrument"]}" is not in the instruments sheet')
                continue
            tech = r['technique']
            if tech not in techniques:
                self.err('measurements', r, f'technique "{tech}" is not one of: {", ".join(sorted(techniques))}')
                continue
            f = self.file('measurements', r, r['file'])
            if not f:
                continue
            fmt = (r.get('format') or _guess_format(f)).lower()
            tz = inst_tz[r['instrument']]
            header = read_xsact(f)[0] if fmt == 'xsact' else {}
            stamp = header.get('Date') or r.get('date')
            if not stamp:
                self.err('measurements', r, '"date" is required (the file has no date)')
                continue
            try:
                when = local_time(stamp, tz)
            except ValueError:
                self.err('measurements', r, f'date "{stamp}" is not a date or date-time (use YYYY-MM-DD or YYYY-MM-DD HH:MM)')
                continue
            mid = ID.measurement(tech, s['label'], when[:10])
            folder = f'instrument_data/{tech.lower()}/{mid}'
            dat = B.copy(f, f'{folder}/{f.name}')
            extra = []
            for rel in _split(r.get('extra_files')):
                x = self.file('measurements', r, rel)
                if x:
                    extra.append(B.copy(x, f'{folder}/{x.name}'))
            e = {'m_def': core('ScatteringCurveMeasurement' if tech in SCATTERING else 'PRGMeasurement'),
                 'name': mid, 'lab_id': mid, 'technique': tech, 'method': tech, 'measurement_mode': 'ex situ',
                 'datetime': when, 'samples': [{'reference': ref(s['path']), 'lab_id': s['id']}],
                 'instruments': [{'reference': ref(inst[r['instrument']])}]}
            for col, key in (('holder_position', 'holder_position'), ('background', 'background'),
                             ('notes', 'description')):
                if r.get(col):
                    e[key] = r[col]
            if r.get('issue'):
                e['issues'] = [issue('other', r['issue'])]
            mpath = f'measurements/{tech.lower()}/{mid}.archive.yaml'
            output = link(mid, ref(mpath))
            if tech in SCATTERING and fmt in ('xsact', 'columns', 'nxcansas'):
                e['data_file'] = dat
                if r.get('data_reduction'):
                    e['data_reduction'] = r['data_reduction']
                nxs = dat if fmt == 'nxcansas' else dat.rsplit('.', 1)[0] + '.nxs'
                if fmt == 'xsact':
                    _h, _c, _q, _i, _e = read_xsact(B.out / dat)
                    B.add_sample_scattering(s['path'], tech, f'{mid} ({r.get("sample_preparation") or inst_name[r["instrument"]]})', _q, _i)
                    _, q = xsact_to_nxcansas(B.out / dat, B.out / nxs, s['id'], f'{tech} {s["label"]}', tech,
                                             instrument=inst_name[r['instrument']],
                                             include_sdd='Data 1' not in header)
                    if header.get('Wavelength'):
                        e['wavelength'] = float(header['Wavelength'])
                    if header.get('ExposureTime'):
                        e['exposure_time'] = float(header['ExposureTime'])
                    if header.get('Comment'):
                        e['header_sample_name'] = header['Comment']
                elif fmt == 'columns':
                    cols, q, i, di = read_columns(B.out / dat)
                    B.add_sample_scattering(s['path'], tech, f'{mid} ({r.get("sample_preparation") or inst_name[r["instrument"]]})', q, i)
                    write_nxcansas(B.out / nxs, q, i, di, sample_name=s['id'], title=f'{tech} {s["label"]}',
                                   run=f.name, instrument=inst_name[r['instrument']],
                                   radiation=RADIATION.get(tech, 'Fixed Tube X-ray'),
                                   process_name=r.get('data_reduction') or None,
                                   process_description=f'{tech} 1D curve converted from {f.name}; columns {" ".join(cols)}')
                else:
                    q = None
                e['nexus_file'] = nxs
                if extra:
                    e['raw_files'] = extra
                res = {'name': f'{tech} curve {s["id"]}', 'nexus_entry': ref(nxs)}
                if q is not None:
                    res.update(q_min=float(q.min()), q_max=float(q.max()), n_points=int(len(q)))
                e['results'] = [res]
                output = link(f'{tech} curve {s["id"]}', ref(mpath, 'data/results/0'))
            else:
                e['raw_files'] = [dat] + extra
                for img in [dat] + extra:   # images (micrographs, AFM maps, photos): thumbnail on the sample's entry
                    if Path(img).suffix.lower() in ('.tif', '.tiff', '.png', '.jpg', '.jpeg', '.bmp'):
                        B.add_sample_image(s['path'], tech, f'{mid}: {Path(img).name}', B.out / img)
            path = B.write(mpath, e)
            meas.append(dict(path=path, samples=[s], output=output, row=r,
                             group=r.get('group') or f'{tech} on {inst_name[r["instrument"]]}'))

        if self.errors:
            shutil.rmtree(B.out, ignore_errors=True)
            raise WorkbookError('\n'.join(self.errors))

        # ------------------------------------------------- sample set, campaign
        set_id = ID.sample_set(camp['campaign'])
        set_path = B.write(f'samplesets/{set_id}.archive.yaml', {
            'm_def': core('PRGSampleSet'), 'name': f'{camp["title"]}: samples', 'lab_id': set_id,
            'entities': [{'reference': ref(s['path']), 'lab_id': s['id']} for s in samples.values()],
            'design_files': [B.copy(self.wb_path, f'samplesets/{self.wb_path.name}')] if self.wb_path.is_file() else []})

        def sample_link(path):
            return link(_stem(path), path)

        groups, top = OrderedDict(), []
        for key, run in runs.items():
            t = task(run_paths[key], [sample_link(p) for p in run['inputs']], [sample_link(p) for p in run['outputs']])
            g = run['row'].get('group')
            (groups.setdefault(g, {'tasks': [], 'runs': []})['tasks'] if g else top).append(t)
            if g:
                groups[g]['runs'].append(run)
        for m in meas:
            groups.setdefault(m['group'], {'tasks': [], 'runs': []})['tasks'].append(
                task(m['path'], [sample_link(x['path']) for x in m['samples']], [m['output']]))
            groups[m['group']].setdefault('meas', []).append(m)
        for name, g in groups.items():
            made = {p for run in g['runs'] for p in run['outputs']}
            ins = []
            for run in g['runs']:
                ins += [sample_link(p) for p in run['inputs']]
            for m in g.get('meas', []):
                ins += [sample_link(x['path']) for x in m['samples'] if x['path'] not in made]
            outs = [m['output'] for m in g.get('meas', [])] or [sample_link(p) for run in g['runs'] for p in run['outputs']]
            top.append(subworkflow(name, _unique(ins), outs, g['tasks']))
        chem_used = [p for p in chem.values() if any(p in s['inputs'] for s in samples.values())
                     or any(p in run['inputs'] for run in runs.values())]
        camp_id = ID.campaign(camp['campaign'])
        e = {'m_def': core('PRGCampaign'), 'name': camp['title'], 'lab_id': camp_id, 'project': project,
             'sample_sets': [ref(set_path)]}
        if camp.get('goal'):
            e['goal'] = f'<p>{camp["goal"]}</p>'
        if B.readme:
            e['readme'] = B.readme
        if camp.get('publication_doi'):
            e['publications'] = [{'DOI_number': camp['publication_doi']}]
        if camp.get('related_data'):
            e['related_data'] = _split(camp['related_data'])
        B.write(f'campaign/{camp_id}.archive.yaml', e, workflow=workflow(
            camp['title'], [sample_link(p) for p in chem_used], [m['output'] for m in meas], top))

        written, unchanged, removed = B.finish(outgoing=self.outgoing)
        return dict(project=project, chemicals=len(chem), instruments=len(inst), protocols=len(prot),
                    runs=len(runs), samples=len(samples), measurements=len(meas), written=written,
                    unchanged=unchanged, removed=removed, warnings=self.warnings)


    # ----------------------------------------------- spectroscopy (one sample or a plate read)
    def _spectroscopy(self, r, samples, inst, inst_tz, inst_name, ID):
        """A spectroscopy row: one sample (file: wavelength + one signal column) or a whole read
        (`container` = plate; file columns named by well position or sample label). Writes a
        SpectroscopyMeasurement with one SpectrumResult per sample, a NeXus NXoptical_spectroscopy
        file and an overview figure, so the spectra are visible in NOMAD."""
        B, core = self.B, self.B.core
        if r['instrument'] not in inst:
            self.err('measurements', r, f'instrument "{r["instrument"]}" is not in the instruments sheet')
            return None
        f = self.file('measurements', r, r['file'])
        if not f:
            return None
        fmt = (r.get('format') or ('biotek' if f.suffix.lower() in ('.xlsx', '.xlsm') else 'columns')).lower()
        try:
            plate = read_biotek(f) if fmt == 'biotek' else read_plate_columns(f)
        except Exception as e:  # noqa: BLE001
            self.err('measurements', r, f'cannot read {f.name} as a spectrum table ({e})')
            return None
        container = r.get('container', '')
        by_pos = {s['row'].get('position'): s for s in samples.values()
                  if container and s['row'].get('holder') == container}
        matched, unknown = [], []
        for col, pts in plate.columns.items():
            if not pts:
                continue
            s = samples.get(col) or by_pos.get(col)
            if not s and r.get('sample') and len([c for c in plate.columns.values() if c]) == 1:
                s = samples.get(r['sample'])
            (matched.append((col, s, pts)) if s else unknown.append(col))
        if r.get('sample') and r['sample'] not in samples:
            self.err('measurements', r, f'sample "{r["sample"]}" is not a sample label in the samples sheet')
            return None
        if not matched:
            self.err('measurements', r, 'no spectrum column matches a sample: name the columns by sample label, or by '
                                        'well position and give the plate in "container" (samples need holder + position)')
            return None
        if unknown:
            self.warn('measurements', r, f'{len(unknown)} columns match no sample and are kept only in the file: {", ".join(unknown[:5])}')
        stamp = plate.meta.get('datetime') or r.get('date')
        if not stamp:
            self.err('measurements', r, '"date" is required (the file has no date)')
            return None
        try:
            when = local_time(stamp, inst_tz[r['instrument']])
        except ValueError:
            self.err('measurements', r, f'date "{stamp}" is not a date or date-time')
            return None
        tech = r['technique']
        code = {'UV-Vis absorbance': 'UVVIS', 'plate-reader absorbance': 'UVVIS', 'photoluminescence': 'PL',
                'fluorescence': 'FL'}[tech]
        emission = tech in ('photoluminescence', 'fluorescence')
        desc = container or matched[0][1]['label']
        mid = ID.measurement(code, desc, when[:10])
        folder = f'instrument_data/{code.lower()}/{mid}'
        dat = B.copy(f, f'{folder}/{f.name}')
        results, rows, names, pending = [], [], [], []
        for col, s, pts in matched:
            x, y = spectrum(pts)
            results.append({'name': col, 'sample': ref(s['path']), 'sample_lab_id': s['id'],
                            'position': s['row'].get('position') or col, 'wavelength': x, 'signal': y,
                            'signal_label': 'PL intensity' if emission else 'absorbance',
                            'signal_unit': 'a.u.' if emission else 'dimensionless'})
            rows.append((x, y))
            names.append(f'{col} {s["id"]}' if col != s['label'] else s['id'])
            pending.append((s, x, y))
        prep = ', '.join(x for x in (r.get('sample_preparation'), f"dilution {r['dilution_factor']}" if r.get('dilution_factor') else '',
                                     inst_name[r['instrument']]) if x)
        for s, x, y in pending:   # each sample's own page shows its spectra, labelled by read and preparation
            B.add_sample_spectrum(s['path'], tech, f'{mid} ({prep})', x, y, 'PL intensity (a.u.)' if emission else 'Absorbance')
        nxs = f'{folder}/{mid}.nxs'
        exc = r.get('excitation_wavelength_nm')
        write_nxoptical(B.out / nxs, plate.axis, rows,
                        experiment_type='photoluminescence' if emission else 'transmission spectroscopy',
                        signal_name='intensity' if emission else 'absorbance', signal_units='a.u.' if emission else '',
                        title=f'{tech} {desc}', instrument=inst_name[r['instrument']],
                        sample_name=f'{desc} ({len(results)} samples)' if len(results) > 1 else results[0]['sample_lab_id'],
                        sample_ids=[x['sample_lab_id'] for x in results], positions=[x['position'] for x in results],
                        start_time=when, excitation_wavelength=float(exc) if exc else None,
                        description=r.get('sample_preparation') or None)
        start, stop, step_ = axis_range(plate.axis)
        e = {'m_def': core('SpectroscopyMeasurement'), 'name': mid, 'lab_id': mid, 'technique': tech, 'method': tech,
             'measurement_mode': 'ex situ', 'datetime': when,
             'samples': [{'reference': ref(s['path']), 'lab_id': s['id']} for _, s, _ in matched],
             'instruments': [{'reference': ref(inst[r['instrument']])}],
             'data_file': dat, 'nexus_file': nxs, 'nexus_entry': ref(nxs),
             'figures': spectra_figure(rows, names, f'{tech}: {desc}',
                                       ylabel='PL intensity (a.u.)' if emission else 'Absorbance'),
             'wavelength_start': start, 'wavelength_stop': stop, 'results': results}
        if step_:
            e['wavelength_step'] = step_
        for col, key, conv in (('container', 'container', str), ('sample_preparation', 'sample_preparation', str),
                               ('dilution_factor', 'dilution_factor', float), ('excitation_wavelength_nm', 'excitation_wavelength', float),
                               ('holder_position', 'holder_position', str), ('notes', 'description', str)):
            if r.get(col):
                e[key] = conv(r[col])
        if plate.meta.get('Plate Type'):
            e['plate_type'] = plate.meta['Plate Type']
        if r.get('issue'):
            e['issues'] = [issue('other', r['issue'])]
        mpath = f'measurements/{code.lower()}/{mid}.archive.yaml'
        B.write(mpath, e)
        return dict(path=mpath, samples=[s for _, s, _ in matched], output=link(mid, ref(mpath)), row=r,
                    group=r.get('group') or f'{tech} on {inst_name[r["instrument"]]}')


def _split(v):
    return [x.strip() for x in (v or '').split(',') if x.strip()]


def _unique(links):
    seen, out = set(), []
    for x in links:
        if x['section'] not in seen:
            seen.add(x['section'])
            out.append(x)
    return out


def _stem(path):
    return Path(path).name.replace('.archive.yaml', '')


def _guess_format(f):
    if f.suffix.lower() == '.nxs':
        return 'nxcansas'
    if f.suffix.lower() in ('.dat', '.txt', '.csv'):
        with open(f, encoding='utf-8', errors='replace') as fh:
            first = fh.readline()
        return 'xsact' if first.startswith('#') else 'columns'
    return 'other'


def build(workbook, out, outgoing=None):
    """Check the workbook and write the upload folder. Raises WorkbookError listing every problem."""
    return _Build(workbook, out, outgoing).run()
