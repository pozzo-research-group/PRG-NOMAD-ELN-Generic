"""Process every entry of the upload with the installed NOMAD (parser + normalizers),
report errors/warnings, and save the processed archives as JSON.

Usage (run from anywhere):
    python validate_upload.py <upload dir> <output dir for processed archives>
Requires `pip install nomad-lab pynxtools` (tested with 2.0.1 / 0.16.0, as on central NOMAD) and libmagic.
"""

import io
import json
import os
import re
import sys
from pathlib import Path

from nomad.client import normalize_all
from nomad.datamodel import EntryArchive, EntryMetadata
from nomad.datamodel.context import ClientContext
from nomad.parsing.parser import ArchiveParser

upload, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
out.mkdir(parents=True, exist_ok=True)
os.chdir(upload)
# `nomad parse` resolves ../upload/raw/<path> against the *mainfile's* folder. On an Oasis these
# paths are relative to the upload root, so we build the same client context pinned to the root.
CTX = ClientContext(local_dir=str(upload))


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
        target = out / (rel.replace('/', '__') + '.json')
        target.write_text(json.dumps(d, default=str, indent=1))
        status = 'ok'
    except Exception as e:  # noqa: BLE001
        status = f'FAILED: {type(e).__name__}: {e}'
    errs = [e for e in log.events if e[0] == 'error']
    warns = [e for e in log.events if e[0] == 'warning']
    summary.append({'file': rel, 'status': status, 'errors': errs, 'warnings': warns})
    print(f'{status:6.6s} E{len(errs)} W{len(warns)}  {rel}')
    for e in errs + warns:
        print('        ', e[0], e[1][:160], e[2] if e[2] else '')

(out / '_validation_summary.json').write_text(json.dumps(summary, indent=1))
n_ok = sum(s['status'] == 'ok' for s in summary)
print(f'\n{n_ok}/{len(summary)} entries processed; '
      f'{sum(len(s["errors"]) for s in summary)} errors, {sum(len(s["warnings"]) for s in summary)} warnings')
