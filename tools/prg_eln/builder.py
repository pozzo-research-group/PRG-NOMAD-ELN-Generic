"""Write a NOMAD upload folder of PRG ELN entries (.archive.yaml) for any project.

The NOMAD patterns that every project needs, learned on central NOMAD 2.0.1 (docs/dev/ONTOLOGY.md, "NOMAD 2.0.1 implementation notes"):

- the shared core schema and the project schema are copied into <upload>/schema/;
- `m_def` uses the raw form ../upload/raw/schema/<file>#<Section>;
- or, with `schema_upload` (projects on the shared PRG schema upload, schema/shared_upload.yaml), `m_def`
  points into that upload: ../uploads/<id>/raw/schema/<file>#<Section>; schema/ then holds only a record (a copy
  of the core under a name NOMAD does not process, and the registries).
  Then every upload uses the same schema definitions, so NOMAD's search keys agree across projects;
- every reference uses the processed-archive form ../upload/archive/mainfile/<path>#data
  (the raw form is not resolvable in the GUI and leaves workflow links empty);
- no folder may be called raw/ (the GUI strips a leading raw/ from paths);
- workflow2 tasks carry explicit inputs and outputs; sub-workflows nest;
- every substance with a structure (PubChem name, SMILES, BigSMILES or sequence) gets a drawing in its `figures`,
  and a PubChem name is pinned to its compound ID (chemistry.py).
"""

import datetime as _dt
import filecmp
import hashlib
import re
import shutil
import tempfile
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

REPO = Path(__file__).resolve().parents[2]
CORE_SCHEMA = REPO / 'schema/prg_eln.archive.yaml'
SHARED = REPO / 'schema/shared_upload.yaml'


def shared_schema_upload():
    """The shared PRG schema upload: {'upload_id': ..., 'projects': [...]} from schema/shared_upload.yaml."""
    d = yaml.safe_load(SHARED.read_text()) or {}
    if not d.get('upload_id'):
        raise ValueError(f'{SHARED}: no upload_id (create the schema upload first: tools/schema_upload.py)')
    return d


def core_version():
    """(version, sha256) of the core schema. Fails when the core file changed but its version in
    schema/shared_upload.yaml did not: a released version names exactly one file."""
    d = yaml.safe_load(SHARED.read_text()) or {}
    v = str(d.get('version') or '')
    if not re.fullmatch(r'\d+\.\d+\.\d+', v):
        raise ValueError(f'{SHARED}: version {v!r} is not MAJOR.MINOR.PATCH')
    sha = hashlib.sha256(CORE_SCHEMA.read_bytes()).hexdigest()
    released = (d.get('released') or {}).get(v)
    if released and released != sha:
        raise ValueError(f'{CORE_SCHEMA.name} changed after version {v} was released: raise `version` in {SHARED.name} '
                         '(MINOR for additions, PATCH for descriptions only)')
    return v, sha


def read_versions(path):
    """The versions of a project's upload (versions.yaml next to its README), oldest first, checked."""
    vs = yaml.safe_load(Path(path).read_text()) or []
    if not isinstance(vs, list) or not vs:
        raise ValueError(f'{path}: expected a list of versions (python tools/new_version.py {path} "<changes>")')
    for i, v in enumerate(vs, 1):
        missing = [k for k in ('version', 'date', 'schema', 'changes') if not v.get(k)]
        if missing:
            raise ValueError(f'{path}: version {i} lacks {", ".join(missing)}')
        if v['version'] != i:
            raise ValueError(f'{path}: versions must count 1, 2, 3 ...; entry {i} says {v["version"]}')
    return vs
WORKFLOW = 'nomad.datamodel.metainfo.workflow.Workflow'


