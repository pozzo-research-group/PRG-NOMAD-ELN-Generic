# Setting up a project

> **For:** a student and mentor, once per project. Part B is for the mentor or Claude Code. Rules: [data rules](rules/README.md). Examples: [P3HT](../examples/p3ht-sis-preview/README.md) (manual), [SILICA](../examples/silica-solgel/README.md) (robotic), [CDSE](../examples/cdse-sonochem/README.md) (plates, spectroscopy), [AUPEP](../examples/aupep-peptide-au/README.md) (shared schema upload). All four follow G10: core sections and parameters only.

A project adds only a README, its parameters (from the shared terms) and, for old data, a translator. Everything else, including the schema, is shared.

## Part A: decide and describe (student with mentor)

1. **Project code** (4–16 capitals or digits), registered in [`schema/projects.yaml`](../schema/projects.yaml). Never reused or renamed.
2. **Project README** from the [template](templates/PROJECT_README.md); it goes into every upload.
3. **Sample descriptor**: what distinguishes samples (composition, processing), never a counter. Legend in the README.
4. **Campaign workbook** ([SPREADSHEET.md](SPREADSHEET.md)): fill chemicals (reuse registered `PRG_SUB_…`), instruments, protocols and steps together.
5. **Per technique**, check the [technique rules](rules/README.md) and the [standard format](rules/FORMATS.md), and decide how each instrument file will carry the sample ID (G2).

## Part B: the NOMAD side (mentor or Claude Code)

6. **Parameters, no project schema** (G10): list each design variable, condition and result as a term of [`schema/parameters.yaml`](../schema/parameters.yaml) with its subject and condition (e.g. quantity `molar concentration`, subject `HAuCl4`). If no term fits, add a general one there (one reviewed pull request; never rename a term).
   - Build with `UploadBuilder(..., schema_upload=True)` (entries point at the shared schema upload) and write values with `param(quantity=…, subject=…, condition=…, value=…, unit=…, role=…, source=…)`; plain `PRGSample`, no project section.
   - In `projects.yaml`, optionally a `descriptor` template that builds labels from design columns (`{col:g}`, `{col:pct}`, `{col:sig}`, `{col:int}`).
   - Workbook route (`prg_batch.py`): head each design column with the parameter name and unit, e.g. `molar concentration of HAuCl4 [mM]`, `temperature (press) [degC]`; `total_volume_mL` fills the core field. Optional `columns` in `projects.yaml` pre-fills them in `prg_batch.py template`.
7. **Old records** (new work needs no script): either fill a workbook from them (`examples/*/workbook/make_workbook.py`), or copy an example's `tools/build_upload.py` and keep only what is specific. The toolkit [`tools/prg_eln/`](../tools/prg_eln/__init__.py) provides:
   - `UploadBuilder` (iCloud-safe, reproducible) and `Minter` (IDs);
   - `component`, `alias`, `issue`, `step`, `local_time`;
   - `write_nxcansas`, `write_nxoptical` and the spectra readers;
   - `add_sample_curve`, `add_sample_spectrum`, `add_sample_scattering`, `add_sample_image` (per-sample views, G5);
   - `task`, `subworkflow`, `workflow` (campaign graph; keep the campaign entry short).
8. **Validate:** `python tools/validate_upload.py <folder> <tmp>`. It needs lint 0 and processing errors 0 (environment: [STATUS](dev/STATUS.md#environment)).
9. **Check against the science** (old data with a paper): add the paper's key figure to [`tools/reproduce_paper_figures.py`](../tools/reproduce_paper_figures.py) and confirm it matches, using NOMAD data only.
10. **Create the living upload once** (`nomad_client.py upload`), note its ID in the README, then **`add` every batch**. Never delete and re-upload. Use TEST uploads for trials.
11. **Publish** when the campaign's paper is out: NOMAD publishes under CC BY 4.0, so upload only files the group may share that way (cite journal PDFs and ESI by DOI); set the name, references and dataset (upload skill, "Preparing publication"); the PI publishes in the GUI. A published upload is frozen; the next campaign gets a new one. Datasets with no DOI elsewhere get a NOMAD DOI.

## Translating old records

| Situation | Do this |
|---|---|
| No synthesis date | Earliest documented date, plus an issue |
| Sources disagree | Prefer the record made at the time (robot file, instrument header); add a `conflict` issue with both values |
| Amounts planned, not logged | `amount_source: planned`; an issue if the log is lost |
| Undocumented column | Keep the values as a parameter (quantity `legacy column`, subject = column header); add an `undocumented meaning` issue |
| File belongs to no sample | Keep it unlinked; list it in a campaign issue |
| Placeholders ("0", "nan", "unknown") | Leave blank |
| Missing axis or metadata recoverable from sibling files | Use it, plus an issue saying where it came from |
