#!/usr/bin/env python3
"""Minimal NOMAD API client for the nomad-upload skill (standard library only).

Commands:
  info                                   server version and deployment (no login)
  whoami                                 confirm credentials (needs users:read)
  upload DIR --name NAME [--group G] [--report F]
                                         zip DIR, create a new (unpublished) upload, share it with group G
                                         (default $NOMAD_GROUP) as reviewers, wait, summarize
  share UPLOAD_ID --group G [--role reviewer|coauthor]
                                         give a NOMAD user group access to an upload (reviewer: read-only;
                                         coauthor: can edit); members then find its entries in their searches
  status UPLOAD_ID                       processing status of an upload
  entries UPLOAD_ID [--report F]         per-entry processing status, errors and warnings
  reprocess UPLOAD_ID [--report F]       re-run processing of an upload (token needs uploads:process)
  add UPLOAD_ID DIR [--report F]         add a batch to an existing upload: DIR's files go in at the same
                                         relative paths (new files added, same-named files replaced),
                                         then NOMAD processes. The way to grow a campaign's living upload.
  upload and add send at most --max-mb (default 0.9) of zipped files per request: central NOMAD refuses
  larger requests (HTTP 413; under 1 MB on 2026-12-10). A single file over the limit is refused up front. Larger folders go in several requests, in
  dependency order (inventory, protocols, samples, runs, data files, measurements, analyses, campaign).
  replace UPLOAD_ID FILE --root DIR      re-send one file (path relative to DIR) and reprocess it (uploads:write)
  remove UPLOAD_ID PATH... [--retire-schema]
                                         delete files from an unpublished upload (not entry files: their IDs would
                                         go); --retire-schema allows schema/<file>.archive.yaml copies that no
                                         entry uses any more (after moving to the shared schema upload)
  metadata UPLOAD_ID [--name N] [--description TEXT] [--reference URL ...] [--dataset NAME]
                                         set the upload's name and references (replacing them) and put all its
                                         entries in a dataset of yours (created if new; also after publishing)
  doi DATASET_NAME                       ask NOMAD to register a DOI for a dataset of yours (after publishing;
                                         the dataset cannot change afterwards)
  delete UPLOAD_ID --yes                 delete an unpublished upload (only when the user asks)

Configuration (environment or a .env file found in the current dir or a parent):
  NOMAD_URL       API base, default https://nomad-lab.eu/prod/v1/api/v1  (Oasis: http://localhost/nomad-oasis/api/v1)
  NOMAD_TOKEN     personal access token (nomad_pat_...), preferred
  NOMAD_USERNAME / NOMAD_PASSWORD   fallback when no token is set
  NOMAD_GROUP     optional: name of the user group every new upload is shared with (as reviewers)
Credentials are never printed. Uploads are never published by this script.
"""

import argparse
import io
import http.client
import json
import re
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import zipfile
import zlib
from pathlib import Path

DEFAULT_URL = 'https://nomad-lab.eu/prod/v1/api/v1'


