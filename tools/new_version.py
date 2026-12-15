"""Add a version to a project's upload (versions.yaml next to its README), before the build whose
files go to NOMAD with `nomad_client.py add`. One version per add or reprocess; the builder writes the
versions into the campaign entry, with the core schema version each was made with.

Usage:
    python tools/new_version.py <versions.yaml> "<what changed>"
"""

import datetime as dt
import subprocess
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prg_eln.builder import REPO, core_version, read_versions  # noqa: E402

HEADER = ('# Versions of this project\'s NOMAD upload, oldest first (docs/rules/README.md, G8).\n'
          '# Add one with tools/new_version.py before each add or reprocess; the builder copies them into\n'
          '# the campaign entry. schema: core version (schema/shared_upload.yaml); commit: this repository.\n')


def commit():
    """Short commit of this repository, '+changes' if its tracked files differ from it."""
    head = subprocess.run(['git', '-C', str(REPO), 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(['git', '-C', str(REPO), 'status', '--porcelain', '--untracked-files=no'],
                           capture_output=True, text=True).stdout.strip()
    return head + ('+changes' if dirty else '') if head else None


def main(path, changes):
    path = Path(path)
    versions = read_versions(path) if path.is_file() else []
    schema, _ = core_version()
    v = {'version': len(versions) + 1, 'date': dt.date.today().isoformat(), 'schema': schema}
    if commit():
        v['commit'] = commit()
    v['changes'] = changes
    versions.append(v)
    path.write_text(HEADER + yaml.safe_dump(versions, sort_keys=False, allow_unicode=True, width=100))
    print(f'{path}: version {v["version"]} ({v["date"]}, core {schema})')


if __name__ == '__main__':
    if len(sys.argv) != 3 or not sys.argv[2].strip():
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2].strip())
