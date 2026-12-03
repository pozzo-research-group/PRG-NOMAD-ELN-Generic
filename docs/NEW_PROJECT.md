# Bringing a project into the PRG ELN

> **For:** whoever sets up a project's data in NOMAD: a student starting a project, or someone translating a finished campaign.
> **Worked examples:** [P3HT/SIS films](../examples/p3ht-sis-preview/README.md) (manual, translated) and [sol–gel silica](../examples/silica-solgel/README.md) (robotic, lab + synchrotron, translated).

Every project uses the same rules ([DATA_RULES.md](DATA_RULES.md)), the same core schema and the same toolkit. A project adds only two small things of its own: a schema extension with its searchable design variables, and the script that writes its entries. A translator writes them from old records; for new work, the client does it from the design table and the robot.

## What is shared and what is yours

| Shared by all projects (do not copy) | Yours |
|---|---|
| [`schema/prg_eln.archive.yaml`](../schema/prg_eln.archive.yaml): core sections (Substance, Sample, SampleSet, Protocol, SynthesisRun, Measurement, ScatteringCurveMeasurement, Campaign, Instrument, Component, Issue, Alias, Parameter) | `schema/prg_<project>.archive.yaml`: one section extending `PRGSample` with your design variables (typed, with units), optionally a design-table section |
| [`schema/projects.yaml`](../schema/projects.yaml): registry of project codes | One entry in that registry, and a project README (`project/README.md`, from [the template](templates/PROJECT_README.md)) |
| [`tools/prg_eln/`](../tools/prg_eln/): IDs, upload writing, references, workflows, NXcanSAS | `tools/build_upload.py`: where your records are and what they mean |
| [`tools/validate_upload.py`](../tools/validate_upload.py): lint + NOMAD processing + parser check | — |
| Group-wide entries: substances `PRG_SUB_…`, instruments `PRG_INS_…`, protocols `PRG_PROT_…` (reuse the same IDs as other projects) | Project entries: samples, runs, measurements, sets, campaign |

If you need a field that would make sense in another project too, add it to the core schema rather than to yours (one pull request, reviewed). If a concept is new to everyone (a new instrument type, a new file format), add a reader to the toolkit.

## Steps

1. **Register the project code** in `schema/projects.yaml`: 2–8 capital letters or digits, never reused or renamed. The tools refuse unregistered codes.
2. **Write the project README** from [`templates/PROJECT_README.md`](templates/PROJECT_README.md): overview, goals and questions, approach, design space, sample-name legend, what the upload holds, known issues. The build copies it to `README.md` at the root of every upload, and the campaign entry links it, so it is what readers of the data see first. Keep it current as the project moves on.
3. **Choose the sample descriptor.** It encodes what distinguishes samples (composition, processing), never a batch counter; write its legend in the README. Examples: `RRa-05wt-150C`; `T2.9-N7.2-E26-C2.6-F1.4`.
4. **List what the project records.** For each sample: the design variables (what you change on purpose), the amounts delivered, the containers and positions, the instrument files and how they identify the sample. For each run: protocol, operator, mode (manual / robotic / hybrid), robot files. For each substance: supplier, product, lot, grade.
5. **Write the project schema.** Copy the shape of [`prg_silica.archive.yaml`](../examples/silica-solgel/schema/prg_silica.archive.yaml): one section with `base_sections: ['../upload/raw/schema/prg_eln.archive.yaml#PRGSample']` and one quantity per design variable, with unit and a `tabular` name equal to the design-table column header. Use plain `str` rather than `Enum` for columns that come from tables (NOMAD 2.0.1 quirk).
6. **Write the build script** (translator or client) with the toolkit. Copy the structure of an example:
   - `UploadBuilder(out, project_schema=..., readme=...)` copies both schema files and the README into the upload; set `'readme': B.readme` on the campaign.
   - `Minter('<CODE>')` mints sample, run, measurement, set and campaign IDs; `substance_id`, `instrument_id`, `protocol_id` give group-wide IDs.
   - `component(...)` records each ingredient with its amount and `amount_source` (planned, dispensed, weighed, translated).
   - `alias(...)` keeps every other identifier (robot UUID, old number, well, file stem, publication label).
   - `issue(...)` records what is missing, unclear or contradictory, on the entry it concerns.
   - `local_time(timestamp, tz)` converts instrument clock times using the instrument's time zone.
   - Scattering curves: keep the file as produced and add NXcanSAS (`write_nxcansas`, or `xsact_to_nxcansas` for the Xeuss); add a reader to `nxcansas.py` for a new format.
   - Write the campaign `workflow2` explicitly with `task`, `subworkflow` and `workflow`; group measurements by instrument or condition. Do not also list every run and measurement in the campaign's `activities`: the workflow already links them, and a long list pushes the graph far down the entry page.
7. **Validate offline:** `python tools/validate_upload.py <upload> <tmp>`. Lint must show 0 problems, processing 0 errors. "Offline-only reference errors" are references two levels deep that only a server resolves; they are expected.
8. **Upload a private test** with the `nomad-upload` skill and check every entry processed. Look at the campaign graph, one sample, one measurement and one NXcanSAS curve in the NOMAD interface.
9. **Document the build** in the example folder's README (how records map to entries, how to rebuild) and add the project to [STATUS.md](STATUS.md).

## Translating old records: decisions you will meet

| Situation | What to do | Example |
|---|---|---|
| No synthesis date | ID uses the earliest documented date; add an issue | P3HT films: date of first SAXS measurement |
| Two sources disagree | Prefer the record written at the time (robot file, instrument header) over a later write-up; add a `conflict` issue with both values | Silica ammonia: robot constants (Fisher, lot) vs paper (Sigma) |
| Amounts are planned, not logged | Record them with `amount_source: planned`; add an issue if the log is lost | Silica robot table volumes |
| Undocumented column | Keep the value as a parameter; add an `undocumented meaning` issue | P3HT "Align" column |
| A file belongs to no sample | Keep it in the upload, unlinked, and list it in a campaign issue | Two unassigned USAXS scans |
| Placeholder values ("0", "unknown", "nan") | Leave the field blank | P3HT as-cast films recorded at "0 °C" |

## For new work

Steps 1–3 are the same. Instead of a translator, the design-table template and the Python client write the entries while the work happens. The robot's files go in as produced: control notebook, sample table, constants, configuration and log. Your instruments should write the lab ID into their files, which removes most of the mapping a translator has to do.
