"""Build the folder of the shared PRG schema upload (schema/shared_upload.yaml).

The folder holds README.md and schema/<file> for every file listed in schema/shared_upload.yaml.
Project schemas point at the core with ../upload/raw/schema/...; in the shared upload that path
would resolve in the *entry's* upload, so it is rewritten to ../uploads/<upload_id>/raw/schema/...
(found in the 2026-12-09 test). Before the upload exists (no upload_id yet), only the core and the
README are written: create the upload from that, set upload_id, then build again and `add`.

Running it releases the core's current version (schema/shared_upload.yaml, `version`): its SHA-256 is
recorded under `released`, and from then on a changed core needs a new version. Run it only to update
the schema upload; local checks of a draft core need only tools/validate_upload.py.

Usage:
    python tools/schema_upload.py <output dir>
"""

import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prg_eln.builder import REPO, SHARED, UploadBuilder, core_version  # noqa: E402

README = """# PRG ELN schema (Pozzo Research Group, University of Washington)

The shared schema of the group's electronic lab notebook on NOMAD (`schema/prg_eln.archive.yaml`).
Entries in every project's upload refer to these definitions, so the same field has the same meaning
and the same search key in every project. Project variables and results are parameters named from
general terms (schema/parameters.yaml in the repository).

Source, rules and change history: https://github.com/pozzo-research-group/PRG-NOMAD-ELN-Generic (schema/).
Changes are additive: fields are added, never renamed or removed.

**Version {version}** of the core (SHA-256 of `schema/prg_eln.archive.yaml`: `{sha}`). Every project
upload names the core version it was built with in its campaign entry (`schema_version`); earlier
versions are in the repository's history (schema/shared_upload.yaml lists their checksums).
"""


def main(out):
    reg = yaml.safe_load(SHARED.read_text()) or {}
    uid = reg.get('upload_id')
    version, sha = core_version()          # fails if a released version's file changed
    if (reg.get('released') or {}).get(version) != sha:
        # Record the release in schema/shared_upload.yaml (a line under `released:`), keeping its comments.
        text = SHARED.read_text()
        if 'released:' not in text:
            raise ValueError(f'{SHARED}: no `released:` map')
        lines = text.splitlines(keepends=True)
        i = next(n for n, line in enumerate(lines) if line.startswith('released:'))
        j = i + 1
        while j < len(lines) and lines[j].startswith('  '):
            j += 1
        lines.insert(j, f'  {version}: {sha}\n')
        SHARED.write_text(''.join(lines))
        print(f'released core {version} (recorded in {SHARED.name}; commit it)')
    B = UploadBuilder(out)            # stages into a private folder and syncs (iCloud-safe)
    for f in (B.out / 'schema').iterdir():
        f.unlink()                    # the builder pre-copies the core; this tool decides
    (B.out / 'README.md').write_text(README.format(version=version, sha=sha))
    written = []
    for name, src in (reg.get('files') or {}).items():
        text = (REPO / src).read_text()
        refers = any('../upload/raw/schema/' in line.split('#', 1)[0] for line in text.splitlines())   # comments do not count
        if refers and not uid:
            print(f'skipped {name}: it refers to the core, which needs the upload ID (create the upload first)')
            continue
        if uid:
            text = text.replace('../upload/raw/schema/', f'../uploads/{uid}/raw/schema/')
        (B.out / 'schema' / name).write_text(text)
        written.append(name)
    B.finish()
    print(f'schema files: {", ".join(written)}' + ('' if uid else ' (no upload_id yet)'))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
