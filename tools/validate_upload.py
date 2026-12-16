"""Check a PRG upload folder offline before it goes to NOMAD (any project).

1. Lint (no NOMAD needed): every lab_id follows the ID conventions (tools/prg_eln/ids.py), every
   ../upload/archive/mainfile/<path> reference points to a file in the upload, no folder is raw/,
   no folder holds more than 100 entries, and scattering/spectroscopy measurements carry their
   standard-format file (rule G4, docs/rules/FORMATS.md); on the shared schema upload, every
   parameter has a quantity from schema/parameters.yaml, a matching name and unit (rule G10).
2. Process every entry with the installed NOMAD (parser + normalizers), report errors/warnings,
   and save the processed archives as JSON. A field NOMAD drops because the schema has no such
   field (NOMAD only ignores it) is reported as an error.
3. For every other file, report which NOMAD parser would claim it (an unexpected match becomes
   an extra entry on the server, and can fail there).

Uploads on the shared PRG schema upload (entries with m_def ../uploads/<id>/raw/schema/...; see
schema/shared_upload.yaml) are checked in a temporary copy: the schema files are put back from this
repository and the references made local, because offline NOMAD cannot read another upload.

Usage (run from anywhere):
    python tools/validate_upload.py <upload dir> <output dir for processed archives>
Requires `pip install nomad-lab pynxtools` (tested with 2.0.1 / 0.16.0, as on central NOMAD) and libmagic.
"""

import io
import json
import os
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prg_eln.ids import PATTERNS  # noqa: E402
from prg_eln.vocabulary import check_parameter  # noqa: E402

from nomad.client import normalize_all
from nomad.datamodel import EntryArchive, EntryMetadata
from nomad.datamodel.context import ClientContext
from nomad.parsing.parser import ArchiveParser

upload, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
out.mkdir(parents=True, exist_ok=True)

# ------------------------------------------- shared schema upload: check a local copy
SHARED_LINT = []
_shared_ids = {m for f in upload.rglob('*.archive.yaml')
               for m in re.findall(r'\.\./uploads/([^/\s]+)/raw/schema/', f.read_text())}
if _shared_ids:
    import shutil
    import tempfile
    _reg = yaml.safe_load((Path(__file__).resolve().parents[1] / 'schema/shared_upload.yaml').read_text()) or {}
    _sid = _reg.get('upload_id')
    for _other in sorted(_shared_ids - {_sid}):
        SHARED_LINT.append(f'entries point at schema upload {_other}, but schema/shared_upload.yaml names {_sid!r}')
    _copy = Path(tempfile.mkdtemp(prefix='prg_validate_')) / upload.name
    shutil.copytree(upload, _copy)
    (_copy / 'schema').mkdir(exist_ok=True)
    for _name, _src in (_reg.get('files') or {}).items():
        shutil.copy(Path(__file__).resolve().parents[1] / _src, _copy / 'schema' / _name)
    for _f in _copy.rglob('*.archive.yaml'):
        _f.write_text(re.sub(r'\.\./uploads/[^/\s]+/raw/schema/', '../upload/raw/schema/', _f.read_text()))
    print(f'shared schema upload {_sid}: checking a local copy with its schema files ({_copy})')
    upload = _copy
os.chdir(upload)
# `nomad parse` resolves ../upload/raw/<path> against the *mainfile's* folder. On an Oasis these
# paths are relative to the upload root, so we build the same client context pinned to the root.
CTX = ClientContext(local_dir=str(upload))


# Things only a server can do, reported separately and not counted as failures:
# - an entry referencing an entry that itself references further entries (needs upload_id);
# - the tabular parser creating new entries from a design table (needs a server upload).
OFFLINE_ONLY = ('Only archives with upload_id can be referenced', "'ClientContext' object has no attribute 'upload'")
# Known NOMAD 2.0.1 issue, harmless: PlotSection tests a numpy array with `if`, logs this warning and
# still draws the plot (seen for spectra whose wavelength axis has a unit). Counted separately.
KNOWN_NOMAD = ('The truth value of an array with more than one element is ambiguous',)


def offline_only(event):
    return any(t in event[1] or t in event[2].get('exc_info', '') for t in OFFLINE_ONLY)


