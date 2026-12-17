# Instructions for agents

PRG's generic ELN: a shared NOMAD schema, a Python toolkit and rules that turn the group's synthesis and characterization records into NOMAD entries. Reference projects: P3HT, SILICA, CDSE and AUPEP in `examples/`; no more examples are needed. Further projects are **generality tests**: each goes straight into its living upload (no TEST uploads: central NOMAD allows 10 unpublished uploads), translator in the git-ignored `trials/<code>/` (register the project code in `schema/projects.yaml`), only general fixes (terms, toolkit, rules) committed, findings in STATUS.

**Read first:** [docs/dev/STATUS.md](docs/dev/STATUS.md) (state, uploads, environment), [docs/rules/README.md](docs/rules/README.md) (rules G1–G10, IDs) and the technique page for the data at hand. Use the `prg-new-project` skill to take a new user's dataset to their own upload, and the `nomad-upload` skill for anything on a NOMAD server.

## Every upload must satisfy

`python tools/validate_upload.py <upload-dir> <tmp>` must give lint 0 problems and processing 0 errors; it checks most of this list.

1. **IDs** follow [the conventions](docs/rules/README.md#identifiers), minted with `Minter` (`tools/prg_eln`); legacy names become aliases.
2. **Schema (G10):** builder `schema_upload=True`: entries point at the shared PRG schema upload (`m_def: ../uploads/<id>/raw/schema/prg_eln.archive.yaml#<Section>`), core sections only; the upload's `schema/` holds only a record the builder writes (core copy `prg_eln_core_<version>.yaml`, not processed, and the registries). Variables, conditions and results are parameters, `param(quantity=…, subject=…, condition=…)`, with terms from [`schema/parameters.yaml`](schema/parameters.yaml) and chemicals as subjects by their label in [`schema/substances.yaml`](schema/substances.yaml) (`subject_of(substance)`; `param()` refuses a synonym); add a general term or chemical when none fits. Workbook design columns: parameter name and unit (`molar concentration of HAuCl4 [mM]`).
3. **References:** `../upload/archive/mainfile/<path>#data`, plus the target's `lab_id`.
4. **Standard formats** (G4, [FORMATS](docs/rules/FORMATS.md)): scattering → NXcanSAS, UV-Vis/PL → NXoptical_spectroscopy (`nexus_file`), electron microscopy → NXem and every other technique with a NeXus definition via `nexus_files` + `nexus_definition`; originals kept.
5. **Visible data** (G5): a multi-sample measurement carries an overview figure in its own `figures` (not in repeated sub-sections; no string `template` in the layout); each sample gets its own plots or thumbnails (`add_sample_curve` / `_spectrum` / `_scattering` / `_image`); substances get a 2D structure drawing automatically (no 3D). One read of many samples is one measurement with one result per sample.
6. **Gaps are explicit:** unknown values blank; conflicts, missing and inferred values as issues (`issue(...)`); derived values in `PRGAnalysis` entries (G6).
7. **Layout:** at most 100 entry files per folder; no folder named `raw/`; project `README.md` at the root; the campaign is an `Entity` with an explicit `workflow2` and a short data section.
8. **Shareable files:** NOMAD publishes under CC BY 4.0; journal PDFs (paper, ESI) are cited by DOI, not uploaded.
9. **Living uploads** (G8): one per campaign, updated with `nomad_client.py add` (entry IDs kept), never deleted and rebuilt. Each add or reprocess is a version: `python tools/new_version.py <versions.yaml> "<changes>"` before the build (the campaign records it with the core version).

## Changing shared code or schema

- **The schema is one frozen file,** `schema/prg_eln.archive.yaml`, released with a version and SHA-256 (`schema/shared_upload.yaml`); every upload on NOMAD depends on it. Never edit it, not even a comment, for a project: when data do not fit, stop and ask the user. A release is the user's decision: additive only, new `version`, `tools/schema_upload.py`, then every upload is reprocessed.
- **Registries are not the schema:** `schema/projects.yaml` (project codes), `schema/parameters.yaml` (parameter terms) and `schema/substances.yaml` (chemicals: label, PubChem identity, synonyms) stay in the repository and are never sent to NOMAD, so adding an entry changes no upload and needs no release. Entries are added (terms by reviewed pull request), never renamed or removed. `substances.yaml` holds only chemicals that projects use; `tools/build_substance_registry.py` builds it from the uploads and the lab inventories, which live in the private repository `pozzo-research-group/PRG-chemical-inventory` (never copy them here). A parameter becomes a typed field only in a schema release, when a second project filters on it.
- Then rebuild and validate all four examples (each example README) and check that no entry or ID changes unintentionally (`nomad_reports/` has the live IDs). Updating live uploads needs the user's go-ahead.
- **Check against the science:** `python tools/reproduce_paper_figures.py <out-dir>` redraws published figures from NOMAD data only; extend it for each new project.
- **Translators fail loudly:** stop when an expected source column or file is missing (never `.get(..., default)` past it); compare counts with the source.
- New technique: [OTHER_TECHNIQUES](docs/rules/OTHER_TECHNIQUES.md#a-technique-new-to-the-group); new project: [NEW_PROJECT](docs/NEW_PROJECT.md).
- Docs stay short and in one place: rules only in `docs/rules/`, state only in `docs/dev/STATUS.md` (update it when uploads or findings change; history belongs in git).

## Never

- Print, echo, `cat` or commit `.env`, or ask the user to paste secrets.
- Publish an upload; delete one unless the user asks; upload without first saying which server (`NOMAD_URL`).
- Commit or push unless asked; commit generated folders (`examples/*/upload/`, `outgoing/`), `nomad_reports/` or large data.
- Guess values in translated data: leave blank and record an issue.
