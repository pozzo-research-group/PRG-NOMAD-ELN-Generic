---
name: nomad-upload
description: Validate and upload a PRG ELN data folder (NOMAD .archive.yaml entries + PRG schema + raw files) to NOMAD — central NOMAD or a NOMAD Oasis — under the user's account, then report processing results per entry. Use when the user asks to upload, push, test or check ELN data in NOMAD, create a NOMAD upload/project, check an upload's processing errors, or delete a test upload.
---

# nomad-upload

Creates or updates **unpublished** NOMAD uploads from folders in the PRG layout and reports how every entry processed. What a conforming folder looks like: `CLAUDE.md` at the repository root. Current uploads and IDs: `docs/dev/STATUS.md` (update it when uploads change).

## Rules

- **Never publish** (the client has no publish command; don't use the API or GUI either).
- **Credentials** live in the git-ignored `.env` (`NOMAD_URL`, `NOMAD_TOKEN`). Never print, echo or `cat` it, or pass secrets on the command line. If it is missing, ask the user to create it from `.env.example`.
- **Say which server** (`NOMAD_URL`: central NOMAD or an Oasis) before uploading.
- **Delete only on explicit request**, and only unpublished uploads.
- **Living uploads:** one per campaign, created once, then updated with `add`. Never delete and re-create one (entry IDs and links break). Trials go into uploads named TEST.
- **Standard formats first:** measurements need their standard file (NXcanSAS, NXoptical_spectroscopy, …; `docs/rules/FORMATS.md`); the validator flags missing ones.

## Commands

Run from the repository root (`C=.claude/skills/nomad-upload/scripts/nomad_client.py`; standard library only):

```bash
python3 $C info                                   # server and version (schema tested on 2.0.2; tell the user if different)
python3 $C whoami
python tools/prg_batch.py build <workbook.xlsx>   # workbook route: writes upload/ and outgoing/<date-time>/
python tools/validate_upload.py <dir> <tmp>       # lint 0 problems, processing 0 errors (offline-only errors are fine)
python3 $C upload <dir> --name "<CODE>: <title>" --report nomad_reports/<x>.json   # first time; shared with $NOMAD_GROUP (or --group) as reviewers; note the upload ID in the README
python3 $C add <upload_id> <batch-dir> --report nomad_reports/<x>.json           # new/changed files, same relative paths
python3 $C status <upload_id>
python3 $C entries <upload_id> --report <file>
python3 $C reprocess <upload_id>                  # token needs uploads:process
python3 $C replace <upload_id> <file> --root <dir>
python3 $C remove <upload_id> <path>...          # delete non-entry files (e.g. a file that may not be shared)
python3 $C metadata <upload_id> --name "..." --description "..." --reference <url> ... --dataset "<name>"   # before publishing
python3 $C doi "<dataset name>"                  # after the user has published; the dataset is then frozen
python3 $C share <upload_id> --group "Pozzo Research Group" [--role coauthor]   # group access (default: reviewers, read-only)
python3 $C delete <upload_id> --yes               # only when asked
```

**Preparing publication** (the user publishes, in the GUI): the upload passes validation; every file may be shared under CC BY 4.0 (journal PDFs, including ESI, are cited by DOI, not uploaded); the project README says how to cite; `metadata` sets a final name (no "test"), a short description, the paper, dataset and code DOIs as references, and one dataset holding all entries. Publishing freezes the upload: later work goes into a new upload. After publishing, `doi` registers a NOMAD DOI for datasets that have none elsewhere.

Validation needs `nomad-lab` and `pynxtools` at the server's version (setup in `docs/dev/STATUS.md`). If it is not available, say so and rely on the server's report. If a workbook build reports problems, explain them to the user; do not edit their workbook without asking.

**Report:** upload ID, link `https://nomad-lab.eu/projects/<upload_id>`, the campaign entry link (where the workflow graph is), counts by status, and every entry with errors or warnings. Expect one entry per `.archive.yaml` plus one per `.nxs` (P3HT 85, SILICA 359, CDSE 2795).

## Server behaviour (NOMAD 2.0.1)

- **Large uploads:** thousands of entries take an hour or more to process; run them in the background (`--no-wait` is available).
- **504 Gateway Time-out on `add`:** the files may or may not have arrived. The client waits up to 10 minutes for processing to start, re-sends if it does not (3 attempts), and fails if the upload still shows its previous state. Afterwards, confirm one changed value through the API.
- **HTTP 413** (request too large): on 2026-12-09 central NOMAD refused 3.7 MB on both `upload` and `add` (6 MB had passed on 2026-12-08). The client therefore sends at most `--max-mb` (default 1) per request, in dependency order, waiting for processing between requests; a large first upload takes several minutes per MB. Lower `--max-mb` if 413 returns.
- **Busy uploads:** a second `add` during processing is refused; send many files as one `add` (one zip), not file by file.
- **Dropped connections:** the client retries GETs and idempotent PUTs.
- **`NotUniqueError … package_definition`** on one entry is a transient race; fix it with `replace` or `reprocess`.
- **File-sync duplicates** (`name 2.ext`, iCloud/Dropbox) become extra entries; the client and validator refuse them.
- **"No definition for property data/figures"** in the GUI means a schema section lacks `PlotSection` in its `base_sections` (only possible in a hand-written schema; the core has it).
- **"Many aux files in its directory"** means more than ~100 entry files in a folder.
- **Offline validation:** it cannot resolve two-level references or create tabular-parser entries (reported as offline-only). `SyntaxWarning: … not derived from its definition` is harmless.
- **Tabular parser:** values in template units; `str` instead of `Enum`; it creates extra entries named `<label>_<n>.<Section>.archive.yaml`.