class Collect:
    """Minimal structlog-compatible logger that records warnings and errors."""

    def __init__(self):
        self.events = []

    def bind(self, **kw):
        return self

    def _log(self, level, msg, **kw):
        if level in ('warning', 'error'):
            self.events.append((level, str(msg), {k: str(v)[:200] for k, v in kw.items()}))

    def debug(self, msg, **kw):
        pass

    def info(self, msg, **kw):
        pass

    def warning(self, msg, **kw):
        self._log('warning', msg, **kw)

    warn = warning

    def error(self, msg, **kw):
        self._log('error', msg, **kw)

    def exception(self, msg, **kw):
        self._log('error', msg, **kw)


# ------------------------------------------------------------------ 1. lint
lint = list(SHARED_LINT)
_campaigns = []  # campaign entries (each records the upload's version)
_LAB_IDS = {}  # entry path -> its data.lab_id (read once)
_CORE_PLOT_SECTIONS = set()  # filled from schema files; core schema is read first below
_core = upload / 'schema' / 'prg_eln.archive.yaml'
if _core.exists():
    for _n, _s in ((yaml.safe_load(_core.read_text()) or {}).get('definitions', {}).get('sections', {}) or {}).items():
        if 'nomad.datamodel.metainfo.plot.PlotSection' in (_s.get('base_sections') or []):
            _CORE_PLOT_SECTIONS.add(_n)
for f in sorted(upload.rglob('*')):
    rel = f.relative_to(upload).as_posix()
    if rel.split('/')[0] == 'raw':
        lint.append(f'{rel}: no folder may be called raw/')
    if re.search(r'( \d+| \(\d+\)|conflicted copy)(\.[^/]*)?$', f.name):
        lint.append(f'{rel}: looks like a file-sync duplicate (iCloud/Dropbox); rebuild or delete it')
    if not rel.endswith('.archive.yaml'):
        continue
    text = f.read_text()
    for target in re.findall(r'\.\./upload/archive/mainfile/(\S+?)#', text):
        if not (upload / target).exists():
            lint.append(f'{rel}: reference to missing file {target}')
    doc = yaml.safe_load(text) or {}
    # The NOMAD GUI does not find `figures` inherited from a PlotSection in another file
    # ("No definition for property data/figures"): sections must list PlotSection directly.
    plot_bases = {name for name, s in (doc.get('definitions', {}).get('sections', {}) or {}).items()
                  if 'nomad.datamodel.metainfo.plot.PlotSection' in (s.get('base_sections') or [])}
    _CORE_PLOT_SECTIONS.update(plot_bases)
    for name, s in (doc.get('definitions', {}).get('sections', {}) or {}).items():
        bases = [str(b) for b in (s.get('base_sections') or [])]
        cross = [b.split('#')[-1] for b in bases if '#' in b]
        if any(c in _CORE_PLOT_SECTIONS for c in cross) and \
                'nomad.datamodel.metainfo.plot.PlotSection' not in bases:
            lint.append(f'{rel}: section {name} extends a plot section from another file; add '
                        'nomad.datamodel.metainfo.plot.PlotSection to its base_sections or its plots will not render')
    data = doc.get('data', {})
    lab_id = data.get('lab_id') if isinstance(data, dict) else None
    # Rule 3: a reference's lab ID (reference/lab_id, <field>/<field>_lab_id) is the target's lab_id
    def _refs(x):
        if isinstance(x, dict):
            for k, v in x.items():
                m = re.fullmatch(r'\.\./upload/archive/mainfile/(\S+?)#/?data', v) if isinstance(v, str) else None
                given = x.get('lab_id' if k == 'reference' else f'{k}_lab_id')
                if m and given is not None:
                    yield m.group(1), given
                yield from _refs(v)
        elif isinstance(x, list):
            for v in x:
                yield from _refs(v)
    for target, given in _refs(data):
        if (upload / target).exists():
            if target not in _LAB_IDS:
                m = re.search(r'^  lab_id: (.+)$', (upload / target).read_text(), re.M)  # top-level data.lab_id
                _LAB_IDS[target] = yaml.safe_load(m.group(1)) if m else None
            want = _LAB_IDS[target]
            if want and want != given:
                lint.append(f'{rel}: reference to {target} says lab ID {given!r}, the entry has {want!r}')
    # Rule G4: measurement types whose standard format our tools write must carry it (docs/rules/FORMATS.md)
    m_def = str(data.get('m_def', '')) if isinstance(data, dict) else ''
    if m_def.endswith(('#ScatteringCurveMeasurement', '#SpectroscopyMeasurement')):
        nx = data.get('nexus_file')
        if not nx:
            lint.append(f'{rel}: no standard-format file (nexus_file); see docs/rules/FORMATS.md (rule G4)')
        elif not (upload / nx).exists():
            lint.append(f'{rel}: nexus_file {nx} is not in the upload')
    # Any NeXus standard (core v0.7): nexus_files exist and carry the definition named in nexus_definition
    nx_files = data.get('nexus_files') if isinstance(data, dict) else None
    if nx_files:
        want = data.get('nexus_definition')
        if not want:
            lint.append(f'{rel}: nexus_files without nexus_definition')
        for nx in nx_files:
            if not (upload / nx).exists():
                lint.append(f'{rel}: nexus file {nx} is not in the upload')
            elif want:
                from prg_eln.nexus import definition
                got = definition(upload / nx)
                if got != want:
                    lint.append(f'{rel}: {nx} is {got}, nexus_definition says {want}')
    # Rule G10: on the shared schema upload, every parameter has a quantity from schema/parameters.yaml
    if _shared_ids:
        def _params(x):
            if isinstance(x, dict):
                for k, v in x.items():
                    if k in ('parameters', 'properties', 'values') and isinstance(v, list):
                        yield from (p for p in v if isinstance(p, dict))
                    else:
                        yield from _params(v)
            elif isinstance(x, list):
                for v in x:
                    yield from _params(v)
        for problem in sorted({m for p in _params(data) for m in check_parameter(p)}):
            lint.append(f'{rel}: {problem}')
    # Versions (core v0.9): the campaign names the upload's version and the core version it was built with
    if _shared_ids and m_def.endswith('#PRGCampaign'):
        _campaigns.append(rel)
        from prg_eln.builder import core_version
        _v, _sha = core_version()
        vs = data.get('versions') or []
        if not data.get('upload_version') or not vs:
            lint.append(f'{rel}: no upload_version/versions; add versions.yaml next to the README (tools/new_version.py)')
        elif data['upload_version'] != vs[-1].get('version'):
            lint.append(f'{rel}: upload_version {data["upload_version"]} is not the latest of versions ({vs[-1].get("version")})')
        if data.get('schema_version') != _v or data.get('schema_sha256') != _sha:
            lint.append(f'{rel}: built with core {data.get("schema_version")!r}, the repository has {_v} '
                        f'(or the core file changed since); rebuild')
    if lab_id and not any(p.match(lab_id) for p in PATTERNS.values()):
        lint.append(f'{rel}: lab_id {lab_id!r} does not follow the PRG ID conventions')