class UploadBuilder:
    """Writes an upload folder. The build happens in a private staging folder (`self.out`);
    `finish()` then syncs it into the target folder: changed files are overwritten in place,
    stale files removed. Deleting and recreating a whole folder inside a synced location
    (iCloud Drive, Dropbox, OneDrive) makes the sync service add 'name 2.ext' copies, which
    would then be uploaded as extra entries."""

    def __init__(self, out, project_schema=None, generated_by='', readme=None, schema_upload=False, versions=None,
                 translator=None):
        self.target = Path(out)
        o = self.target.resolve()
        if o == REPO or o in REPO.parents or o == Path.home() or (o / '.git').exists():
            raise ValueError(f'refusing to use {out} as upload folder (it is replaced on every build)')
        self.out = Path(tempfile.mkdtemp(prefix='prg_upload_'))
        (self.out / 'schema').mkdir(parents=True)
        shutil.copy(CORE_SCHEMA, self.out / 'schema' / CORE_SCHEMA.name)
        self.project_schema = Path(project_schema).name if project_schema else None
        if project_schema:
            shutil.copy(project_schema, self.out / 'schema' / self.project_schema)
        # Shared schema upload: entries are written with ../upload/raw/schema/ as usual; finish()
        # points them at the shared upload and leaves the schema files out.
        self.schema_upload = shared_schema_upload()['upload_id'] if schema_upload else None
        if self.schema_upload and self.project_schema and self.project_schema not in shared_schema_upload().get('files', {}):
            raise ValueError(f'{self.project_schema} is not in {SHARED} (files); add it and update the schema upload')
        self.generated_by = generated_by
        self.files = []
        self._sample_views = {}   # sample entry path -> curves and images to show on that sample's entry
        self.external = []        # files kept on group storage (keep()); finish() lists them in external_files.csv
        self.translator = Path(translator) if translator else None   # the script that builds this upload (finish() copies it)
        # The project README (overview, goals, naming legend) goes to the upload root, where the
        # campaign entry links it (`readme: README.md`).
        self.readme = None
        if readme:
            shutil.copy(readme, self.out / 'README.md')
            self.readme = 'README.md'
        # Versions of the upload (versions.yaml next to the README; tools/new_version.py adds one).
        # Uploads on the shared schema upload need them: the campaign entry records the upload's
        # version and the core version it was built with, which ties a published project to its schema.
        self.versions = None
        vfile = Path(versions) if versions else (Path(readme).with_name('versions.yaml') if readme else None)
        if self.schema_upload:
            if not vfile or not vfile.is_file():
                raise ValueError(f'no versions file ({vfile or "versions.yaml next to the README"}); '
                                 f'start one: python tools/new_version.py {vfile or "<versions.yaml>"} "First version"')
            self.versions = read_versions(vfile)
            self.core_version, self.core_sha256 = core_version()
            last = self.versions[-1]
            if str(last['schema']) != self.core_version:
                raise ValueError(f'{vfile}: the core is {self.core_version}, the latest version ({last["version"]}) '
                                 f'was made with {last["schema"]}; add a version: python tools/new_version.py {vfile} "<changes>"')

    # ------------------------------------------------ each sample shows its own data
    def add_sample_curve(self, sample_path, technique, name, x, y, xlabel, ylabel, log_x=False, log_y=False):
        """Plot a curve (spectrum, scattering curve, DLS distribution, thermogram, voltammogram, ...)
        on the sample's own entry: one figure per technique, one trace per measurement, named by
        the measurement ID and how the sample was prepared for it."""
        self._sample_views.setdefault(sample_path, []).append(dict(
            kind='curve', technique=technique, name=name, x=[float(v) for v in x], y=[float(v) for v in y],
            xlabel=xlabel, ylabel=ylabel, log_x=log_x, log_y=log_y))

    def add_sample_spectrum(self, sample_path, technique, name, x, y, ylabel):
        """Optical spectrum on the sample's entry (wavelength axis in nm)."""
        self.add_sample_curve(sample_path, technique, name, x, y, 'Wavelength (nm)', ylabel)

    def add_sample_scattering(self, sample_path, technique, name, q, intensity, q_unit='1/Å'):
        """Small-angle scattering curve on the sample's entry (log-log; non-positive points dropped)."""
        pts = [(a, b) for a, b in zip(q, intensity) if a > 0 and b > 0]
        self.add_sample_curve(sample_path, technique, name, [a for a, _ in pts], [b for _, b in pts],
                              f'q ({q_unit})', 'I (as recorded)', log_x=True, log_y=True)

    def add_sample_image(self, sample_path, technique, name, image, max_px=320):
        """A thumbnail of an image (micrograph, AFM map, photo) on the sample's entry; the full file
        stays with the measurement. Returns False if the image cannot be read."""
        uri = image_uri(image, max_px)
        if uri is None:
            return False
        self._sample_views.setdefault(sample_path, []).append(dict(kind='image', technique=technique, name=name, source=uri))
        return True

    def _write_sample_figures(self):
        """Write the collected views into each sample entry's figures (core PRGSample is a PlotSection;
        figures written in the entry are kept by NOMAD and shown on the entry page)."""
        for path, views in self._sample_views.items():
            doc = self.read(path)
            figures, curves = [], {}
            for v in views:
                if v['kind'] == 'curve':
                    curves.setdefault(v['technique'], []).append(v)
            for tech, vs in sorted(curves.items()):
                layout = {'title': {'text': f'{tech}: {doc["data"].get("name", "")}'},
                          'xaxis': {'title': {'text': vs[0]['xlabel']}, **({'type': 'log'} if vs[0]['log_x'] else {})},
                          'yaxis': {'title': {'text': vs[0]['ylabel']}, **({'type': 'log'} if vs[0]['log_y'] else {})},
                          'legend': {'orientation': 'h', 'y': -0.25}, 'hovermode': 'closest'}
                figures.append({'label': tech, 'figure': {'data': [
                    {'type': 'scatter', 'mode': 'lines', 'name': v['name'], 'x': v['x'], 'y': v['y']} for v in vs],
                    'layout': layout}})
            for v in views:
                if v['kind'] == 'image':
                    figures.append(_image_fig(f'{v["technique"]}: {v["name"]}', v['name'], v['source']))
            for k, fgr in enumerate(figures):
                fgr.update(index=k, open=(k == 0))
            doc['data']['figures'] = figures
            self.write(path, doc['data'], workflow=doc.get('workflow2'))

    def _write_substance_structures(self):
        """Pin each substance's PubChem name to its compound ID (NOMAD then fills `pure_substance` from
        that compound) and draw its structure into `figures` (from PubChem's SMILES or the entry's own)."""
        from .chemistry import PUBCHEM_M_DEF, polymer_figure, pubchem, structure_figure
        for path in self.files:
            doc = self.read(path)
            data = doc['data']
            if not str(data.get('m_def', '')).endswith('#PRGSubstance'):
                continue
            if data.get('bigsmiles'):
                data['figures'] = [polymer_figure(data['bigsmiles'], data.get('name', ''))]
                self.write(path, data, workflow=doc.get('workflow2'))
                continue
            if 'pure_substance' not in data:
                continue
            ps = data['pure_substance']
            smiles = ps.get('smile')
            if ps.get('m_def') == PUBCHEM_M_DEF and not ps.get('pub_chem_cid'):
                if not ps.get('name'):
                    raise ValueError(f'{path}: a PubChem lookup needs pure_substance.name')
                info = pubchem(ps['name'])
                ps['pub_chem_cid'] = info['cid']
                smiles = smiles or info['smiles']
            if smiles:
                data['figures'] = [structure_figure(smiles, ps.get('name') or data.get('name', ''))]
            self.write(path, data, workflow=doc.get('workflow2'))

    def finish(self, outgoing=None):
        """Sync the staged build into the target folder; returns (written paths, unchanged, removed).
        With `outgoing`, the written (new or changed) files are also copied there, at the same
        relative paths: that folder is what to add to the campaign's living upload."""
        self._write_sample_figures()
        self._write_substance_structures()
        if self.schema_upload:
            shutil.rmtree(self.out / 'schema')
            for f in self.out.rglob('*.archive.yaml'):
                f.write_text(f.read_text().replace('../upload/raw/schema/', f'../uploads/{self.schema_upload}/raw/schema/'))
            self._write_schema_record()
        if self.translator:
            self._copy_translator()
        if self.external:
            import csv
            with open(self.out / 'external_files.csv', 'w', newline='') as f:
                w = csv.DictWriter(f, fieldnames=list(self.external[0]))
                w.writeheader()
                w.writerows(self.external)
        staged = {p.relative_to(self.out) for p in self.out.rglob('*') if p.is_file()}
        written, unchanged, removed = [], 0, 0
        for rel in sorted(staged):
            src, dst = self.out / rel, self.target / rel
            if dst.is_file() and filecmp.cmp(src, dst, shallow=False):
                unchanged += 1
                continue
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
            written.append(rel.as_posix())
            if outgoing:
                o = Path(outgoing) / rel
                o.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, o)
        if self.target.exists():
            for p in sorted(self.target.rglob('*'), reverse=True):
                if p.is_file() and p.relative_to(self.target) not in staged:
                    p.unlink()
                    removed += 1
                elif p.is_dir() and not any(p.iterdir()):
                    p.rmdir()
        shutil.rmtree(self.out)
        print(f'{self.target}: {len(written)} files written, {unchanged} unchanged, {removed} stale files removed'
              + (f'; upload version {self.versions[-1]["version"]}, core {self.core_version}' if self.versions else ''))
        return written, unchanged, removed

    # ---------------------------------------------------------------- schema
    @staticmethod
    def core(section):
        return f'../upload/raw/schema/{CORE_SCHEMA.name}#{section}'

    def proj(self, section):
        if not self.project_schema:
            raise ValueError('this upload has no project schema')
        return f'../upload/raw/schema/{self.project_schema}#{section}'

    # --------------------------------------------------------------- writing
    def write(self, path, data, workflow=None):
        """Write one entry; returns its upload-relative path (used for references)."""
        p = self.out / path
        p.parent.mkdir(parents=True, exist_ok=True)
        if self.versions and str(data.get('m_def', '')).endswith('#PRGCampaign'):
            data = {**data, 'upload_version': self.versions[-1]['version'], 'schema_version': self.core_version,
                    'schema_sha256': self.core_sha256, 'schema_upload': self.schema_upload,
                    'versions': [{'version': v['version'], 'date': str(v['date']), 'schema_version': str(v['schema']),
                                  **({'commit': v['commit']} if v.get('commit') else {}), 'changes': v['changes']}
                                 for v in self.versions]}
        doc = {'data': data}
        if workflow:
            doc['workflow2'] = workflow
        with open(p, 'w') as f:
            if self.generated_by:
                f.write(f'# Generated by {self.generated_by}\n')
            yaml.safe_dump(doc, f, sort_keys=False, allow_unicode=True, width=100)
        if path not in self.files:
            self.files.append(path)
        return path

    def read(self, path):
        return yaml.safe_load(open(self.out / path))

    def copy(self, src, dest):
        """Copy a file into the upload as produced; returns its upload-relative path."""
        if Path(dest).parts[0] == 'raw':
            raise ValueError('no folder may be called raw/ (the NOMAD GUI strips it from paths)')
        d = self.out / dest
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(src, d)
        return str(dest)

    def _write_schema_record(self):
        """Put a copy of the core schema and the registries the entries use into schema/, so the upload says what it
        was built with and stays readable without the shared schema upload. The copy is named so that NOMAD does not
        process it (entries keep pointing at the shared schema upload, rule G10)."""
        version, sha = core_version()
        dest = self.out / 'schema'
        dest.mkdir()
        shutil.copy(CORE_SCHEMA, dest / f'prg_eln_core_{version}.yaml')
        for name in ('parameters.yaml', 'projects.yaml', 'substances.yaml', 'shared_upload.yaml'):
            shutil.copy(REPO / 'schema' / name, dest / name)
        (dest / 'README.md').write_text(
            '# Schema and registries of this upload\n\n'
            f'The entries are defined by the PRG core schema {version}, held in the shared schema upload '
            f'`{self.schema_upload}` on NOMAD (their `m_def` points there). `prg_eln_core_{version}.yaml` is a copy of '
            f'that file (`prg_eln.archive.yaml`, SHA-256 `{sha}`, also in `shared_upload.yaml`), not processed by NOMAD; '
            'to use it as a schema elsewhere, rename it to `prg_eln.archive.yaml`. Registries (not part of the schema): '
            '`parameters.yaml` (parameter terms), `substances.yaml` (chemical labels, PubChem identities, synonyms), '
            '`projects.yaml` (project codes). Source: https://github.com/pozzo-research-group/PRG-NOMAD-ELN-Generic\n')

    def _copy_translator(self):
        """Put the translator, the toolkit it imports and the registries it reads into code/translator/, so
        the upload records how it was built, also without the repository."""
        dest = self.out / 'code/translator'
        (dest / 'prg_eln').mkdir(parents=True, exist_ok=True)
        shutil.copy(self.translator, dest / self.translator.name)
        for f in sorted((REPO / 'tools/prg_eln').iterdir()):
            if f.suffix in ('.py', '.yaml'):
                shutil.copy(f, dest / 'prg_eln' / f.name)
        (dest / 'README.md').write_text(
            '# How this upload was built\n\n'
            f'`{self.translator.name}` translated the source data into this upload with the group toolkit `prg_eln/` '
            '(as of this version), the core schema and the registries in the upload\'s `schema/` folder. '
            'The campaign entry records the version, date and repository commit of each build; the repository, with '
            'the core schema, rules and documentation, is https://github.com/pozzo-research-group/PRG-NOMAD-ELN-Generic '
            '(commits made before 2026-12-15 are mapped to their public counterparts in docs/dev/commit_map.txt). To rebuild, place '
            '`prg_eln/` in a `tools/` folder beside that `schema/` folder (core copy renamed to `prg_eln.archive.yaml`), '
            'and run the translator with the source data (see its docstring).\n')

    # ------------------------------------------------- files over the request limit
    REQUEST_LIMIT = 0.9e6   # central NOMAD refuses requests near 1 MB (2026-12-10); an Oasis has no such limit

    def keep(self, src, dest, public_copy=''):
        """Copy a file into the upload, or, when it is over the request limit even compressed, keep it on
        group storage: listed in external_files.csv with size, SHA-256 and its public copy (the DOI or URL
        of the record it came from; needed before publishing, docs/rules/FORMATS.md). Returns the
        upload-relative path, or None for a file left out."""
        import hashlib
        import zlib
        src = Path(src)
        size = src.stat().st_size
        if size > 50e6 or (size > self.REQUEST_LIMIT and len(zlib.compress(src.read_bytes(), 6)) > self.REQUEST_LIMIT):
            h = hashlib.sha256()
            with open(src, 'rb') as f:
                for block in iter(lambda: f.read(1 << 22), b''):
                    h.update(block)
            self.external.append({'file': src.name, 'intended path': str(dest), 'bytes': size, 'sha256': h.hexdigest(),
                                  'public copy': public_copy})
            return None
        return self.copy(src, dest)

    def outside(self, dests, affects='raw_files'):
        """An issue naming the files of `dests` that keep() left on group storage (empty list if none)."""
        left = [e['file'] for e in self.external if e['intended path'] in {str(d) for d in dests}]
        return [issue('missing information', f'{len(left)} file(s) too large for central NOMAD (over 0.9 MB) are kept on group '
                      f'storage, listed with SHA-256 in external_files.csv: {", ".join(left[:6])}{" ..." if len(left) > 6 else ""}.',
                      affects)] if left else []


