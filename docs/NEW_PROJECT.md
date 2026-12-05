# Setting up a project

> **For:** a student and their mentor, once per project. Part A needs no code; Part B is for whoever writes the entry files (mentor or Claude Code).
> **Rules and ID conventions:** [data rules](rules/README.md). **Examples:** P3HT (manual: [introduction](../examples/p3ht-sis-preview/project/README.md), [build](../examples/p3ht-sis-preview/README.md)) and SILICA (robotic: [introduction](../examples/silica-solgel/project/README.md), [build](../examples/silica-solgel/README.md)).

Every project uses the same rules, core schema and tools. A project adds only a README, its design variables, and the script that turns its records into NOMAD entries.

## Part A: decide and describe (student, with mentor)

1. **Get a project code** (2–8 capitals or digits, e.g. `SILICA`) and register it in [`schema/projects.yaml`](../schema/projects.yaml). It is never reused or renamed.
2. **Write the project README** from the [template](templates/PROJECT_README.md): overview, goals, approach, design space, what your sample names mean. It goes at the top of every upload of the project, so it is what readers see first. Keep it current.
3. **Choose the sample descriptor**: a short code for what distinguishes your samples (composition, processing), never a batch counter. Examples: `RRa-05wt-150C`; `T2.9-N7.2-E26-C2.6-F1.4`. Write its legend in the README.
4. **Start the campaign workbook**: `python tools/prg_batch.py template <CODE> <workbook.xlsx>` (after step 6 exists for a new project). Fill the `chemicals`, `instruments`, `protocols` and `steps` sheets together; the student then adds runs, samples and measurements ([SPREADSHEET.md](SPREADSHEET.md)).
5. **List what else you record** (the [technique rules](rules/README.md) say what each measurement needs, and [standard formats](rules/FORMATS.md) which file to upload): chemicals (and whether they are already registered: reuse existing `PRG_SUB_…` IDs), instruments, protocols, and how each instrument file will carry the sample ID.

## Part B: the NOMAD side (mentor or Claude Code)

6. **Project schema**: copy [`prg_silica.archive.yaml`](../examples/silica-solgel/schema/prg_silica.archive.yaml); one section extending the core `PRGSample` (keep the `PlotSection` line in `base_sections`, or sample plots will not show) with one field per design variable (unit, and a `tabular` name that becomes the workbook column header; `str` rather than `Enum` for text). In [`schema/projects.yaml`](../schema/projects.yaml) set `sample_section`, and optionally a `descriptor` template that makes sample labels from the design columns. Anything another project could use goes into the core schema instead (one reviewed pull request).
7. **Translating old records only**: new work needs no script (the workbook does it). To bring in old data, either fill a workbook from them (as in `examples/*/workbook/make_workbook.py`) or write a translator: copy an example's `tools/build_upload.py` and keep only what is specific to your records. The toolkit ([`tools/prg_eln/`](../tools/prg_eln/__init__.py)) does the rest:
   - `UploadBuilder(out, project_schema=..., readme=...)` writes the folder (schemas, README) safely, also in iCloud/Dropbox folders;
   - `Minter('<CODE>')` mints IDs; `substance_id`, `instrument_id`, `protocol_id` give group-wide ones;
   - `component`, `alias`, `issue`, `step`, `local_time` record amounts, other names, open questions, steps and instrument times;
   - `write_nxcansas` / `xsact_to_nxcansas` add the standard format for scattering curves; `spectra.read_plate_columns` / `read_biotek` read UV-Vis and PL exports for `SpectroscopyMeasurement` (one entry per read with a plot of all spectra, one result per sample, and an NXoptical_spectroscopy file from `nxoptical.write_nxoptical`);
   - `B.add_sample_curve`, `add_sample_spectrum`, `add_sample_scattering`, `add_sample_image` put each sample's own data on its entry (G5); `PRGSampleResult` links per-sample parts of multi-sample measurements;
   - `Minter.analysis(...)` names analysis entries (`PRGAnalysis`: inputs, code, result files, parameters);
   - `task`, `subworkflow`, `workflow` write the campaign graph (keep the campaign entry short: no list of every activity).
8. **Check offline** (optional): `python tools/validate_upload.py <folder> <tmp>`; lint 0 problems, 0 errors. Needs the `nomad-lab` package ([setup](dev/STATUS.md#environment-for-resuming)); otherwise a TEST upload's processing report does the same job.
9. **Create the campaign's living upload** once, from the first build (`nomad_client.py upload <folder> --name ...`). Note its upload ID in the project README.
10. **After every batch, add to it**: `prg_batch.py build` puts only the new and changed files in an outgoing folder; send it with `nomad_client.py add <upload_id> <outgoing>` (or ask Claude Code). Never delete and re-upload a living upload: entries would get new IDs and links would break. Use separate uploads named TEST for trials.

Generated folders are not committed to git; the workbook, the files and the data in NOMAD are the record.

## Translating old records

| Situation | What to do | Example |
|---|---|---|
| No synthesis date | Use the earliest documented date; add an issue | P3HT films: first SAXS date |
| Two sources disagree | Prefer the record written at the time (robot file, instrument header); add a `conflict` issue with both values | Silica ammonia supplier: robot file vs paper |
| Amounts planned, not logged | Record them as `planned`; add an issue if the log is lost | Silica robot volumes |
| Undocumented column | Keep the value as a parameter; add an `undocumented meaning` issue | P3HT "Align" column |
| A file belongs to no sample | Keep it, unlinked; list it in a campaign issue | Two unassigned USAXS scans |
| Placeholders ("0", "unknown", "nan") | Leave the field blank | As-cast films at "0 °C" |