# ------------------------------------------------------------------ config
def load_env():
    for d in [Path.cwd(), *Path.cwd().parents]:
        f = d / '.env'
        if f.is_file():
            for line in f.read_text().splitlines():
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    k, v = line.split('=', 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
            return f
    return None


def base_url():
    return os.environ.get('NOMAD_URL', DEFAULT_URL).rstrip('/')


def gui_url(upload_id, entry_id=None):
    """Link for people. Central NOMAD: the current interface, where an upload is a project
    (https://nomad-lab.eu/projects/<upload>/entries/<entry>); workflow graphs are on entry pages.
    Other servers (Oasis): the classic interface."""
    api = base_url()
    root = api[: -len('/api/v1')] if api.endswith('/api/v1') else api
    if root.startswith('https://nomad-lab.eu/'):
        return f'https://nomad-lab.eu/projects/{upload_id}' + (f'/entries/{entry_id}' if entry_id else '')
    return f'{root}/gui/user/uploads/upload/id/{upload_id}' + (f'/entry/id/{entry_id}' if entry_id else '')


# ------------------------------------------------------------------- http
def request(method, path, token=None, data=None, headers=None, query=None, timeout=600, retries=4,
            idempotent=None):
    """HTTP request. Requests that are safe to repeat (GET, and PUTs of files into an upload) are
    retried when central NOMAD drops the connection, which it does intermittently."""
    if idempotent is None:
        idempotent = method == 'GET'
    for attempt in range(retries if idempotent else 1):
        try:
            return _request(method, path, token, data, headers, query, timeout, gateway_ok=idempotent and method == 'PUT')
        except (ConnectionError, TimeoutError) as e:
            if not idempotent or attempt == retries - 1:
                raise
            print(f'  connection dropped ({type(e).__name__}); retrying…')
            time.sleep(3 * (attempt + 1))


def _request(method, path, token, data, headers, query, timeout, gateway_ok=False):
    url = base_url() + path
    if query:
        url += '?' + urllib.parse.urlencode({k: v for k, v in query.items() if v is not None})
    h = {'Accept': 'application/json', **(headers or {})}
    if token:
        h['Authorization'] = f'Bearer {token}'
    req = urllib.request.Request(url, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read()
            if not body:
                return r.status, None
            try:
                return r.status, json.loads(body)
            except json.JSONDecodeError:
                # some endpoints (POST /uploads) answer with plain text unless JSON is negotiated
                return r.status, {'_text': body.decode(errors='replace')}
    except urllib.error.HTTPError as e:
        if gateway_ok and e.code in (502, 503, 504):
            # Seen on central NOMAD for large file updates: the gateway times out, and the server may or may
            # not have received the files. The caller checks whether processing starts and re-sends if not.
            print(f'  gateway returned HTTP {e.code}; checking whether the server received the files')
            return e.code, None
        if (method == 'GET' or gateway_ok) and e.code in (429, 500) or method == 'GET' and e.code in (502, 503, 504):
            # overloaded server (seen 2026-12-10: search 429 and ConnectTimeout behind HTTP 500, gateway timeouts):
            # reads and file PUTs (gateway_ok) are safe to repeat
            raise ConnectionError(f'HTTP {e.code} on {method} {path}') from e
        if e.code == 413:
            sys.exit(f'HTTP 413 on {method} {path}: the server refused a request this large. Use a smaller --max-mb, '
                     'or send only new or changed files (the builder\'s outgoing folder).')
        body = e.read().decode(errors='replace')
        try:
            detail = json.loads(body).get('detail', body)
        except Exception:
            detail = body
        sys.exit(f'HTTP {e.code} on {method} {path}: {str(detail)[:500]}')
    except http.client.IncompleteRead as e:
        raise ConnectionError(f'connection dropped while reading {method} {path}') from e
    except urllib.error.URLError as e:
        # name lookups and resets fail intermittently: let request() retry what is safe to repeat
        raise ConnectionError(f'Cannot reach {base_url()}: {e.reason}') from e


def get_token():
    tok = os.environ.get('NOMAD_TOKEN')
    if tok:
        return tok
    user, pw = os.environ.get('NOMAD_USERNAME'), os.environ.get('NOMAD_PASSWORD')
    if not (user and pw):
        sys.exit('No credentials: set NOMAD_TOKEN (or NOMAD_USERNAME and NOMAD_PASSWORD) in .env')
    form = urllib.parse.urlencode({'grant_type': 'password', 'username': user, 'password': pw}).encode()
    _, d = request('POST', '/auth/token', data=form,
                   headers={'Content-Type': 'application/x-www-form-urlencoded'})
    return d['access_token']


def find_group(name, token):
    """ID of the NOMAD user group with exactly this name; stops if there is none or more than one."""
    _, d = request('GET', '/groups', token, query={'search_terms': name})
    found = [g for g in d.get('data', []) if g.get('group_name') == name]
    if len(found) != 1:
        sys.exit(f'{len(found)} user groups named {name!r} on this server; expected exactly one')
    return found[0]['group_id']


def share(upload_id, group, role, token):
    """Add a user group to an upload as reviewers (read-only) or coauthors (can edit)."""
    gid = find_group(group, token)
    field = f'{role}_groups'
    body = json.dumps({'metadata': {field: {'add': [gid]}}}).encode()
    request('POST', f'/uploads/{upload_id}/edit', token, data=body, headers={'Content-Type': 'application/json'})
    _, d = request('GET', f'/uploads/{upload_id}', token)
    if gid not in (d['data'].get(field) or []):
        sys.exit(f'sharing failed: group {group!r} is not among the {role}s of {upload_id}')
    print(f'shared {upload_id} with group {group!r} ({gid}) as {role}s')


def multipart(field, filename, payload):
    boundary = uuid.uuid4().hex
    head = (f'--{boundary}\r\nContent-Disposition: form-data; name="{field}"; filename="{filename}"\r\n'
            'Content-Type: application/zip\r\n\r\n').encode()
    return head + payload + f'\r\n--{boundary}--\r\n'.encode(), f'multipart/form-data; boundary={boundary}'


# ---------------------------------------------------------------- helpers
# Copies made by file-sync services (iCloud, Dropbox, OneDrive) when a folder is rewritten quickly:
# 'name 2.dat', 'name (1).dat', 'name (conflicted copy).dat'. They would become extra entries.
SYNC_COPY = re.compile(r'( \d+| \(\d+\)|conflicted copy)(\.[^/]*)?$')


def put_file(upload_id, f: Path, folder, token):
    """Send one file into `folder` of an existing upload (it replaces a file of the same name)."""
    boundary = uuid.uuid4().hex
    body = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{f.name}"\r\n'
            'Content-Type: application/octet-stream\r\n\r\n').encode() + f.read_bytes() + f'\r\n--{boundary}--\r\n'.encode()
    request('PUT', f'/uploads/{upload_id}/raw/{folder}', token, data=body,
            headers={'Content-Type': f'multipart/form-data; boundary={boundary}'},
            query={'wait_for_processing': 'false'}, timeout=300, idempotent=True)


def zip_dir(src: Path) -> bytes:
    copies = [p for p in src.rglob('*') if p.is_file() and SYNC_COPY.search(p.name)]
    if copies:
        sys.exit(f'refusing to upload: {len(copies)} file-sync duplicate(s) such as {copies[0].relative_to(src)}. '
                 'Rebuild the folder (the PRG builder removes them) or delete them, then retry.')
    buf = io.BytesIO()
    n = 0
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
        for p in sorted(src.rglob('*')):
            if p.is_file() and p.name != '.DS_Store' and '__pycache__' not in p.parts:
                z.write(p, p.relative_to(src).as_posix())
                n += 1
    print(f'zipped {n} files from {src} ({buf.tell() / 1e6:.1f} MB)')
    return buf.getvalue()


# PRG folder order: entries are processed after what they refer to.
ORDER = ['README.md', 'schema', 'inventory', 'protocols', 'samples', 'runs', 'instrument_data', 'measurements',
         'analysis', 'samplesets', 'campaign']


def zip_batches(src: Path, max_mb: float):
    """The folder as one or more zips of at most `max_mb` (compressed), in dependency order."""
    files = [p for p in sorted(src.rglob('*')) if p.is_file() and p.name != '.DS_Store' and '__pycache__' not in p.parts]
    if any(SYNC_COPY.search(p.name) for p in files):
        return [zip_dir(src)]          # zip_dir refuses and explains

    def rank(p):
        top = p.relative_to(src).parts[0]
        return ORDER.index(top) if top in ORDER else len(ORDER)
    files.sort(key=lambda p: (rank(p), p.relative_to(src).as_posix()))
    sizes = {p: len(zlib.compress(p.read_bytes(), 6)) for p in files}
    big = [p for p in files if sizes[p] > max_mb * 1e6]
    if big:
        sys.exit(f'refusing to upload: {len(big)} file(s) exceed {max_mb:g} MB even compressed, and the server refuses '
                 f'requests that large (central NOMAD, 2026-12-10: under 1 MB), e.g. {big[0].relative_to(src)}. Keep such '
                 'files on group storage with path and checksum (docs/rules/FORMATS.md, large files), then retry.')
    out, buf, z, n = [], None, None, 0
    for p in files:
        if z is None:
            buf, n = io.BytesIO(), 0
            z = zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED)
        size = sizes[p]
        if n and buf.tell() + size > max_mb * 1e6:
            z.close()
            out.append((buf.getvalue(), n))
            buf, n = io.BytesIO(), 0
            z = zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED)
        z.write(p, p.relative_to(src).as_posix())
        n += 1
    z.close()
    out.append((buf.getvalue(), n))
    print(f'zipped {len(files)} files from {src}: {len(out)} request(s) of at most {max_mb:g} MB')
    return [b for b, _ in out]