# ------------------------------------------------------------- references
def ref(path, section='data'):
    """Reference to an entry of this upload in processed-archive form."""
    return f'../upload/archive/mainfile/{path}#{section}'


def link(name, target):
    """A workflow input/output. `target` is an entry path or a full reference."""
    return {'name': name, 'section': target if target.startswith('../') else ref(target)}


def task(path, inputs, outputs, name=None):
    return {'name': name or entry_stem(path), 'section': ref(path),
            'inputs': inputs, 'outputs': outputs}


def subworkflow(name, inputs, outputs, tasks):
    """A NOMAD Workflow is itself a Task, so sub-workflows nest."""
    return {'m_def': WORKFLOW, 'name': name, 'inputs': inputs, 'outputs': outputs, 'tasks': tasks}


def workflow(name, inputs, outputs, tasks):
    return {'m_def': WORKFLOW, 'name': name, 'inputs': inputs, 'outputs': outputs, 'tasks': tasks}


def entry_stem(path):
    """Entry file name without .archive.yaml (by convention the lab ID)."""
    return Path(path).name.replace('.archive.yaml', '')


def component(system, amount_source, name=None, **amounts):
    """One ingredient (core PRGComponent) of a sample: `system` is the entry path of a substance
    or stock; amounts are volume (uL), mass, mass_fraction, volume_fraction, mass_concentration.
    The name is written explicitly so it does not depend on resolving the reference."""
    return {'m_def': UploadBuilder.core('PRGComponent'), 'name': name or entry_stem(system),
            'system': ref(system), 'amount_source': amount_source, **amounts}


