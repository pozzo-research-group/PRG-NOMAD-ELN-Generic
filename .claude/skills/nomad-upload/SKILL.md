---
name: nomad-upload
description: Validate and upload a PRG ELN data folder (NOMAD .archive.yaml entries + PRG schema + raw files) to NOMAD — central NOMAD or a NOMAD Oasis — under the user's account, then report processing results per entry. Use when the user asks to upload, push, test or check ELN data in NOMAD, create a NOMAD upload/project, check an upload's processing errors, or delete a test upload.
---

# nomad-upload

Creates or updates **unpublished** NOMAD uploads from folders in the PRG layout (requirements: `CLAUDE.md`) and reports how every entry processed. Current uploads and IDs: `docs/dev/STATUS.md` (update it when uploads change).

## Rules

- **Never publish** (the client has no publish command; do not use the API or GUI either).
- **Credentials** are in the git-ignored `.env` (`NOMAD_URL`, `NOMAD_TOKEN`). Never print, echo or `cat` it, or put secrets on the command line. Missing: ask the user to create it from `.env.example`.
- **Say which server** (`NOMAD_URL`) before uploading.
- **Delete only on explicit request**, and only unpublished uploads.
- **Living uploads:** one per campaign, created once, then updated with `add`, each update a new version (`tools/new_version.py`; the client warns when a batch carries none); never deleted and re-created (entry IDs and links would break). No TEST uploads: central NOMAD allows 10 unpublished uploads per user; validate locally, then create the living upload.

## Commands

From the repository root (`C=.claude/skills/nomad-upload/scripts/nomad_client.py`; standard library only):

```bash
python3 $C info                                   # server and version (tested on 2.0.2; tell the user if different)
python3 $C whoami
python tools/prg_batch.py build <workbook.xlsx>   # workbook route: writes upload/ and outgoing/<date-time>/
python tools/validate_upload.py <dir> <tmp>       # lint 0, processing 0 errors (offline-only errors are fine)
python3 $C upload <dir> --name "PRG <CODE>: <title>" --report nomad_reports/<x>.json   # once; shared with $NOMAD_GROUP (or --group) as reviewers
python tools/new_version.py <versions.yaml> "<changes>"   # before each add or reprocess; rebuild after it
python3 $C add <upload_id> <batch-dir> --report nomad_reports/<x>.json           # new/changed files, same relative paths
python3 $C status <upload_id>
python3 $C entries <upload_id> --report <file>
python3 $C reprocess <upload_id>                  # token needs uploads:process
python3 $C replace <upload_id> <file> --root <dir>
python3 $C remove <upload_id> <path>...          # non-entry files (e.g. one that may not be shared)
python3 $C metadata <upload_id> --name "..." --description "..." --reference <url> ... --dataset "<name>"
python3 $C doi "<dataset name>"                  # after the user has published
python3 $C share <upload_id> --group "Pozzo Research Group" [--role coauthor]   # default: reviewers (read-only)
python3 $C delete <upload_id> --yes               # only when asked
```

Send only new or changed files with `add` (diff a rebuild against the previous one); afterwards confirm one changed value through the API, and that entry IDs did not change (compare with the report in `nomad_reports/`). Validation needs `nomad-lab` and `pynxtools` at the server's version (STATUS, Environment); if unavailable, say so and rely on the server's report. Workbook build problems: explain them; do not edit the user's workbook without asking.

**Report:** upload ID, link `https://nomad-lab.eu/projects/<upload_id>`, the campaign entry link (workflow graph), counts by status, and every entry with errors or warnings. Entries: one per `.archive.yaml` plus one per `.nxs`.

**Preparing publication** (the user publishes in the GUI; order and per-project state in STATUS): validation passes; every file may be shared under CC BY 4.0 (journal PDFs and ESI cited by DOI); every file in `external_files.csv` has a public copy named in the README; the README says how to cite; `metadata` sets a final name, a short description, paper, data and code DOIs as references, and one dataset with all entries, plus the schema upload as a reference. Tie the project to its schema: its campaign's `schema_version` equals the version on the schema upload (`schema/shared_upload.yaml`), and the schema upload is published with or before it. Publishing freezes the upload; later work goes into a new one. `doi` registers a NOMAD DOI for datasets without one elsewhere.

## Server behaviour (NOMAD 2.0.2)

- **Size:** central NOMAD refuses requests near 1 MB (HTTP 413; 2026-12-10, down from several MB); the client sends at most `--max-mb` (default 0.9) per request, in dependency order, and refuses up front a single file over that limit. Such files stay on group storage with a checksum manifest (FORMATS, large files). Thousands of entries take an hour or more: run in the background (`--no-wait`).
- **504 on `add`:** the files may or may not have arrived; the client waits for processing to start, re-sends (3 attempts) and fails if the upload is unchanged.
- **Busy upload:** a second `add` during processing is refused; send many files as one `add`.
- **Dropped connections:** GETs and idempotent PUTs are retried. HTTP 429: wait.
- **`NotUniqueError … package_definition`** on one entry is transient: `replace` or `reprocess`.
- **File-sync duplicates** (`name 2.ext`) become extra entries; client and validator refuse them.
- **Unknown fields** are dropped without an error; the validator reports them.
- **GUI "No definition for property data/figures":** a section lacks `PlotSection` in `base_sections`. **"Many aux files in its directory":** over ~100 entry files in a folder. **"No metadata returned for entry":** usually not signed in (uploads are private).
- **Offline validation** cannot resolve two-level references or create tabular-parser entries (reported as offline-only); `SyntaxWarning: … not derived from its definition` is harmless.
- **Tabular parser:** values in template units; `str` instead of `Enum`; creates extra entries `<label>_<n>.<Section>.archive.yaml`.
