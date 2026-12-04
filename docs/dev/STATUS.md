# Project status and next steps

> **Last updated:** 2026-12-04. Start here when resuming; read "Resume here" first.
> **Plan and decisions:** [PLAN.md](PLAN.md) (v0.5, decisions in §9) · [ONTOLOGY.md](ONTOLOGY.md) (v0.5) · rules and IDs: [DATA_RULES.md](../DATA_RULES.md) · students: [START_HERE.md](../START_HERE.md) · projects: [NEW_PROJECT.md](../NEW_PROJECT.md).

## Resume here (2026-12-04)

1. **Spreadsheet route committed to PR #3 (2026-12-04):**
   - new: `tools/prg_batch.py`, `tools/prg_eln/batch.py`, `tools/prg_eln/workbook.py`, `docs/SPREADSHEET.md`, `examples/*/workbook/` (example workbooks + `make_workbook.py`);
   - changed: `tools/prg_eln/builder.py` (`finish(outgoing=...)` returns the written files), `schema/projects.yaml` (`sample_section`, SILICA `descriptor` template), START_HERE, DATA_RULES, NEW_PROJECT, README, SKILL.md, example READMEs, `.gitignore`.
   - The PR #3 description does not yet mention the spreadsheet route.
2. **Verified at end of day:** both example workbooks build and validate offline (P3HT 86/86, SILICA 359/359, 0 errors) and give the same sample IDs as the translators. Living-upload test on central NOMAD: TEST upload `tT0HgXysQKiCSiMw1c73rg` built from the P3HT workbook in two batches (38 → 86 entries, campaign entry ID unchanged). Delete it only when the user asks.
3. **Open items for the spreadsheet route:** deleted workbook rows are not deleted in NOMAD (the build warns); USAXS reduced files have no dates (typed in the workbook); a pilot with a real student workbook; maybe a CSV/`.xlsx` export of the template per project into `examples/`.
4. **Still open from the onboarding review:** shared schema on a group Oasis (cross-project search), data ownership policy, Si missing in silica element search, git-history cleanup (needs agreement). Details below.

## Where things stand