# ------------------------------------------------------------ small pieces
def subject_of(substance):
    """The subject name of a substance for parameters (rule G10): its label in schema/substances.yaml, found from the
    <substance> part of its PRG_SUB_ ID (ID or entry path), e.g. 'PRG_SUB_HAuCl4-trihydrate_SigmaAldrich' -> 'HAuCl4';
    that part itself for a chemical not yet registered."""
    from .substances import label_of
    stem = entry_stem(substance) if '/' in substance or substance.endswith('.archive.yaml') else substance
    if not stem.startswith('PRG_SUB_'):
        raise ValueError(f'{substance!r} is not a PRG_SUB_ substance ID')
    part = stem.split('_')[2]
    return label_of(part) or part


def _core_enum(section, quantity):
    """The allowed values of an enumeration in the core schema (checked when writing, not on the server)."""
    core_schema = _core()
    t = core_schema['definitions']['sections'][section]['quantities'][quantity]['type']
    return t['type_data'] if isinstance(t, dict) else None


def _core():
    global _CORE
    if _CORE is None:
        _CORE = yaml.safe_load((Path(__file__).resolve().parents[2] / 'schema/prg_eln.archive.yaml').read_text())
    return _CORE


_CORE = None


def _step_actions():
    """The step actions of the core schema (PRGProcessStep.action)."""
    return _core_enum('PRGProcessStep', 'action')




