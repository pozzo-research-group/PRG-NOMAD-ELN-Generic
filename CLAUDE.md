# Instructions for agents

PRG's generic ELN: a shared NOMAD schema, a Python toolkit and rules that turn the group's synthesis and characterization records into NOMAD entries. Four projects are done and are the reference for layout, IDs, workflows and plots: P3HT, SILICA, CDSE and AUPEP in `examples/`. Their project schemas predate rule G10 and are being converted (STATUS).

**Read first:** [docs/dev/STATUS.md](docs/dev/STATUS.md) (current state, uploads, environment), [docs/rules/README.md](docs/rules/README.md) (rules G1–G10, IDs) and the technique page for the data at hand. Use the `nomad-upload` skill for anything on a NOMAD server.

## Every upload must satisfy

Run `python tools/validate_upload.py <upload-dir> <tmp>`: lint 0 problems, processing 0 errors. It checks most of this list.

1. **IDs** follow [the conventions](docs/rules/README.md#identifiers), minted with `tools/prg_eln` (`Minter`); legacy names become aliases; descriptors describe composition or processing.
2. **Schema (G10):** new projects use the shared PRG schema upload ([`schema/shared_upload.yaml`](schema/shared_upload.yaml); builder `schema_upload=True`): no schema files in the upload, `m_def: ../uploads/<id>/raw/schema/prg_eln.archive.yaml#<Section>`, **core sections only** (no project schema). Design variables, conditions and results are parameters built with `param(quantity=…, subject=…, condition=…)` from the terms in [`schema/parameters.yaml`](schema/parameters.yaml); add a general term there when none fits. Older uploads (until converted) carry `schema/prg_eln.archive.yaml` and a project schema with `m_def: ../upload/raw/schema/<file>#<Section>`; their project sections list `nomad.datamodel.metainfo.plot.PlotSection` directly.
3. **References** between entries: `../upload/archive/mainfile/<path>#data`, plus the target's `lab_id`.
4. **Standard formats** (G4, [FORMATS](docs/rules/FORMATS.md)): scattering → NXcanSAS, UV-Vis/PL → NXoptical_spectroscopy, linked via `nexus_file`; originals kept next to them.
5. **Visible data** (G5): multi-sample measurements (e.g. plate reads) carry an overview figure in their own `figures` (never inside repeated sub-sections; no string `template` in the layout); scattering curves are plotted by their NXcanSAS entry; each sample entry gets its own plots or thumbnails through the builder (`add_sample_curve` / `_spectrum` / `_scattering` / `_image`). One read of many samples is one measurement with one result per sample.
6. **Gaps are explicit:** unknown values blank (no placeholders); conflicts, missing information and inferred values recorded as issues (`issue(...)`); derived values in `PRGAnalysis` entries (G6).
7. **Layout:** at most 100 entry files per folder (one folder per measurement, plate or run); no folder named `raw/`; project `README.md` at the root; campaign is an `Entity` with an explicit `workflow2` (graph on the campaign entry page) and a short data section.
8. **Shareable files:** NOMAD publishes under CC BY 4.0; journal PDFs (paper, ESI) are cited by DOI, not uploaded.
9. **Living uploads** (G8): one per campaign, updated with `nomad_client.py add` (entry IDs kept). Never delete and rebuild one. Trials go into uploads named TEST.

## Changing shared code or schema

- Core schema changes are **additive**; a parameter becomes a typed core field when a second project filters on it in the browser. Terms in `schema/parameters.yaml` are added, never renamed or removed.
- After changing the core or toolkit, rebuild all three examples (each example's README), validate them, and check that no existing entry or ID changes unintentionally. Updating the live uploads needs the user's go-ahead.
- **Check uploads against the science:** `python tools/reproduce_paper_figures.py <out-dir>` redraws key published figures from NOMAD data only; extend it when a project is added.
- **Translators fail loudly:** stop when an expected source column or file is missing (never `.get(..., default)` past it), and compare counts with the source.
- New technique: follow [OTHER_TECHNIQUES](docs/rules/OTHER_TECHNIQUES.md#a-technique-new-to-the-group); new project: [NEW_PROJECT](docs/NEW_PROJECT.md).
- Keep docs short and in one place: rules only in `docs/rules/`, status only in `docs/dev/STATUS.md`. Update STATUS when uploads or findings change.

## Never

- Print, echo, `cat` or commit `.env`, or ask the user to paste secrets.
- Publish an upload; delete one unless the user asks; upload without first saying which server (`NOMAD_URL`).
- Commit or push unless asked; commit generated folders (`examples/*/upload/`, `outgoing/`), `nomad_reports/` or large data.
- Guess values in translated data: leave blank and record an issue.
