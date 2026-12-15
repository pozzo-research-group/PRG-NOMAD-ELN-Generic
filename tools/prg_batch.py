#!/usr/bin/env python3
"""From a campaign workbook (spreadsheet) to NOMAD, without writing code.

    python tools/prg_batch.py template <PROJECT> <new-workbook.xlsx>
        Create an empty workbook for a registered project: all sheets, the project's design
        columns, and the campaign settings to fill in.

    python tools/prg_batch.py build <workbook.xlsx> [--changes "what changed"] [--upload-dir DIR] [--outgoing DIR]
        Check the workbook and write the NOMAD upload folder (default: <workbook folder>/upload).
        --changes records a new version of the upload (versions.yaml next to the workbook; the first
        build starts it): give it for every batch you send.
        Problems are listed by sheet and row; nothing is written until all are fixed.
        New or changed files are also copied to an "outgoing" folder (default:
        <workbook folder>/outgoing/<date-time>), ready to add to the campaign's living upload:

            python3 .claude/skills/nomad-upload/scripts/nomad_client.py add <upload_id> <outgoing folder>

        The first time, create the living upload from the whole folder instead:

            python3 .claude/skills/nomad-upload/scripts/nomad_client.py upload <upload folder> --name "..."

Workbook layout and examples: docs/SPREADSHEET.md.
"""

import argparse
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prg_eln import workbook as wbk  # noqa: E402
from prg_eln.batch import WorkbookError, _design_columns, build  # noqa: E402
from prg_eln.builder import REPO  # noqa: E402
import new_version  # noqa: E402
from prg_eln.ids import PROJECTS  # noqa: E402

CLIENT = '.claude/skills/nomad-upload/scripts/nomad_client.py'


def cmd_template(project, out):
    if project not in PROJECTS:
        sys.exit(f'project "{project}" is not registered in schema/projects.yaml (ask your PI to add it)')
    cfg = PROJECTS[project]
    # older projects: fields of the project schema; others: optional `columns` (parameter names [unit], rule G10)
    design = (list(_design_columns(REPO / cfg['schema'], cfg['sample_section'])) if cfg.get('sample_section')
              else list(cfg.get('columns', [])))
    design = [c for c in design if c not in wbk.COLUMNS['samples']]
    sheets = {name: (cols, []) for name, cols in wbk.COLUMNS.items()}
    sheets['campaign'] = (['field', 'value', 'help'],
                          [{'field': f, 'value': project if f == 'project' else '', 'help': h}
                           for f, h in wbk.CAMPAIGN_FIELDS])
    sheets['samples'] = (wbk.COLUMNS['samples'] + design + ['amount <chemical or stock> [unit]',
                                                           'alias <type>'] + wbk.SAMPLE_TAIL, [])
    p = wbk.write(out, sheets)
    print(f'wrote {p}')
    print('Rename the "amount <chemical or stock> [unit]" and "alias <type>" columns for your ingredients and '
          'old names (see docs/SPREADSHEET.md), or delete them.')


def cmd_build(workbook, upload_dir, outgoing, changes=None):
    wb = Path(workbook).resolve()
    base = wb if wb.is_dir() else wb.parent
    vfile = base / 'versions.yaml'
    before = vfile.read_text() if vfile.is_file() else None
    if changes or before is None:
        new_version.main(vfile, changes or 'First version')
    upload_dir = Path(upload_dir) if upload_dir else base / 'upload'
    stamp = dt.datetime.now().strftime('%Y%m%d-%H%M%S')
    outgoing = Path(outgoing) if outgoing else base / 'outgoing' / stamp
    first = not upload_dir.exists()
    try:
        r = build(wb, upload_dir, outgoing)
    except WorkbookError as e:
        if before is None:                 # leave versions.yaml as it was: the version was not built
            vfile.unlink(missing_ok=True)
        elif changes:
            vfile.write_text(before)
        print('The workbook has problems; nothing was written. Fix these and run again:\n')
        for line in str(e).splitlines():
            print('  -', line)
        sys.exit(1)
    print(f"\n{r['project']}: {r['samples']} samples, {r['runs']} runs, {r['measurements']} measurements, "
          f"{r['chemicals']} chemicals, {r['instruments']} instruments, {r['protocols']} protocols")
    for w in r['warnings']:
        print('  note:', w)
    if not r['written']:
        print('\nNothing changed since the last build; nothing to send.')
        return
    print(f"\n{len(r['written'])} new or changed files, copied to {outgoing}")
    if not changes and before is not None:
        print('  note: no --changes given, so this batch keeps the previous upload version; '
              'build again with --changes "what changed" to record a new one')
    if first:
        print('\nFirst build of this campaign. Create its living upload (once):')
        print(f'  python3 {CLIENT} upload "{upload_dir}" --name "<project>: <campaign title>"')
    else:
        print('\nAdd them to the campaign\'s living upload:')
        print(f'  python3 {CLIENT} add <upload_id> "{outgoing}"')
    if r['removed']:
        print(f"\nNote: {r['removed']} files were removed from the local folder (rows deleted or renamed). "
              'Adding does not delete them in NOMAD; ask your mentor if they should go.')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('template')
    p.add_argument('project')
    p.add_argument('out')
    p = sub.add_parser('build')
    p.add_argument('workbook')
    p.add_argument('--upload-dir')
    p.add_argument('--outgoing')
    p.add_argument('--changes', help='what changed: records a new version of the upload (versions.yaml)')
    a = ap.parse_args()
    if a.cmd == 'template':
        cmd_template(a.project, a.out)
    else:
        cmd_build(a.workbook, a.upload_dir, a.outgoing, a.changes)


if __name__ == '__main__':
    main()
