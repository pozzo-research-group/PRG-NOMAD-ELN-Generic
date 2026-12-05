# Project status and next steps

> **Last updated:** 2026-12-04. Start here when resuming.
> **Related:** [PLAN.md](PLAN.md) (decisions in §9) · [ONTOLOGY.md](ONTOLOGY.md) (data model, NOMAD notes) · [data rules](../rules/README.md) · [START_HERE.md](../START_HERE.md) · [NEW_PROJECT.md](../NEW_PROJECT.md).

## Resume here

1. **Sample-plot fix confirmed** by the user (plots render on sample pages, 2026-12-04) and committed to PR #3.
2. **Next:** merge PR #3 after review; then the next steps below.

### Sample-plot fix (2026-12-04)

Problem: sample entries' "Plots" card showed "No definition for property data/figures: SilicaSolGelSample / CdSeSample". Processing had succeeded and the figures were in the archive; the GUI could not resolve `figures` inherited from `PlotSection` through the core schema in another file (measurements, which list `PlotSection` directly, rendered fine). Fix: each project sample section lists `nomad.datamodel.metainfo.plot.PlotSection` in its own `base_sections`; the validator lints sections that extend a core plot section without it; NEW_PROJECT, ONTOLOGY, the upload skill and the core schema header say so. Schemas re-sent with `add` (entry IDs kept): P3HT 85/85 and SILICA 359/359, 0 warnings (2026-12-04); CDSE 2795/2795, 0 warnings. The user confirmed the plots render.

### Done earlier on 2026-12-04

- Committed and pushed to PR #3 (`127f969`): project CDSE; spectroscopy, analyses and per-sample views; rules in `docs/rules/` by technique; standard formats; validator and client improvements.
- PR #3 title and description rewritten to cover all work since #2 (`gh pr edit` fails on a GitHub Projects-classic deprecation; use `gh api -X PATCH repos/LiloUW/PRG-NOMAD-ELN-Generic/pulls/3 -F body=@file`).
- Deleted CDSE v0.1 and the TEST workbook upload.

## Per-sample data views (2026-12-04)

Every sample entry shows its own data (rule G5): spectra, scattering curves (log-log) and other curves as plots, images as thumbnails, labelled with the measurement and the preparation. Builder: `add_sample_curve`, `add_sample_spectrum`, `add_sample_scattering`, `add_sample_image` (figures written into sample entries at `finish`); core `PRGSample` is a `PlotSection`; new core `PRGSampleResult` + `PRGMeasurement.sample_results` for multi-sample measurements of any technique. Hooked into all three translators and the workbook route (images from TIFF/PNG rows). Workbook arrays for non-spectroscopy techniques (container rows) not yet supported. Updated in place on central NOMAD with `add` (entry IDs kept): P3HT v0.7 85/85 with SAXS/USAXS plots on sample entries (2026-12-04); SILICA v0.3 359/359 and CDSE v0.2 2795/2795, 0 warnings, sample entries show their curves and spectra (verified 2026-12-04).

## Where things stand