if _shared_ids and not _campaigns:
    lint.append('no campaign entry (PRGCampaign): it records the upload version and the core version')
if not (upload / 'README.md').exists():
    lint.append('README.md: no project README at the upload root (template: docs/templates/PROJECT_README.md)')
# NOMAD warns "many aux files in its directory" when a folder holds many entry files (seen
# with 134; not with 68). Keep folders at or below 100 entries: one per plate, run or measurement.
from collections import Counter  # noqa: E402
per_dir = Counter(p.parent.relative_to(upload).as_posix() for p in upload.rglob('*')
                  if p.name.endswith('.archive.yaml') or p.suffix == '.nxs')
for d, n in sorted(per_dir.items()):
    if n > 100:
        lint.append(f'{d}/: {n} entry files in one folder; split it (e.g. per plate or run) to avoid NOMAD "many aux files" warnings')
print(f'lint: {len(lint)} problems')
for msg in lint:
    print('   ', msg)
# Vocabulary gaps (not problems): parameters recorded with the last-resort quantities point to terms worth adding
from collections import Counter as _C  # noqa: E402
_gap = _C()
for f in upload.rglob('*.archive.yaml'):
    for m in re.finditer(r"quantity: (other|legacy column)\n(?:\s+subject: (.+)\n)?", f.read_text()):
        _gap[(m.group(1), (m.group(2) or '').strip())] += 1
if _gap:
    print(f'vocabulary gaps: {sum(_gap.values())} parameters use "other" or "legacy column" (candidate terms):')
    for (q, s), n in _gap.most_common(10):
        print(f'    {n:5d}  {q}: {s}')

