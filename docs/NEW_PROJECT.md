# Setting up a project

> **For:** a student and mentor, once per project; Part B for the mentor or Claude Code. Rules: [data rules](rules/README.md). Examples: [P3HT](../examples/p3ht-sis-preview/README.md) (manual), [SILICA](../examples/silica-solgel/README.md) (robotic), [CDSE](../examples/cdse-sonochem/README.md) (plates, spectroscopy), [AUPEP](../examples/aupep-peptide-au/README.md) (plates, synchrotron).

A project adds only a README, its parameters (from the shared terms) and, for old data, a translator; everything else is shared.

**What a project may change.** The schema, `schema/prg_eln.archive.yaml`, is frozen: it is released with a version and checksum (`schema/shared_upload.yaml`), every NOMAD upload of the group depends on it, and a project never edits it. If your data do not fit, ask your mentor: a schema release is a group decision that reprocesses every upload. A project only adds entries to two registries that stay in the repository and are never sent to NOMAD: its code in `schema/projects.yaml`, and, when no term fits, a general term in `schema/parameters.yaml` (reviewed pull request). Adding to them changes no existing upload; entries are never renamed or removed.

## Part A: decide and describe (student with mentor)

1. **Project code** (4–16 capitals or digits), registered in [`schema/projects.yaml`](../schema/projects.yaml). Never reused or renamed.
2. **Project README** from the [template](templates/PROJECT_README.md); it goes into every upload.
3. **Sample descriptor**: what distinguishes samples (composition, processing), never a counter. Legend in the README.
4. **Campaign workbook** ([SPREADSHEET.md](SPREADSHEET.md)): fill chemicals (reuse registered `PRG_SUB_…`), instruments, protocols and steps together.
5. **Per technique**, check the [technique rules](rules/README.md) and the [standard format](rules/FORMATS.md), and decide how each instrument file will carry the sample ID (G2).

## Part B: the NOMAD side (mentor or Claude Code)

6. **Parameters, no project schema** (G10): map each design variable, condition and result to a term of [`schema/parameters.yaml`](../schema/parameters.yaml) with subject and condition (quantity `molar concentration`, subject `HAuCl4`). No term fits: add a general one (reviewed pull request; never rename).
   - Workbook: head each design column with name and unit (`molar concentration of HAuCl4 [mM]`, `temperature (press) [degC]`); `total_volume_mL` fills the core field. In `projects.yaml`, optional `columns` pre-fill the template and a `descriptor` template builds labels (`{col:g}`, `{col:pct}`, `{col:sig}`, `{col:int}`).
   - Code: `UploadBuilder(..., schema_upload=True)` and `param(quantity=…, subject=…, condition=…, value=…, unit=…, role=…, source=…)` on plain `PRGSample`.
7. **Old records** (new work needs no script): fill a workbook from them (`examples/*/workbook/make_workbook.py`), or copy an example's `tools/build_upload.py` and keep only what is specific. The toolkit [`tools/prg_eln/`](../tools/prg_eln/__init__.py) has `UploadBuilder`, `Minter`, `component`, `alias`, `issue`, `step`, `local_time`, the NeXus writers and spectra readers, the per-sample views (`add_sample_curve` / `_spectrum` / `_scattering` / `_image`, G5) and the campaign graph (`task`, `subworkflow`, `workflow`).
8. **Validate:** `python tools/validate_upload.py <folder> <tmp>`: lint 0, processing errors 0 ([environment](dev/STATUS.md#environment)).
9. **Check against the science** (old data with a paper): add the paper's key figure to [`tools/reproduce_paper_figures.py`](../tools/reproduce_paper_figures.py).
10. **Create the living upload once** (`nomad_client.py upload`), note its ID in the README, then **`add` every batch**, each as a new version (`tools/new_version.py`, or `prg_batch.py build --changes`). No TEST uploads (central NOMAD allows 10 unpublished uploads); validate locally first.
11. **Publish** when the paper is out (only files shareable under CC BY 4.0; steps in the upload skill, "Preparing publication"); the PI publishes. A published upload is frozen; new work gets a new one.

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