| Item | State |
|---|---|
| Documentation | **Students:** START_HERE (10-minute intro, notebook, every-batch checklist), SPREADSHEET (workbook route), [rules](../rules/README.md) (G1–G9, IDs, notebook; pages for synthesis, scattering, spectroscopy, microscopy, other incl. electrochemistry; FORMATS), USING_NOMAD_DATA, GLOSSARY, project README template. **Project setup:** NEW_PROJECT. **Maintainers:** `docs/dev/`. |
| Shared core | `schema/prg_eln.archive.yaml` (core sections incl. issues, components with amounts, scattering and spectroscopy measurements, analyses), `schema/projects.yaml` (P3HT, SILICA, CDSE), `tools/prg_eln/` (IDs, builder, NXcanSAS, NXoptical_spectroscopy, spectra readers, workbook build), `tools/validate_upload.py` (lint, NOMAD processing, parser check), `tools/prg_batch.py` (workbook template and build). |
| Projects | **P3HT** (manual films, SAXS/USAXS), **SILICA** (robotic sol-gel, lab SAXS + APS USAXS), **CDSE** (high-throughput plates, UV-Vis/PL, SAXS subset, McSAS). Each: project README, project schema, translator; P3HT and SILICA also an example workbook. Generated upload folders are not in git. |
| `nomad-upload` skill | `.claude/skills/nomad-upload/` with `scripts/nomad_client.py` (info, whoami, upload, add, status, entries, reprocess, replace, delete). |
| Decisions | D1–D6 agreed (PLAN §9); open questions Q7–Q12. |
| GitHub | PRs #1 and #2 merged into `main`; PR [#3](https://github.com/LiloUW/PRG-NOMAD-ELN-Generic/pull/3) open on `eln-plan-and-preview`. |

## Uploads on central NOMAD (all private, unpublished)

