"""Build the folder of the shared PRG schema upload (schema/shared_upload.yaml).

The folder holds README.md and schema/<file> for every file listed in schema/shared_upload.yaml.
Project schemas point at the core with ../upload/raw/schema/...; in the shared upload that path
would resolve in the *entry's* upload, so it is rewritten to ../uploads/<upload_id>/raw/schema/...
(found in the 2026-12-09 test). Before the upload exists (no upload_id yet), only the core and the
README are written: create the upload from that, set upload_id, then build again and `add`.

Usage:
    python tools/schema_upload.py <output dir>
"""

import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prg_eln.builder import REPO, SHARED, UploadBuilder  # noqa: E402

README = """# PRG ELN schema (Pozzo Research Group, University of Washington)

The shared schema of the group's electronic lab notebook on NOMAD (`schema/prg_eln.archive.yaml`).
Entries in every project's upload refer to these definitions, so the same field has the same meaning
and the same search key in every project. Project variables and results are parameters named from
general terms (schema/parameters.yaml in the repository).

Source, rules and change history: https://github.com/LiloUW/PRG-NOMAD-ELN-Generic (schema/).
Changes are additive: fields are added, never renamed or removed.
"""


def main(out):
    reg = yaml.safe_load(SHARED.read_text()) or {}
    uid = reg.get('upload_id')
    B = UploadBuilder(out)            # stages into a private folder and syncs (iCloud-safe)
    for f in (B.out / 'schema').iterdir():
        f.unlink()                    # the builder pre-copies the core; this tool decides
    (B.out / 'README.md').write_text(README)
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
