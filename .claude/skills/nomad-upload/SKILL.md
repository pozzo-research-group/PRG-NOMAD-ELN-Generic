---
name: nomad-upload
description: Validate and upload a PRG ELN data folder (NOMAD .archive.yaml entries + PRG schema + raw files) to NOMAD — central NOMAD or a NOMAD Oasis — under the user's account, then report processing results per entry. Use when the user asks to upload, push, test or check ELN data in NOMAD, create a NOMAD upload/project, check an upload's processing errors, or delete a test upload.
---

# nomad-upload

Uploads a folder that follows the PRG ELN layout to NOMAD as a **new, unpublished upload** ("project" in the NOMAD GUI) owned by the user, and reports how every entry processed. Works for any project: the folder holds the shared core schema plus the project's schema (see `examples/p3ht-sis-preview/upload/` and `examples/silica-solgel/upload/`, both written by the toolkit in `tools/prg_eln/`; how to add a project: `docs/NEW_PROJECT.md`).

## Resuming work

Read `docs/dev/STATUS.md` first. It lists the current test uploads (with IDs), what is verified and the next steps. Update it when uploads are created or deleted, or when findings change.

## Living uploads vs test uploads

- **A project's real data live in one upload per campaign** that grows over time. Create it once (`upload`), then add each batch with `add`. Never delete and re-create it: entry IDs change and links break. Publishing happens with the PI at paper time.
- **Test uploads** (name containing `TEST`) are for trying tools and schema changes; delete them when the user asks.

## From a campaign workbook (the usual case for students)

When the user has a campaign workbook (`docs/SPREADSHEET.md`), build first, then upload or add:
```bash
python tools/prg_batch.py build <workbook.xlsx>        # checks it; lists problems by sheet and row
```
It writes `<workbook folder>/upload/` and copies new or changed files to `<workbook folder>/outgoing/<date-time>/`, and prints the next command: `upload` the first time (then record the upload ID in the project README), afterwards `add <upload_id> <outgoing folder>`. If the build reports problems, show them to the user in plain words; do not edit their workbook without asking.

## Rules

- **Standard formats first** (docs/rules/FORMATS.md, rule G4): before uploading, check that measurements are also in the NOMAD-readable standard (NXcanSAS, NXoptical_spectroscopy, NXem, NXafm, NXraman, …). The validator flags scattering and spectroscopy measurements without their standard file; for other techniques, point the user to the formats page or NOMAD's NeXus data converter.

- **Never publish.** The script has no publish command; do not publish through the API or GUI either. Publishing is the user's decision in the NOMAD GUI.
- **Credentials stay out of the conversation and the repo.** They live in `.env` at the repository root, which is git-ignored. Never print, echo or `cat` it, and never pass secrets on the command line. If `.env` is missing, ask the user to create it from `.env.example`. Do not ask them to paste secrets into the chat.
- **Target the right server.** `NOMAD_URL` selects central NOMAD (default) or an Oasis. Say which one you are uploading to before you upload.
- **Delete only on request.** Delete an upload only when the user explicitly asks, and only unpublished test uploads.

## Workflow

Run commands from the repository root. The client uses only the Python standard library.

1. **Check the server and version**
   ```bash
   python3 .claude/skills/nomad-upload/scripts/nomad_client.py info
   ```
   Compare the version with the NOMAD version the schema was validated against (preview: 2.0.1). If they differ, tell the user before uploading.

2. **Confirm credentials**
   ```bash
   python3 .claude/skills/nomad-upload/scripts/nomad_client.py whoami
   ```