# -------------------------------------------------------------- 2. process
def dropped_fields(given, kept, path='data'):
    """Fields written in the entry file that are missing after processing: NOMAD silently ignores
    a key its schema does not define (e.g. `parameters` where the section has `properties`)."""
    if isinstance(given, dict) and isinstance(kept, dict):
        for k, v in given.items():
            if v in (None, [], {}, ''):   # empty values are dropped by NOMAD; nothing is lost
                continue
            if k not in kept:
                yield f'{path}.{k}'
            else:
                yield from dropped_fields(v, kept[k], f'{path}.{k}')
    elif isinstance(given, list) and isinstance(kept, list) and len(given) == len(kept):
        for i, (a, b) in enumerate(zip(given, kept)):
            yield from dropped_fields(a, b, f'{path}[{i}]')


summary = []
files = sorted(p for p in upload.rglob('*.archive.yaml')) + sorted(upload.rglob('*.nxs'))
for f in files:
    rel = f.relative_to(upload).as_posix()
    log = Collect()
    try:
        if f.suffix == '.nxs':  # NeXus files go through NOMAD's own parser matching (pynxtools)
            from nomad.client import parse
            archive = parse(str(f), logger=log)[0]
            normalize_all(archive, logger=log)
            d = archive.m_to_dict(with_root_def=False)
            (out / (rel.replace('/', '__') + '.json')).write_text(json.dumps(d, default=str, indent=1))
            summary.append({'file': rel, 'status': 'ok', 'errors': [e for e in log.events if e[0] == 'error'],
                            'warnings': [e for e in log.events if e[0] == 'warning']})
            print(f"ok     E{len(summary[-1]['errors'])} W{len(summary[-1]['warnings'])}  {rel}")
            continue
        archive = EntryArchive(m_context=CTX, metadata=EntryMetadata(mainfile=rel))
        # ../upload/archive/mainfile/<path>#data needs processed archives on a server; offline we
        # check the same target through its raw file instead (the file itself is not changed).
        text = re.sub(r'\.\./upload/archive/mainfile/(\S+?)#/?data', r'../upload/raw/\1#/data', f.read_text())
        ArchiveParser().parse_file(rel, io.StringIO(text), archive, logger=log)
        normalize_all(archive, logger=log)
        d = archive.m_to_dict(with_root_def=False)
        for field in dropped_fields((yaml.safe_load(text) or {}).get('data'), d.get('data')):
            log.events.append(('error', f'field not in the schema, ignored by NOMAD: {field}', {}))
        target = out / (rel.replace('/', '__') + '.json')
        target.write_text(json.dumps(d, default=str, indent=1))
        status = 'ok'
    except Exception as e:  # noqa: BLE001
        status = f'FAILED: {type(e).__name__}: {e}'
    errs = [e for e in log.events if e[0] == 'error' and not offline_only(e)]
    known = [e for e in log.events if e[0] == 'warning' and any(t in e[1] for t in KNOWN_NOMAD)]
    warns = [e for e in log.events if e[0] == 'warning' and e not in known]
    offline = [e for e in log.events if e[0] == 'error' and offline_only(e)]
    summary.append({'file': rel, 'status': status, 'errors': errs, 'warnings': warns, 'offline_only': len(offline),
                    'known_nomad_warnings': len(known)})
    print(f'{status:6.6s} E{len(errs)} W{len(warns)}{f" (+{len(offline)} offline-only)" if offline else ""}  {rel}')
    for e in errs + warns:
        print('        ', e[0], e[1][:160], e[2] if e[2] else '')

# ------------------------------------------- 3. other files: parser matching
from nomad.parsing.parsers import match_parser  # noqa: E402

claimed = []
for f in sorted(upload.rglob('*')):
    if f.is_dir() or f.name.endswith('.archive.yaml') or f.suffix == '.nxs':
        continue
    parser, _ = match_parser(str(f))
    if parser is not None:
        claimed.append(f'{f.relative_to(upload).as_posix()}: {parser.name}')
print(f'other files claimed by a NOMAD parser (become extra entries): {len(claimed)}')
for msg in claimed:
    print('   ', msg)

(out / '_validation_summary.json').write_text(json.dumps(
    {'lint': lint, 'other_files_claimed': claimed, 'entries': summary}, indent=1))
n_ok = sum(s['status'] == 'ok' for s in summary)
n_off = sum(s.get('offline_only', 0) for s in summary)
print(f'\n{n_ok}/{len(summary)} entries processed; '
      f'{sum(len(s["errors"]) for s in summary)} errors, {sum(len(s["warnings"]) for s in summary)} warnings'
      + (f'; {n_off} offline-only reference errors (resolved on the server)' if n_off else '')
      + (f'; {n_known} known harmless NOMAD plot warnings' if (n_known := sum(s.get('known_nomad_warnings', 0) for s in summary)) else ''))
