---
name: nomad-upload
description: Validate and upload a PRG ELN data folder (NOMAD .archive.yaml entries + PRG schema + raw files) to NOMAD — central NOMAD or a NOMAD Oasis — under the user's account, then report processing results per entry. Use when the user asks to upload, push, test or check ELN data in NOMAD, create a NOMAD upload/project, check an upload's processing errors, or delete a test upload.
---

# nomad-upload

Uploads a folder that follows the PRG ELN layout (see `examples/p3ht-sis-preview/upload/`) to NOMAD as a **new, unpublished upload** ("project" in the NOMAD GUI) owned by the user, and reports how every entry processed.

## Resuming work

Read `docs/STATUS.md` first. It lists the current test uploads (with IDs), what is verified and the next steps. Update it when uploads are created or deleted, or when findings change.

## Rules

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
   python examples/p3ht-sis-preview/tools/validate_upload.py <upload-dir> <tmp-out-dir>
   ```
   The folder must contain its schema (e.g. `schema/prg_eln.archive.yaml`), because entries reference it as `../upload/raw/schema/prg_eln.archive.yaml#Section`.
   If `nomad-lab` is not installed, set it up as described in `docs/STATUS.md` → Environment: a virtualenv with `nomad-lab`, plus `libmagic`. Run it with `DYLD_FALLBACK_LIBRARY_PATH` pointing at libmagic if it comes from conda. If validation is not possible, say so and rely on the server's processing report.

4. **Upload and wait for processing**
   ```bash
   python3 .claude/skills/nomad-upload/scripts/nomad_client.py upload <upload-dir> \
       --name "<descriptive name, e.g. PRG ELN test – P3HT/SIS (date)>" --report <report.json>
   ```
   Keep the report file out of git (for example in `/tmp` or a git-ignored folder).

5. **Report to the user:**
   - upload ID and GUI link
   - number of entries, and counts by status
   - every entry with errors or warnings, with the message
   - anything that differs from local validation

   Expected for the preview upload: 51 entries processed with the `parsers/archive` parser, plus one entry per `.dat` file only if a parser matches them (otherwise they stay plain raw files).

6. **Follow-ups**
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
- To update many files in an existing upload, send them together as one zip (`PUT /uploads/<id>/raw/` with a zip). NOMAD unpacks and reprocesses once; single-file updates sent back-to-back fail with "The upload is currently blocked by another process".
- Workflows can nest: a task with `m_def: nomad.datamodel.metainfo.workflow.Workflow` and its own `tasks` is shown as a group (used to split the campaign by condition).
- Central NOMAD sometimes drops connections on archive reads; the client retries GET requests automatically. `POST /uploads` must send `Accept: application/json`, or the reply is plain text.
- Design-table entries (`TableData`, `multiple_new_entries`) create new entries during processing. Expect more entries than files, named `<label>_<n>.<Section>.archive.yaml`.
- Tabular-parser quirks: store values in template units, and use `str` rather than `Enum` for table-filled fields (see `docs/ONTOLOGY.md` §6).