| Upload | ID | Result | Links |
|---|---|---|---|
| SILICA v0.3 (current) | `ulsP0I3gQvutNuHFzPZasA` | 359/359, 0 warnings | [campaign](https://nomad-lab.eu/projects/ulsP0I3gQvutNuHFzPZasA/entries/NfU5dHoPNAk6QzRcxD7tFo0iYuFi), [sample](https://nomad-lab.eu/projects/ulsP0I3gQvutNuHFzPZasA/entries/rqCYHbh7Q_Qwb2eJCm6yvwI25X4D), [USAXS](https://nomad-lab.eu/projects/ulsP0I3gQvutNuHFzPZasA/entries/Mb0UuoJTtFfyLEqKqUj8cPN4F6Tz), [SAXS](https://nomad-lab.eu/projects/ulsP0I3gQvutNuHFzPZasA/entries/Xwc1NgMSeBKjCUzXlQqa_IYtSrqq) |
| P3HT v0.7 (current) | `SCae7mfrS02QjOTpa7FbWQ` | 85/85, 0 warnings | [campaign](https://nomad-lab.eu/projects/SCae7mfrS02QjOTpa7FbWQ/entries/kThOH73DjNXoGwoDHVEPh5sw6NAW), [sample](https://nomad-lab.eu/projects/SCae7mfrS02QjOTpa7FbWQ/entries/JLpqWCwgMWxVmc5DsKLxGCogCtoA) |
| CDSE v0.2 (current) | `1xHgeAkORv2n8KqLaOWyVg` | 2795/2795, 0 warnings | [campaign](https://nomad-lab.eu/projects/1xHgeAkORv2n8KqLaOWyVg/entries/JNiyzk92d6BxXErzOcpBDpcyJ278), [PL plate read](https://nomad-lab.eu/projects/1xHgeAkORv2n8KqLaOWyVg/entries/S-3_OFHFIRmFHlPzPGjrGJR8s-cq), [its NXoptical_spectroscopy entry](https://nomad-lab.eu/projects/1xHgeAkORv2n8KqLaOWyVg/entries/iGHsp20A0_8uvgKcj94FBA9N3c9d) |

Workflow graphs are on the campaign **entry** page (confirmed by the user, 2026-12-04). Superseded and test uploads were deleted (last: CDSE v0.1 and the TEST workbook upload, 2026-12-04).

## Open items

1. **Shared schema across uploads:** custom fields are searchable only within one upload, and schema edits make old uploads inconsistent. Fix: one schema installed as a plugin on a group Oasis.
2. **Data ownership:** uploads belong to individual accounts; need co-owners, a group account or Oasis, and a hand-over rule.
3. **Elements from volumes:** samples made from stocks with volumes or molar concentrations only get no elements (silica lacks Si); needs masses or a normalizer.
4. **Workbook route:** deleted rows are not deleted in NOMAD (the build warns); a pilot with a real student workbook; typed measurement sections for microscopy, electrochemistry, DLS, thermal, GPC, NMR (FORMATS fallback meanwhile).
5. **Standard formats not yet exercised:** NXem, NXafm/NXstm, NXraman, NXellipsometry, NXxps, NXxrd (readers on central NOMAD; see FORMATS).
6. **Git history** still holds formerly committed upload folders (~42 MB); rewriting history needs agreement.

## Next steps

1. Merge PR #3 after review.
2. Test the design-table route as a small upload of `examples/p3ht-sis-preview/design-table-upload/` (17 entries expected).
3. Local NOMAD Oasis with Docker; then the schema as a plugin (open item 1).
4. Decide Q7–Q12 with the group.
5. Later: translate a campaign with iterations and decisions (silver nanoplates, Chiang 2024); SILICA SasView fits as analyses; report NOMAD 2.0.1 issues to FAIRmat (tabular scalar units; Enum values in table-created entries; `PlotSection` array truth-value warning).

## Environment for resuming

- **Credentials:** `.env` in the repository root (git-ignored) holds `NOMAD_URL` and a personal access token. Never print or commit it. Check with `python3 .claude/skills/nomad-upload/scripts/nomad_client.py whoami`.
- **Local NOMAD for validation and builds** (the earlier virtualenv lived in a temporary folder and may be gone):
  ```bash
  python3.12 -m venv ~/.venvs/nomad && ~/.venvs/nomad/bin/pip install nomad-lab pynxtools==0.16.0   # 2.0.1 tested; includes PyYAML, numpy, h5py, openpyxl
  conda create -y -p ~/.venvs/magic -c conda-forge libmagic                                         # or: brew install libmagic
  DYLD_FALLBACK_LIBRARY_PATH=~/.venvs/magic/lib ~/.venvs/nomad/bin/python tools/validate_upload.py examples/silica-solgel/upload /tmp/processed
  ~/.venvs/nomad/bin/python tools/prg_batch.py build examples/silica-solgel/workbook/SILICA_campaign.xlsx --upload-dir /tmp/si/upload --outgoing /tmp/si/out
  ```
- **Rebuilding the examples:** each example's README ("Rebuild and check"). Builds are reproducible: a rebuild with no source change writes no files.
- **Docker:** Docker Desktop is installed but not yet set up (open it, complete the first run, give it about 8 GB, enable the CLI on the PATH).

## NOMAD 2.0.1 lessons (details in ONTOLOGY §6 and the upload skill)

- References between entries: `../upload/archive/mainfile/<path>#data`; only `m_def` uses the raw form. Project schemas extend the core across files.
- No folder named `raw/`; at most 100 entry files per folder (otherwise "many aux files" warnings); one folder per measurement or plate.
- Campaigns are `Entity` sections with an explicit `workflow2`; the graph shows on the campaign entry page.
- A project section that extends a core plot section must list `nomad.datamodel.metainfo.plot.PlotSection` in its own `base_sections`; otherwise processing succeeds but the GUI cannot render `figures` ("No definition for property data/figures").
- Figures in repeated sub-sections are not shown on the entry page; put overview figures in the measurement's own `figures` (no string `template` in the layout).
- NeXus files: UTF-8 strings, exact enumeration values; NOMAD shows them as "<Definition> Experiment" entries with H5Web.
- Tabular parser: values in template units; `str` instead of `Enum` for table-filled fields.
- Offline validation cannot resolve two-level references or create table entries ("offline-only"); Python `SyntaxWarning: … not derived from its definition` locally is harmless.
- The repository is in iCloud-synced `~/Documents`: the builder stages and syncs in place; the validator and client refuse `name 2.ext` copies.
- Central NOMAD intermittently drops connections (the client retries GETs and idempotent PUTs); `POST /uploads` needs `Accept: application/json`; large uploads (thousands of entries) take an hour or more.
- An empty `datetime` is stamped with upload time, so translated entries note unknown dates as issues.