def send_batch(upload_id, body, token):
    """PUT one zip into an unpublished upload and wait until NOMAD has processed it."""
    _, d = request('GET', f'/uploads/{upload_id}', token)
    before = d['data'].get('complete_time')
    data, ctype = multipart('file', 'batch.zip', body)
    for attempt in range(3):
        code, _ = request('PUT', f'/uploads/{upload_id}/raw/', token, data=data, headers={'Content-Type': ctype},
                          query={'wait_for_processing': 'false'}, timeout=600, idempotent=True)
        if code not in (502, 503, 504) or started(upload_id, token, before):
            break
        # A gateway timeout does not tell whether the server received the files: if processing has not
        # started after 10 minutes, they were lost. Re-sending is harmless.
        print(f'  processing did not start: the files were not received; re-sending ({attempt + 2}/3)')
    else:
        sys.exit('the server did not receive the files after 3 attempts; try again later')
    time.sleep(10)
    u = wait(upload_id, token, every=20, limit=4 * 3600)
    if u.get('complete_time') == before:
        sys.exit('processing did not run: the upload still shows its previous state; nothing was added')
    return u


def started(upload_id, token, before, limit=600):
    """After a gateway timeout: True once processing runs or has completed since `before`."""
    t0 = time.time()
    while time.time() - t0 < limit:
        _, d = request('GET', f'/uploads/{upload_id}', token)
        u = d['data']
        if u.get('process_running') or u.get('complete_time') != before:
            return True
        time.sleep(15)
    return False