def step(name, action, duration_s=None, temperature_c=None, comment=None, **extra):
    if action not in _step_actions():
        raise ValueError(f'step action {action!r} is not in the core vocabulary: {", ".join(_step_actions())}')
    s = {'name': name, 'action': action}
    if duration_s is not None:
        s['duration'] = float(duration_s)
    if temperature_c is not None:
        s['temperature'] = temperature_c + 273.15
    if comment:
        s['comment'] = comment
    s.update({k: v for k, v in extra.items() if v is not None})
    return s


def alias(scheme, value):
    return {'scheme': scheme, 'value': str(value)}


def issue(kind, description, affects=None, status='open', resolution=None):
    d = {'kind': kind, 'description': description, 'status': status}
    if affects:
        d['affects'] = affects
    if resolution:
        d['resolution'] = resolution
    return d


def decision(action, sample_set=None, sample_set_lab_id=None, decided_by=None, rationale=None):
    """One PRGDecision for PRGAnalysis.decisions: what the analysis decided next and on which sample
    set (an entry path from write(); give its lab ID too). Unknown values stay out (never guessed)."""
    for field, v in (('action', action), ('decided_by', decided_by)):
        if v is not None and v not in _core_enum('PRGDecision', field):
            raise ValueError(f'decision {field} {v!r} is not one of {_core_enum("PRGDecision", field)}')
    if sample_set and not sample_set_lab_id:
        raise ValueError('decision: give the sample set\'s lab ID with its reference')
    d = {'action': action}
    for k, v in (('sample_set', ref(sample_set) if sample_set else None), ('sample_set_lab_id', sample_set_lab_id),
                 ('decided_by', decided_by), ('rationale', rationale)):
        if v is not None:
            d[k] = v
    return d


