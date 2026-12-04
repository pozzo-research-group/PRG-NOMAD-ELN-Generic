# Implementation preview: P3HT/SIS film series on NOMAD

A working preview of the PRG generic ELN ([docs/dev/PLAN.md](../../docs/dev/PLAN.md), [docs/dev/ONTOLOGY.md](../../docs/dev/ONTOLOGY.md)) built for one real workflow: the RRa-P3HT / SIS heat-pressed film series from Scheiwiller, Mata & Pozzo, *Soft Matter* 2024 ([10.1039/d4sm00495g](https://doi.org/10.1039/d4sm00495g)). This workflow is manual synthesis followed by lab SAXS and USAXS.

In the terms of the plan, this is a **translation** example: an existing, published campaign brought into the group's single data standard as far as the old records allow. Legacy identifiers are kept as aliases and nothing is invented; what the records leave open is stored as **issues** on the entries (rest-time conflict, undocumented "Align" column, unknown synthesis dates). The problems it surfaced are the reasons for the rules in [docs/DATA_RULES.md](../../docs/DATA_RULES.md).

It shares the core schema ([`schema/prg_eln.archive.yaml`](../../schema/prg_eln.archive.yaml)) and toolkit ([`tools/prg_eln/`](../../tools/prg_eln/)) with every other project; a robotic project built the same way is [examples/silica-solgel](../silica-solgel/README.md).

The data product is a **NOMAD upload**. Every entry was processed by NOMAD's own parser and normalizers (`nomad-lab` 2.0.1): **85/85 entries, 0 errors, 0 warnings** ([validation_summary.json](validation_summary.json)).

## What is here

| Path | What it is |
|---|---|
| [`workbook/P3HT_campaign.xlsx`](workbook/P3HT_campaign.xlsx) | **The campaign as a student would have recorded it**, one workbook for `tools/prg_batch.py build` ([docs/SPREADSHEET.md](../../docs/SPREADSHEET.md)); made from the published records by [`workbook/make_workbook.py`](workbook/make_workbook.py). It produces the same samples and IDs as the translator below. |
| [`project/README.md`](project/README.md) | **The project introduction** (overview, goals, approach, design space, sample-name legend, known issues). Copied to `README.md` at the root of the upload and linked from the campaign entry. |
| [`schema/prg_p3ht.archive.yaml`](schema/prg_p3ht.archive.yaml) | Project schema: `P3HTFilmSample` (extends the core `PRGSample` with the design variables) and `P3HTFilmDesignTable`. Everything else comes from the shared core. |
| [`schema/design_table_template.csv`](schema/design_table_template.csv) | Header row of the design-table template for this project. |
| `upload/` (generated, not in git) | **The NOMAD upload**, written by `tools/build_upload.py` (see Reproduce): 3 substances, 3 instruments, 1 protocol, 17 samples + 13 intermediate cast films, 1 sample set, 4 synthesis runs, 20 SAXS/USAXS measurements with their `.dat` files and NXcanSAS curves, 1 campaign, 2 schema files, the project README. The current copy is in NOMAD (see [STATUS](../../docs/dev/STATUS.md)). |
| [`design-table-upload/`](design-table-upload/) | Alternative route: a design-table entry plus its CSV. On an Oasis, NOMAD's tabular parser creates the 17 sample entries itself (cannot be checked offline). |
| [`tools/build_upload.py`](tools/build_upload.py) | Translator: normalizes the legacy ESI tables, mints lab IDs, keeps legacy IDs as aliases, links each instrument file to its sample from the file header, records issues, and writes all entries with the shared toolkit. |
| [`../../tools/validate_upload.py`](../../tools/validate_upload.py) | Shared validator: lint (IDs, references, folder names), NOMAD processing of every entry, parser check for other files. |
| [`tools/export_preview_data.py`](tools/export_preview_data.py), [`preview/`](preview/) | Builds the visual preview (`preview/index.html` + `data.json`) from the processed archives. |

## How the ontology maps onto this workflow

```mermaid
flowchart LR
  S1[RRa-P3HT<br/>PRGSubstance] --> R1
  S2[PS-PI-PS<br/>PRGSubstance] --> R1
  S3[Chloroform<br/>PRGSubstance + PubChem] --> R1
  P[Protocol v1.0<br/>PRGProtocol] -.-> R1 & R2
  R1[Solution casting<br/>PRGSynthesisRun, manual] --> X[17 film samples<br/>P3HTFilmSample]
  R2[Radial 3-press at 110/150/250 °C<br/>3 × PRGSynthesisRun] --> X
  X --> M[16 SAXS + 4 USAXS<br/>ScatteringCurveMeasurement]
  I[Xeuss 3.0 / D16 press / hot plate<br/>PRGInstrument] -.-> R2 & M
  C[Campaign<br/>PRGCampaign + DOI] -.groups.-> R1 & R2 & M
```

## NOMAD features used

| Feature | Used for | Status |
|---|---|---|
| YAML schema package on base sections | All 15 sections extend `CompositeSystem`, `PureSubstance`, `Collection`, `Process`/`ProcessStep`, `Measurement`, `Experiment`, `Instrument`, `Entity` | verified |
| ELN annotations | Edit components and display units (°C, Å) | verified (forms render on Oasis) |
| Tabular parser on raw instrument files | `ScatteringCurveMeasurement.data_file` reads q, I, σ straight from the XSACT `.dat` export | verified |
| `PlotSection` / `plotly_graph_object` | Log-log I(q) plot on every measurement | verified |
| Tabular parser, `multiple_new_entries` | Design table → one sample entry per row | mapping and first file verified; entry registration needs Oasis |
| `PubChemPureSubstanceSection` | Chloroform filled from its name (CID 6212, CAS, InChI, masses) | verified |
| `PublicationReference` | Campaign publication filled from the DOI via CrossRef | verified |
| Elemental composition | P3HT repeat unit C10H14S → searchable elements | verified |
| References + `lab_id` | Every link uses `../upload/raw/<file>#/data` and also carries the target's `lab_id` | verified |
| Automatic `workflow2` | Runs → outputs, steps → tasks, measurements → inputs, campaign → 24 task references | verified; campaign graph fills on Oasis |
| `results.eln` + search quantities | Names, lab IDs, methods, sections, and every custom quantity (`data.press_temperature`, …) | verified locally; search UI on Oasis |

## v0.6: shared core and toolkit (2026-12-03)

Rebuilt on the shared core schema and toolkit used by all projects (no change to what the entries say):

- The schema is split into the shared core and this project's `prg_p3ht.archive.yaml`.
- Every entry type has an ID: runs `PRG_P3HT_RUN_heat-press-150C_20230816`, measurements `PRG_P3HT_SAXS_RRa-01wt-150C_20230816`, set `PRG_P3HT_SET_RRa-P3HT-SIS-series`, campaign `PRG_P3HT_CAMP_RRa-P3HT-SIS-films`, instruments `PRG_INS_Xeuss-3.0`, protocol `PRG_PROT_heat-pressed-blend-film-radial_v1.0`.
- Issues are recorded on entries; components say their amounts were translated from existing records.
- Measurement times are converted from the Xeuss clock (Seattle) to UTC; v0.5 had treated them as UTC.

Validated offline (85/85). Central NOMAD upload `rnmTjDs9QTyEGOgeOEffaQ`: **85/85 entries successful**, no warnings. Superseded since by v0.7 (`SCae7mfrS02QjOTpa7FbWQ`: project README, slimmer campaign entry); v0.5 and v0.6 were deleted.

## Naming convention (since v0.5)

- **Samples:** `PRG_<PROJECT>_<descriptor>_<YYYYMMDD>`, e.g. `PRG_P3HT_RRa-01wt-150C_20230816`. The legacy records hold no synthesis dates, so the ID date is the series' earliest documented date (first SAXS measurement, 2023-08-16), and each entry's description says so.
- **Substances:** `PRG_SUB_<substance>_<supplier>-<product>_<lot>`, e.g. `PRG_SUB_RRa-P3HT_RiekeMetals-4007`. Each records its provenance (source type, supplier product, provenance note), and lot, date received and storage where known.

## Tested on central NOMAD

Uploaded with the `nomad-upload` skill (`.claude/skills/nomad-upload/`) as a private, unpublished upload on central NOMAD 2.0.1. Results:

- **51/51 entries processed successfully**, with no errors or warnings, all by the archive parser.
- **Search:** custom quantities are indexed for search (40 on a sample, e.g. `data.cp_weight_percent`, `data.kind`, `data.aliases.*`).
- **Data and lookups:** SAXS curves and plots are present; PubChem and CrossRef lookups ran.
- **Workflows:** runs list their samples as workflow outputs, and measurements list them as inputs.
- **Reference form:** references that need processed content (the campaign workflow) use `../upload/archive/mainfile/<path>#data`.

### v0.2 (2026-12-03): NXcanSAS data and an explicit workflow

After the v0.1 review, the campaign graph showed unconnected boxes and the scattering curves did not display well. v0.2 changes:

- **Scattering data in the NeXus standard.** Each XSACT `.dat` is converted to **NXcanSAS** (now [`tools/prg_eln/nxcansas.py`](../../tools/prg_eln/nxcansas.py), written with h5py). NOMAD parses these files with its NeXus parser (pynxtools 0.16.0 on central NOMAD) as 20 additional entries and shows them in the H5Web viewer. Each ELN measurement keeps sample, instrument and settings, and its result (`ScatteringCurveResult`) links to the NXcanSAS entry. The `.dat` is kept as produced.
- **Explicit workflow.** The campaign is now an `Entity` with a hand-written `workflow2`: substances → casting run → samples → measurements → curves, 24 tasks each with inputs and outputs. The casting run also lists its substances as inputs.
- **Result:** central NOMAD upload `qWIwOmBfSISYGdNPSip_bw`, **71/71 entries successful** (51 archive + 20 NeXus), with all workflow links resolved. v0.1 (`7Rd1JOr0Qc2pfVoaq3GKzQ`) is kept for comparison.

### v0.3 (2026-12-03): fixes after reviewing v0.2 in the NOMAD interface

| Problem seen in the interface | Cause | Fix |
|---|---|---|
| NeXus viewer: "File not found: 'saxs/150C/…nxs'" | The viewer strips a leading `raw/` from file paths, and our folder was named `raw/` | Instrument files moved to `instrument_data/` |
| NeXus Entry card empty ("no value") | Strings written as fixed-length bytes, which pynxtools skips | UTF-8 string datasets; radiation value from the NXcanSAS enumeration (`Fixed Tube X-ray`). Entries now show as "CanSAS Experiment" |
| "Could not resolve the url ../upload/<id>/raw/…" on references | The interface cannot resolve raw-form references | All references between entries use `../upload/archive/mainfile/<path>#data` |
| Graph only partly connected | Pressed films were outputs of both the casting run and a press run, so press runs had no inputs | 13 **intermediate** cast-film samples (e.g. `PRG_P3HT_RRa-01wt-150C-castfilm_20230816`, `kind: intermediate`, from the published protocol). Chain: casting run → cast film → press run → pressed film (`derived_from`) → measurement → curve |

Central NOMAD upload `UOinpi6BRTWZ-34X4XpyFg`: **84/84 entries successful** (64 archive + 20 NeXus), no warnings.

### v0.4 (2026-12-03): campaign workflow split by condition

The campaign's top level is the casting run plus four nested sub-workflows: **As cast**, **Pressed 110 °C**, **Pressed 150 °C** and **Pressed 250 °C**. Each is a NOMAD `Workflow` used as a task, containing that condition's press run (if any) and measurements. Each takes its films as inputs and gives its curves as outputs. The 150 °C group also holds the SIS control and the four USAXS curves.

Central NOMAD upload `UjJLxTTiTsircaeoB1T39Q` (deleted 2026-12-03, superseded by v0.5): 84/84 entries successful. One substance entry first failed with a transient server-side duplicate-key error and was fixed by re-sending the file.

## Findings from building it

- **One film, many identities.** For example, `PRG_P3HT_RRa-01wt-150C_20230816` was SAXS table #452, USAXS table #404, `CF_RRa_1_3p_150`, `1wtp_RRa_60kDa_150_SIS` and well `Overnight_Run:C4`. All are kept as aliases of one minted ID.
- **NOMAD 2.0.1 tabular quirks**, with workarounds:
  1. `tabular: unit:` conversion fails on scalar cells. Design quantities are stored in the template's units (°C, min).
  2. Enum values from a table are written as numpy objects into newly created entries. Design-table columns are plain `str` with the allowed values documented.
- **Legacy data issues surfaced, not hidden.** The legacy table writes "0 °C" for as-cast films, which the template now leaves empty. The table's 30 min rest conflicts with the paper's 60 min cooling, so it is recorded as a step `deviation`. The undocumented "Align" column is kept as a labelled parameter.
- **Composition from mass fractions** does not produce a film's elemental composition (NOMAD needs component masses). Recording weighed masses, or a small Python normalizer, would enable it.
- **Unknown dates are left empty.** The ESI has no synthesis dates, so NOMAD stamps entry-creation time on runs and samples. Measurement times come from the instrument headers.
- **Local vs Oasis paths.** `nomad parse` resolves `../upload/raw/` relative to each file's own folder, while an Oasis resolves it from the upload root. `validate_upload.py` pins the context to the upload root to match the Oasis.
- **Not verified offline:** whether table-created entries resolve to the project schema on an Oasis. Check this first when trying the design-table route.

## Reproduce

```bash
# environment: nomad-lab 2.0.1 + pynxtools 0.16.0 + libmagic (see docs/dev/STATUS.md)
ESI="../../Background Docs/2024_SoftMatter_Scheiwiller_P3HT-SIS-Elastomer-Blends"
python tools/build_upload.py "$ESI/data/RSC-ESI-d4sm00495g1_RawData" "$ESI/supplementary/Scheiwiller2024_ESI_d4sm00495g2.pdf" upload
python ../../tools/validate_upload.py upload /tmp/processed
python tools/export_preview_data.py upload /tmp/processed preview/data.json
```

## Next steps toward a working system

1. **Try it on a real Oasis.** Confirm forms, search, workflow graphs and the design-table route.
2. **Move from a YAML schema to a Python plugin package**, adding:
   - an XSACT `.dat` parser that matches files automatically and links them to samples by header (well or sample name), which removes the build step for measurements;
   - normalizers that mint `PRG-…` lab IDs and compute composition from fractions;
   - a custom search app (dashboard) for samples and measurements.
3. **Export reduced scattering data as NeXus NXcanSAS** (`pynxtools`) for interoperability.
4. **Apply the same core to a robotic workflow:** done for the sol–gel silica campaign ([examples/silica-solgel](../silica-solgel/README.md)); next, a client that logs steps from the robot while it runs.