def wait(upload_id, token, every=5, limit=1800):
    t0 = time.time()
    while True:
        _, d = request('GET', f'/uploads/{upload_id}', token)
        u = d['data']
        if not u.get('process_running'):
            return u
        if time.time() - t0 > limit:
            print('still processing after time limit; check status later')
            return u
        print(f"  processing… {u.get('last_status_message') or u.get('current_process') or ''}")
        time.sleep(every)


def upload_version(src: Path):
    """Report the upload version a project folder or batch carries (campaign entry, core v0.9), and warn
    when a project batch carries none: each add should come with a new version (tools/new_version.py)."""
    entries = list(src.rglob('*.archive.yaml'))
    if not any('../uploads/' in f.read_text() for f in entries):
        return                                   # not a project on the shared schema upload
    for f in entries:
        text = f.read_text()
        if '#PRGCampaign' in text:
            v = re.search(r'^  upload_version: (\d+)$', text, re.M)
            s = re.search(r'^  schema_version: (\S+)$', text, re.M)
            if v:
                print(f'upload version {v.group(1)}, core {s.group(1) if s else "?"} ({f.relative_to(src)})')
                return
    print('WARNING: this batch carries no new upload version (no campaign entry with upload_version); '
          'record one with tools/new_version.py, rebuild and send the campaign entry too')