| Item | State |
|---|---|
| Background papers | 11 papers organized in `Background Docs/` with PDFs, supplementary files and READMEs. Downloaded Zenodo/GitHub data (~6.5 GB) are on disk but git-ignored. |
| Documentation (by reader) | **Students:** `docs/START_HERE.md` (10-minute intro), `docs/DATA_RULES.md` (rules + the only copy of the ID conventions), `docs/USING_NOMAD_DATA.md` (search/API examples, moved from the former student guide), `docs/GLOSSARY.md`, `docs/templates/PROJECT_README.md`. **Project setup:** `docs/NEW_PROJECT.md` (Part A no code, Part B NOMAD side). **Maintainers:** `docs/dev/` (this file, PLAN, ONTOLOGY). Tools are marked available or planned. Restructured 2026-12-03 after a review of onboarding (see "Review findings" below). |
| Shared core | `schema/prg_eln.archive.yaml` (core schema v0.2: issues, components with amounts, measurement backgrounds, run files), `schema/projects.yaml` (project codes P3HT, SILICA), `tools/prg_eln/` (IDs, builder, NXcanSAS), `tools/validate_upload.py` (lint + processing + parser check). Each project adds `schema/prg_<project>.archive.yaml` and a build script. |
| Plan, ontology, data rules | Agreed decisions D1–D6: IDs for every entry type (samples `PRG_<PROJECT>_<descriptor>_<YYYYMMDD>`, substances `PRG_SUB_<substance>_<supplier>-<product>_<lot>`, runs, measurements, sets, campaigns, instruments, protocols; DATA_RULES R1); every well is a Sample; stocks are `kind: stock`; storage split; one standard with blanks for unknown values; simulations follow NOMAD's computational model. Open questions Q7–Q12 remain (PLAN §9). |
| P3HT/SIS example (project P3HT) | `examples/p3ht-sis-preview/`: project README, project schema, translator, preview page. The generated `upload/` folder is not in git (rebuild with the build script). |
| Silica example (project SILICA) | `examples/silica-solgel/`: project README, project schema, translator. The generated `upload/` folder is not in git. |
| Spreadsheet route | `tools/prg_batch.py` (`template`, `build`) (docs/SPREADSHEET.md): campaign workbook → upload folder + outgoing batch for `nomad_client.py add`. Example workbooks: `examples/p3ht-sis-preview/workbook/P3HT_campaign.xlsx`, `examples/silica-solgel/workbook/SILICA_campaign.xlsx` (source data paths point into `Background Docs/`, which is git-ignored). |
| `nomad-upload` skill | `.claude/skills/nomad-upload/` (SKILL.md + `scripts/nomad_client.py`: info, whoami, upload, add, status, entries, reprocess, replace, delete). Tested against central NOMAD. |
| Central NOMAD, SILICA v0.3 (current) | **ID `ulsP0I3gQvutNuHFzPZasA`**, private and unpublished: [open](https://nomad-lab.eu/projects/ulsP0I3gQvutNuHFzPZasA). **359/359 entries succeeded, 0 errors, 0 warnings.** Composition-based sample names (`PRG_SILICA_T0.83-N1.8-E37-C5-F6.9_20250329`), project README at the upload root linked from the campaign, slim campaign entry. Known gap: searchable elements miss Si (TEOS reaches samples through a stock with volumes only). |
| Central NOMAD, P3HT v0.7 (current) | **ID `SCae7mfrS02QjOTpa7FbWQ`**, private and unpublished: [open](https://nomad-lab.eu/projects/SCae7mfrS02QjOTpa7FbWQ). **85/85 entries succeeded, 0 errors, 0 warnings.** Project README, slim campaign entry. |
| Central NOMAD, TEST workbook route | **ID `tT0HgXysQKiCSiMw1c73rg`** ("TEST – P3HT workbook route, living upload"): built from the P3HT workbook in two batches, 86/86. Delete on request. |
| Deleted test uploads | All superseded test uploads were deleted on 2026-12-03 (SILICA v0.1, v0.2; P3HT v0.1–v0.6). |
| GitHub | PRs [#1](https://github.com/LiloUW/PRG-NOMAD-ELN-Generic/pull/1) and [#2](https://github.com/LiloUW/PRG-NOMAD-ELN-Generic/pull/2) are merged into `main` (2026-12-03). Follow-up PR [#3](https://github.com/LiloUW/PRG-NOMAD-ELN-Generic/pull/3), on branch `eln-plan-and-preview`, has the shared core, the SILICA project, project READMEs and the onboarding documentation. It is open and awaiting review. |

## Review findings still open (2026-12-03)

The onboarding review found these issues; steps 1 (documentation by reader) and 2 (no generated data in git; living uploads with `nomad_client.py add`) are done.

1. **Done 2026-12-03: no-code path for new work.** `tools/prg_batch.py` (`template`, `build`) turns a campaign workbook into an upload folder and an outgoing batch (docs/SPREADSHEET.md). Example workbooks for P3HT and SILICA reproduce the translators' entries (same sample IDs; 86/86 and 359/359 valid). Tested as a living upload on central NOMAD: TEST upload `tT0HgXysQKiCSiMw1c73rg` (P3HT), batch 1 (casting, 38 entries) then batch 2 added with `add` (86/86, campaign entry ID unchanged). Delete the TEST upload on request.
2. **Schema copied into every upload:** custom fields are not searchable across uploads, and schema edits make old uploads inconsistent. Fix: one schema installed as a plugin on a group Oasis.
3. **Data ownership:** uploads belong to individual accounts; need co-owners, a group account or Oasis, and a hand-over rule.
4. **Elements:** samples made from stocks with volumes only get no elements (silica lacks Si).
5. **Pilot:** no live-workflow test with a student yet; both examples are translations.
6. **Git history** still holds the formerly committed upload folders (~42 MB); rewriting history is optional and needs agreement.

## Next steps (in order)

1. **Workflow graphs confirmed by the user on 2026-12-04**: they show correctly in the NOMAD interface. Resolved 2026-12-03: in the current interface (`nomad-lab.eu/projects/<upload>/entries/<entry>`) the graph is on the **campaign entry's page**, not on the project page; the documents said "Overview tab", which belongs to the classic interface (`prod/v1/gui`). Links below use the current interface.
   - SILICA: [campaign](https://nomad-lab.eu/projects/ulsP0I3gQvutNuHFzPZasA/entries/NfU5dHoPNAk6QzRcxD7tFo0iYuFi), [sample T0.83-N1.8-E37-C5-F6.9 (paper sample 1)](https://nomad-lab.eu/projects/ulsP0I3gQvutNuHFzPZasA/entries/rqCYHbh7Q_Qwb2eJCm6yvwI25X4D), [USAXS](https://nomad-lab.eu/projects/ulsP0I3gQvutNuHFzPZasA/entries/Mb0UuoJTtFfyLEqKqUj8cPN4F6Tz), [SAXS](https://nomad-lab.eu/projects/ulsP0I3gQvutNuHFzPZasA/entries/Xwc1NgMSeBKjCUzXlQqa_IYtSrqq)
   - P3HT: [campaign](https://nomad-lab.eu/projects/SCae7mfrS02QjOTpa7FbWQ/entries/kThOH73DjNXoGwoDHVEPh5sw6NAW), [sample RRa-01wt-150C](https://nomad-lab.eu/projects/SCae7mfrS02QjOTpa7FbWQ/entries/JLpqWCwgMWxVmc5DsKLxGCogCtoA)
   - Project READMEs: `README.md` in each upload's file browser; linked from the campaign's `readme` field. Students should review the drafts in `examples/<project>/project/README.md`.
2. **Merge PR #3** (user), after reviewing.
3. **Test the design-table route** as a separate small upload of `examples/p3ht-sis-preview/design-table-upload/`. Expect 17 sample entries to be created from the CSV. Check that their `m_def` resolves to the schema.
4. **Local NOMAD Oasis (Docker)** for testing without touching central NOMAD (see Environment below).
5. **Decide open questions Q7–Q12** (PLAN §9) with the group.
6. **Later (Phase 1–2):**
   - translate a campaign with iterations and decisions: silver nanoplates (Chiang 2024) or CdSe (Politi 2023);
   - SILICA: add the SasView fits (ESI S2) as Analysis entries, and DLS/TEM if the files are found;
   - one shared schema across uploads (Python plugin) so custom fields are searchable across projects;
   - report the two tabular-parser issues to FAIRmat (scalar unit conversion; Enum values serialized as numpy objects in table-created entries);
   - start the Python plugin (Xeuss header parser, ID minting, validation);
   - optionally trial FAIRmat's `nomad-llm-extraction` on one paper's methods section.

## Environment for resuming

- **Credentials:** `.env` in the repository root (git-ignored) holds `NOMAD_URL` and a personal access token. Never print or commit it. Check it with `python3 .claude/skills/nomad-upload/scripts/nomad_client.py whoami`.
- **Local NOMAD for offline validation and builds:** the earlier virtualenv was in a temporary session folder and may be gone. Recreate it (it also has the packages the build scripts need: PyYAML, numpy, h5py):
  ```bash
  python3.12 -m venv ~/.venvs/nomad && ~/.venvs/nomad/bin/pip install nomad-lab pynxtools==0.16.0   # 2.0.1 tested
  # libmagic: either `brew install libmagic`, or an isolated conda env:
  conda create -y -p ~/.venvs/magic -c conda-forge libmagic
  DYLD_FALLBACK_LIBRARY_PATH=~/.venvs/magic/lib ~/.venvs/nomad/bin/python \
      tools/validate_upload.py examples/silica-solgel/upload /tmp/processed
  # workbook route (needs openpyxl, included with nomad-lab):
  ~/.venvs/nomad/bin/python tools/prg_batch.py build examples/silica-solgel/workbook/SILICA_campaign.xlsx --upload-dir /tmp/si/upload --outgoing /tmp/si/out
  ```
- **Docker:** Docker Desktop is installed but has not been launched yet; there is no socket and no `docker` on the PATH. Before setting up a local Oasis:
  1. Open Docker Desktop and complete the first run.
  2. Set memory to about 8 GB (Settings → Resources).
  3. Enable the CLI tools on the system PATH (Settings → Advanced).

  Until then the CLI is at `/Applications/Docker.app/Contents/Resources/bin/docker`.
- **Rebuilding the examples:** see each example's README ([P3HT](../../examples/p3ht-sis-preview/README.md) → Reproduce, [SILICA](../../examples/silica-solgel/README.md) → Rebuild and check). Builds are reproducible: a rebuild with no source change writes no files.

## Gotchas learned so far

- Custom-field search IDs include the schema's entry ID (`data.<field>#entry_id:<schema entry>.<Section>`), so a schema uploaded inside a project is per-upload. Cross-upload search needs one shared schema (a shared schema upload or a plugin).

- **The repository is in iCloud-synced `~/Documents`.** Deleting and recreating many files quickly makes iCloud add `name 2.ext` copies; uploaded, they become extra entries (SILICA v0.1). The builder stages and syncs in place; the validator and the upload client refuse such copies.
- One folder per measurement for NeXus files: dozens of parsed files in one folder trigger "many aux files in its directory" warnings.
- Project schemas extend the core across files (`base_sections: ['../upload/raw/schema/prg_eln.archive.yaml#PRGSample']`); verified locally and on central NOMAD.
- Offline validation cannot resolve references two levels deep (sample → stock → substance) or create entries from a design table; the validator reports these as "offline-only". Python `SyntaxWarning: … not derived from its definition` during local validation is harmless.
- Large uploads (300+ entries) take more than 10 minutes to process on central NOMAD; run the upload in the background.
- Central NOMAD intermittently drops connections on `PUT /uploads/<id>/raw/` (seen several times on 2026-12-03); the client retries these idempotent PUTs. `nomad_client.py add` was tested on P3HT v0.7 (re-sending unchanged files; 85/85 OK).
- Scattering curves go in **NeXus NXcanSAS** (`tools/prg_eln/nxcansas.py`), parsed by NOMAD's NeXus parser. For local validation, install `pynxtools==0.16.0` next to `nomad-lab`.
- The `Experiment`-based campaign gave unconnected graph boxes, so the campaign is now an `Entity` with an explicit `workflow2`.
- All references between entries use the archive form (`../upload/archive/mainfile/<path>#data`); the raw form is not resolvable in the interface.
- Never name an upload folder `raw/` (the NeXus viewer strips it). NeXus strings must be UTF-8 (h5py `string_dtype`), and enumeration values must match exactly.
- A sample that is processed again (cast → pressed) is recorded as a new sample `derived_from` the intermediate, so workflows form a chain rather than a loop.

- Campaign (`Experiment`) steps must reference activities as `../upload/archive/mainfile/<path>#data`. Raw references leave the campaign's workflow tasks empty.
- The local `nomad parse` resolves `../upload/raw/` from the mainfile's folder; use `tools/validate_upload.py`, which pins it to the upload root and maps `archive/mainfile` references back to raw ones.
- Central NOMAD sometimes drops connections on archive reads (the client retries). `POST /uploads` needs `Accept: application/json`.
- Tabular parser (2.0.1): store values in template units; use `str` rather than `Enum` for table-filled fields.
- An empty `datetime` is stamped with upload time, so translated entries note unknown dates in their description.