3. **Validate locally first (recommended)** when `nomad-lab` is available. This catches schema and reference errors before anything is sent:
   ```bash
   python tools/validate_upload.py <upload-dir> <tmp-out-dir>
   ```
   - **Lint** must report 0 problems: lab IDs follow the conventions, every reference points to a file in the folder, no `raw/` folder, no file-sync duplicates (`name 2.ext`), a project `README.md` at the root.
   - **Processing** must report 0 errors. "Offline-only" errors (a reference two levels deep, entry creation from a design table) are resolved on the server and do not block.
   - **Other files claimed by a parser** become extra entries on the server; expect none unless intended.
   - The folder must contain its schema files (`schema/prg_eln.archive.yaml` and the project's `schema/prg_<project>.archive.yaml`), because entries reference them as `../upload/raw/schema/<file>#Section`.
   If `nomad-lab` is not installed, set it up as described in `docs/dev/STATUS.md` → Environment: a virtualenv with `nomad-lab`, plus `libmagic`. Run it with `DYLD_FALLBACK_LIBRARY_PATH` pointing at libmagic if it comes from conda. If validation is not possible, say so and rely on the server's processing report.

4. **Upload and wait for processing**
   ```bash
   python3 .claude/skills/nomad-upload/scripts/nomad_client.py upload <upload-dir> \
       --name "<descriptive name, e.g. PRG ELN test – P3HT/SIS (date)>" --report <report.json>
   ```
   Keep the report file out of git (for example in `/tmp` or the git-ignored `nomad_reports/`). Large uploads (hundreds of entries) take more than 10 minutes to process; run the command in the background and wait for it to finish. The client refuses folders that contain file-sync duplicates.

5. **Report to the user:**
   - upload ID and GUI link
   - number of entries, and counts by status
   - every entry with errors or warnings, with the message
   - anything that differs from local validation

   Expected: one entry per `.archive.yaml` file (including the schema files) plus one per `.nxs` file; nothing else unless local validation listed it. P3HT: 85 entries; SILICA: 359.

6. **Add a batch to a living upload** (the files go in at the same relative paths; same-named files are replaced; processing runs once):
   ```bash
   python3 .claude/skills/nomad-upload/scripts/nomad_client.py add <upload_id> <batch-folder> --report <report.json>
   ```
   The batch folder holds only the new or changed files, laid out like the upload (e.g. `samples/…`, `measurements/…`, `instrument_data/…`).

7. **Follow-ups**
   ```bash
   python3 .claude/skills/nomad-upload/scripts/nomad_client.py status <upload_id>
   python3 .claude/skills/nomad-upload/scripts/nomad_client.py entries <upload_id> --report <file>
   python3 .claude/skills/nomad-upload/scripts/nomad_client.py reprocess <upload_id> --report <file>   # token needs uploads:process
   python3 .claude/skills/nomad-upload/scripts/nomad_client.py replace <upload_id> <file> --root <upload-dir>   # re-send one file
   python3 .claude/skills/nomad-upload/scripts/nomad_client.py delete <upload_id> --yes   # only when asked
   ```

## Credentials (`.env`, git-ignored)

```
NOMAD_URL=https://nomad-lab.eu/prod/v1/api/v1
NOMAD_TOKEN=nomad_pat_...            # preferred: personal access token
# NOMAD_USERNAME=...                 # fallback if no token
# NOMAD_PASSWORD=...
```

A personal access token needs the scopes `uploads:read`, `uploads:write`, `entries:read` and `users:read`, plus `uploads:process` for `reprocess`. Without that scope, use `replace` to re-send the affected file. For a local Oasis, set `NOMAD_URL` to its API, e.g. `http://localhost/nomad-oasis/api/v1`.

## Known NOMAD 2.0.1 behaviour (from the preview)

- References between entries use `../upload/archive/mainfile/<path>#data`. The raw form `../upload/raw/<path>#/data` parses, but the GUI cannot resolve it in reference fields and workflow links stay empty. Only the schema `m_def` uses the raw form. `validate_upload.py` maps the archive form back to raw for offline checks.
- Do not name an upload folder `raw/`: NOMAD's NeXus (H5Web) viewer strips a leading `raw/` and reports "File not found". Use e.g. `instrument_data/`.
- `.nxs` files (NeXus, e.g. NXcanSAS scattering curves) are parsed by NOMAD's NeXus parser (`pynxtools.nomad.parsers:nexus_parser`) into their own entries, so expect one extra entry per file. For local validation, install `pynxtools` at the server's version (`info` lists plugins; central uses 0.16.0).
- NOMAD's `Experiment` normalizer replaces a campaign's workflow tasks with bare references, so the graph shows unconnected boxes. Use an `Entity`-based campaign with an explicit `workflow2` in which every task lists its inputs and outputs.
- A `NotUniqueError … duplicate key … package_definition` failure on one entry is a transient server-side race when NOMAD stores the schema package. Fix it with `replace` (re-send that file) or `reprocess`; the file itself is fine. Seen on central NOMAD for v0.4.
- To update many files in an existing upload, send them together as one zip (`add`; `PUT /uploads/<id>/raw/` with a multipart zip). NOMAD unpacks and reprocesses once; single-file updates sent back-to-back fail with "The upload is currently blocked by another process". Central NOMAD intermittently drops the connection on these PUTs ("Remote end closed connection without response"); re-sending the same files is harmless, so the client retries them. For larger updates the gateway may answer **504 Gateway Time-out** although the server still receives and processes the files (seen updating P3HT v0.7 on 2026-12-04): the client reports it and watches processing; check the result (e.g. that a changed entry shows the change) rather than re-sending at once. A second `add` while processing runs is refused ("upload is still processing").
- Workflows can nest: a task with `m_def: nomad.datamodel.metainfo.workflow.Workflow` and its own `tasks` is shown as a group (used to split the campaign by condition).
- Central NOMAD sometimes drops connections on archive reads; the client retries GET requests automatically. `POST /uploads` must send `Accept: application/json`, or the reply is plain text.
- **File-sync duplicates.** In a folder synced by iCloud Drive (the repository is in `~/Documents`), Dropbox or OneDrive, deleting and recreating files quickly makes copies named `name 2.ext`; uploaded, each `.nxs` copy became an extra entry (silica v0.1). The toolkit builds in a staging folder and syncs in place; the validator and client refuse such copies.
- **Many entry files in one folder** trigger the warning "This entry has many aux files in its directory" (seen with 134 and 625 files, not with 68). Keep folders at or below 100 entries: one folder per measurement, plate or run. The validator lint flags larger folders.
- **Spectra must be visible on the entry:** figures inside repeated result sub-sections are not shown on the entry page. The toolkit puts an overview figure (all spectra) in the measurement's own `figures` and writes NeXus NXoptical_spectroscopy files, which NOMAD shows with H5Web. Figure layouts must not set `template` to a string (NOMAD 2.0.1 expects a dict).
- **Known harmless warning:** "The truth value of an array with more than one element is ambiguous" appears only if a `PlotSection` annotation plots arrays with units (NOMAD 2.0.1); our schema no longer does this. The validator counts it separately.
- **Large uploads:** a few thousand entries (CdSe: about 2800 entries, 40 MB zipped) take an hour or more to process on central NOMAD; upload with `--no-wait` and follow processing in the background.
- **Where users see the graph:** on the campaign **entry** page (`https://nomad-lab.eu/projects/<upload_id>/entries/<entry_id>`); the client prints this link. Give users links in that form.
- **Cross-file schemas work**: a project section can extend a core section with `base_sections: ['../upload/raw/schema/prg_eln.archive.yaml#PRGSample', nomad.datamodel.metainfo.plot.PlotSection]`. List `PlotSection` again: the GUI does not find `figures` inherited across files ("No definition for property data/figures"), although processing succeeds.
- Local validation prints Python `SyntaxWarning: … is not derived from its definition` because all entries share one process; they are harmless (the same entries process cleanly on the server).
- Design-table entries (`TableData`, `multiple_new_entries`) create new entries during processing. Expect more entries than files, named `<label>_<n>.<Section>.archive.yaml`.
- Tabular-parser quirks: store values in template units, and use `str` rather than `Enum` for table-filled fields (see `docs/dev/ONTOLOGY.md` §6).