def list_entries(upload_id, token):
    out, after = [], None
    while True:
        _, d = request('GET', f'/uploads/{upload_id}/entries', token,
                       query={'page_size': 100, 'page_after_value': after})
        out += d.get('data', [])
        after = (d.get('pagination') or {}).get('next_page_after_value')
        if not after:
            return out


def summarize(upload, entries, report=None):
    print(f"\nupload  {upload['upload_id']}  '{upload.get('upload_name')}'")
    print(f"status  {upload.get('process_status')} | published={upload.get('published')} | "
          f"entries={len(entries)} | {upload.get('last_status_message') or ''}")
    by = {}
    for e in entries:
        by[e.get('process_status')] = by.get(e.get('process_status'), 0) + 1
    print('entry status counts:', by)
    bad = [e for e in entries if e.get('errors') or e.get('process_status') != 'SUCCESS']
    warn = [e for e in entries if e.get('warnings')]
    print(f'entries with errors/failures: {len(bad)}; with warnings: {len(warn)}')
    for e in bad[:30]:
        print(f"  ✗ {e['mainfile']} [{e.get('parser_name')}] {e.get('process_status')}: {'; '.join(e.get('errors') or [])[:300]}")
    for e in warn[:15]:
        print(f"  ! {e['mainfile']}: {'; '.join(e.get('warnings') or [])[:200]}")
    print('open in GUI:', gui_url(upload['upload_id']))
    for e in entries:   # the workflow graph of the whole study is on the campaign entry's page
        if e.get('mainfile', '').startswith('campaign/') and e.get('entry_id'):
            print('campaign (workflow graph):', gui_url(upload['upload_id'], e['entry_id']))
    if report:
        Path(report).write_text(json.dumps({'upload': upload, 'entries': entries}, indent=1, default=str))
        print('report written to', report)