def param(name=None, value=None, unit=None, text=None, role=None, source=None, *, quantity=None,
          subject=None, condition=None, statistic=None, uncertainty=None, method=None):
    """One PRGParameter. On the shared schema upload give `quantity` (a term from
    schema/parameters.yaml) and, as needed, subject, condition and statistic; the name is built from
    them (rule G10):  param(quantity='molar concentration', subject='HAuCl4', value=89, unit='umol/L',
    role='design').  Older projects pass a free `name`."""
    if quantity is not None:
        from .vocabulary import parameter_name, terms
        if quantity not in terms():
            raise ValueError(f'quantity {quantity!r} is not in schema/parameters.yaml: add the term there or use a listed one')
        built = parameter_name(quantity, subject, condition, statistic)
        if name is not None and name != built:
            raise ValueError(f'name {name!r} differs from {built!r}, the name built from quantity, subject, condition, statistic')
        name = built
        from .substances import subject_problem
        problem = subject_problem(subject) if subject else None
        if problem:
            raise ValueError(problem)
    if not name:
        raise ValueError('give quantity (shared schema) or name')
    for field, v in (('role', role), ('source', source)):
        allowed = _core_enum('PRGParameter', field)
        if v is not None and v not in allowed:
            raise ValueError(f'parameter {field} {v!r} is not one of {allowed}')
    d = {'name': name}
    for k, v in (('quantity', quantity), ('subject', subject), ('condition', condition), ('statistic', statistic),
                 ('value', value), ('unit', unit), ('text_value', text), ('uncertainty', uncertainty),
                 ('method', method), ('role', role), ('source', source)):
        if v is not None:
            d[k] = float(v) if k in ('value', 'uncertainty') else v
    return d


def local_time(timestamp, tz):
    """ISO timestamp with UTC offset for a naive instrument clock reading in time zone `tz`
    (IANA name, from the instrument entry). Daylight saving time is handled."""
    t = _dt.datetime.fromisoformat(str(timestamp).replace(' ', 'T'))
    if t.tzinfo is None:
        t = t.replace(tzinfo=ZoneInfo(tz))
    return t.isoformat()


def image_uri(image, max_px=320):
    """A PNG data URI of an image file, at most max_px wide or high; None if it cannot be read.
    16-bit and float micrographs are scaled min..max to 8 bit."""
    import base64
    import io
    try:
        from PIL import Image
        im = Image.open(image)
        im.seek(0)
        if im.mode in ('I', 'I;16', 'I;16B', 'I;16L', 'F'):
            import numpy as np
            a = np.asarray(im, dtype=float)
            lo, hi = float(a.min()), float(a.max())
            im = Image.fromarray(((a - lo) / ((hi - lo) or 1) * 255).astype('uint8'), 'L')
        elif im.mode not in ('L', 'RGB'):
            im = im.convert('RGB')
        if im.mode == 'RGB':
            import numpy as np
            a = np.asarray(im)
            if (a[..., 0] == a[..., 1]).all() and (a[..., 1] == a[..., 2]).all():
                im = im.convert('L')  # grey images saved as RGB (JPEG exports): a third of the size
        im.thumbnail((max_px, max_px))
        buf = io.BytesIO()
        im.save(buf, format='PNG')
    except Exception:  # noqa: BLE001
        return None
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()


def _image_fig(label, title, uri):
    return {'label': label, 'figure': {'data': [{'type': 'image', 'source': uri}],
            'layout': {'title': {'text': title}, 'xaxis': {'visible': False}, 'yaxis': {'visible': False},
                       'margin': {'l': 10, 'r': 10, 't': 40, 'b': 10}}}}


def image_figures(images, max_px=480, technique='', budget=600_000):
    """Figures for a measurement's own `figures` (G5): one per image file, first one open, until the
    PNG data reach `budget` bytes (central NOMAD refuses entry files near 1 MB); the caller says how
    many of how many are shown. Fails loudly if an image cannot be read."""
    figs, used = [], 0
    for p in images:
        uri = image_uri(p, max_px)
        if uri is None:
            raise ValueError(f'cannot read image {p}')
        if figs and used + len(uri) > budget:
            break
        used += len(uri)
        name = Path(p).name
        figs.append({**_image_fig(f'{technique}: {name}' if technique else name, name, uri),
                     'index': len(figs), 'open': not figs})
    return figs