# ---------------------------------------------------------------- commands
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('info')
    sub.add_parser('whoami')
    p = sub.add_parser('upload')
    p.add_argument('directory')
    p.add_argument('--name', required=True)
    p.add_argument('--group', help='user group to share with as reviewers (default: $NOMAD_GROUP)')
    p.add_argument('--report')
    p.add_argument('--no-wait', action='store_true')
    p.add_argument('--max-mb', type=float, default=0.9)
    p = sub.add_parser('share')
    p.add_argument('upload_id')
    p.add_argument('--group', required=True)
    p.add_argument('--role', choices=['reviewer', 'coauthor'], default='reviewer')
    p = sub.add_parser('status')
    p.add_argument('upload_id')
    p = sub.add_parser('entries')
    p.add_argument('upload_id')
    p.add_argument('--report')
    p = sub.add_parser('reprocess')
    p.add_argument('upload_id')
    p.add_argument('--report')
    p = sub.add_parser('add')
    p.add_argument('upload_id')
    p.add_argument('directory')
    p.add_argument('--report')
    p.add_argument('--max-mb', type=float, default=0.9)
    p = sub.add_parser('replace')
    p.add_argument('upload_id')
    p.add_argument('file')
    p.add_argument('--root', required=True)
    p = sub.add_parser('remove')
    p.add_argument('upload_id')
    p.add_argument('paths', nargs='+')
    p.add_argument('--retire-schema', action='store_true',
                   help='allow schema/<file>.archive.yaml: a schema copy no entry uses any more (rule G10 conversion)')
    p = sub.add_parser('metadata')
    p.add_argument('upload_id')
    p.add_argument('--name')
    p.add_argument('--description')
    p.add_argument('--reference', action='append')
    p.add_argument('--dataset')
    p = sub.add_parser('doi')
    p.add_argument('dataset')
    p = sub.add_parser('delete')
    p.add_argument('upload_id')
    p.add_argument('--yes', action='store_true')
    a = ap.parse_args()

    envf = load_env()
    print(f'API: {base_url()}' + (f'  (config: {envf})' if envf else ''))

    if a.cmd == 'info':
        _, d = request('GET', '/info')
        print(f"NOMAD {d.get('version')} | deployment {d.get('deployment')} | oasis={d.get('oasis')}")
        return
    token = get_token()
    if a.cmd == 'whoami':
        _, d = request('GET', '/users/me', token)
        print(f"authenticated as {d.get('name') or d.get('username')} (user_id {d.get('user_id')})")
    elif a.cmd == 'upload':
        src = Path(a.directory).resolve()
        if not src.is_dir():
            sys.exit(f'not a directory: {src}')
        upload_version(src)
        batches = zip_batches(src, a.max_mb)
        body, ctype = multipart('file', 'upload.zip', batches[0])
        _, d = request('POST', '/uploads', token, data=body, headers={'Content-Type': ctype},
                       query={'upload_name': a.name, 'file_name': 'upload.zip'})
        uid = d['upload_id']
        print(f'created upload {uid} (unpublished)')
        if len(batches) > 1:
            wait(uid, token)
            for k, b in enumerate(batches[1:], 2):
                print(f'request {k}/{len(batches)}')
                send_batch(uid, b, token)
        group = a.group or os.environ.get('NOMAD_GROUP')
        if a.no_wait and not group:
            print('open in GUI:', gui_url(uid))
            return
        u = wait(uid, token)  # NOMAD refuses to edit an upload while it is processing
        if group:
            share(uid, group, 'reviewer', token)
        if a.no_wait:
            print('open in GUI:', gui_url(uid))
            return
        summarize(u, list_entries(uid, token), a.report)
    elif a.cmd == 'share':
        share(a.upload_id, a.group, a.role, token)
    elif a.cmd == 'status':
        _, d = request('GET', f'/uploads/{a.upload_id}', token)
        u = d['data']
        print(json.dumps({k: u.get(k) for k in ['upload_name', 'process_status', 'process_running',
                                                 'last_status_message', 'published', 'errors']}, indent=1))
    elif a.cmd == 'entries':
        _, d = request('GET', f'/uploads/{a.upload_id}', token)
        summarize(d['data'], list_entries(a.upload_id, token), a.report)
    elif a.cmd == 'reprocess':
        request('POST', f'/uploads/{a.upload_id}/action/process', token, timeout=120)
        print('reprocessing', a.upload_id)
        u = wait(a.upload_id, token, every=15)
        summarize(u, list_entries(a.upload_id, token), a.report)
    elif a.cmd == 'add':
        src = Path(a.directory).resolve()
        if not src.is_dir():
            sys.exit(f'not a directory: {src}')
        _, d = request('GET', f'/uploads/{a.upload_id}', token)
        if d['data'].get('published'):
            sys.exit('upload is published; published uploads cannot be changed')
        if d['data'].get('process_running'):
            sys.exit('upload is still processing; try again when it has finished')
        print(f"adding to {a.upload_id} '{d['data'].get('upload_name')}'")
        upload_version(src)
        # Zips are unpacked at the upload root and processed together (single-file PUTs sent back-to-back
        # fail with "blocked by another process"). Re-sending the same files is harmless, so a PUT is
        # retried if the connection drops. Folders over --max-mb go in several requests, in dependency order.
        batches = zip_batches(src, a.max_mb)
        for k, b in enumerate(batches, 1):
            if len(batches) > 1:
                print(f'request {k}/{len(batches)}')
            u = send_batch(a.upload_id, b, token)
        summarize(u, list_entries(a.upload_id, token), a.report)
    elif a.cmd == 'replace':
        root, f = Path(a.root).resolve(), Path(a.file).resolve()
        rel = f.relative_to(root).as_posix()
        folder = rel.rsplit('/', 1)[0] if '/' in rel else ''
        put_file(a.upload_id, f, folder, token)
        print('replaced', rel)
        time.sleep(5)
        u = wait(a.upload_id, token, every=10)
        summarize(u, list_entries(a.upload_id, token))
    elif a.cmd == 'remove':
        _, d = request('GET', f'/uploads/{a.upload_id}', token)
        if d['data'].get('published'):
            sys.exit('upload is published; published uploads cannot be changed')
        for path in a.paths:
            schema_copy = re.fullmatch(r'schema/[^/]+\.archive\.yaml', path)
            if a.retire_schema and not schema_copy:
                sys.exit(f'--retire-schema only removes schema/<file>.archive.yaml, not {path}')
            if path.endswith(('.archive.yaml', '.archive.json', '.nxs')) and not (a.retire_schema and schema_copy):
                sys.exit(f'refusing to remove {path}: it is an entry file (its entry ID would be lost)')
        for path in a.paths:
            wait(a.upload_id, token, every=10)
            request('DELETE', f'/uploads/{a.upload_id}/raw/{urllib.parse.quote(path)}', token, timeout=300)
            print('removed', path)
        time.sleep(5)
        u = wait(a.upload_id, token, every=15)
        summarize(u, list_entries(a.upload_id, token))
    elif a.cmd == 'metadata':
        _, d = request('GET', f'/uploads/{a.upload_id}', token)
        if d['data'].get('published') and (a.name or a.description or a.reference):
            sys.exit('upload is published: only --dataset can still be changed')
        meta = {}
        if a.name:
            meta['upload_name'] = a.name
        if a.description:
            meta['description'] = a.description
        if a.reference:
            meta['references'] = {'set': a.reference}
        if a.dataset:
            _, me = request('GET', '/users/me', token)
            _, ds = request('GET', '/datasets', token, query={'dataset_name': a.dataset, 'user_id': me['user_id']})
            found = [x for x in ds.get('data', []) if x.get('dataset_name') == a.dataset]
            if found:
                did = found[0]['dataset_id']
            else:
                _, made = request('POST', '/datasets', token, headers={'Content-Type': 'application/json'},
                                  data=json.dumps({'dataset_name': a.dataset, 'dataset_type': 'owned'}).encode())
                did = made['dataset_id']
                print('created dataset', a.dataset, did)
            meta['datasets'] = {'add': [did]}
        if not meta:
            sys.exit('nothing to set: give --name, --description, --reference or --dataset')
        body = json.dumps({'metadata': meta}).encode()
        request('POST', f'/uploads/{a.upload_id}/edit', token, data=body, headers={'Content-Type': 'application/json'})
        _, d = request('GET', f'/uploads/{a.upload_id}', token)
        info = {k: d['data'].get(k) for k in ['upload_name', 'description', 'license', 'embargo_length', 'published']}
        # references and datasets are stored on the entries, not on the upload
        _, q = request('POST', '/entries/query', token, headers={'Content-Type': 'application/json'},
                       data=json.dumps({'owner': 'visible', 'query': {'upload_id': a.upload_id},
                                        'pagination': {'page_size': 1},
                                        'required': {'include': ['references', 'datasets']}}).encode())
        first = (q.get('data') or [{}])[0]
        info['references (entries)'] = first.get('references')
        info['datasets (entries)'] = [x.get('dataset_name') if isinstance(x, dict) else x for x in first.get('datasets') or []]
        print(json.dumps(info, indent=1))
    elif a.cmd == 'doi':
        _, me = request('GET', '/users/me', token)
        _, ds = request('GET', '/datasets', token, query={'dataset_name': a.dataset, 'user_id': me['user_id']})
        found = [x for x in ds.get('data', []) if x.get('dataset_name') == a.dataset]
        if not found:
            sys.exit(f'no dataset of yours named {a.dataset!r}')
        if found[0].get('doi'):
            sys.exit(f"dataset already has DOI {found[0]['doi']}")
        _, d = request('POST', f"/datasets/{found[0]['dataset_id']}/action/doi", token)
        print('DOI:', (d or {}).get('data', {}).get('doi') or d)
    elif a.cmd == 'delete':
        if not a.yes:
            sys.exit('refusing to delete without --yes')
        request('DELETE', f'/uploads/{a.upload_id}', token)
        print('deletion requested for', a.upload_id)


if __name__ == '__main__':
    main()
