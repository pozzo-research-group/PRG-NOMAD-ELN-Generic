# PRG data rules

> **For:** everyone who makes or measures samples, and agents writing entries; new and translated data alike. New? Read [START_HERE.md](../START_HERE.md) first.
> Technique pages add what is specific: [synthesis](SYNTHESIS.md) · [scattering](SCATTERING.md) · [spectroscopy](SPECTROSCOPY.md) · [microscopy](MICROSCOPY.md) · [other techniques](OTHER_TECHNIQUES.md) · [standard formats](FORMATS.md).

## Rules for all data

| # | Rule | Why |
|---|---|---|
| **G1** | **Give every sample its ID before you make it** ([format](#identifiers)). Never reuse or renumber. Labels, robot UUIDs and well positions become aliases. | A permanent ID links a sample to every measurement, analysis and paper. |
| **G2** | **Put the ID where the instrument records it** (sample-name field, header or file name). If it cannot be, upload the position-to-ID list with the data. | Files that carry the ID link themselves; plate maps reconstructed later contain errors. |
| **G3** | **Leave unknown or not-applicable values blank**, never 0, "-" or "n/a". Units go in column headers; define every column. | A placeholder is read as a real value. |
| **G4** | **Standard format first:** upload each measurement in the community format NOMAD reads, next to the original file ([FORMATS](FORMATS.md), including the fallback). | Standard files are read, plotted and searched without custom code; originals keep everything else. |
| **G5** | **One read of many samples is one measurement**, with one result per sample; preparation (dilution, cell, substrate) goes on the measurement, not a new sample. **Each sample's entry shows its own data.** | Anyone can open a sample and see everything measured on it. |
| **G6** | **Derived values come from an analysis entry** naming inputs, method, software and version; per-sample values are also written to the sample. Models and simulations whose files NOMAD cannot parse are analyses too; inputs without an entry (other datasets, literature, PLUMED-NEST) are named by DOI or URL. | A number is only as good as its method. |
| **G7** | **Record deviations, conflicts and open questions as issues**; never resolve them silently. | An undocumented conflict cannot be checked later. |
| **G8** | **Upload as you go**, after each batch, session or beamtime, into the campaign's one **living upload**. Never delete and rebuild it. Each update is a **version** (`versions.yaml` next to the README, `tools/new_version.py`): what changed, when, and the core schema version it was built with. | Records are most complete right after the work; links stay valid; a published project names the schema version it needs. |
| **G9** | **Keep a project README** ([template](../templates/PROJECT_README.md)): goals, approach, design space, what sample names mean. | Readers need context before numbers make sense. |
| **G10** | **Use the group's words:** core entry types only. Every design variable, condition and result is a parameter: a **quantity** from [`schema/parameters.yaml`](../../schema/parameters.yaml) (molar concentration, temperature, diameter), its **subject** (HAuCl4, particles; a chemical by its label in [`schema/substances.yaml`](../../schema/substances.yaml), a model term without the model's symbols: `Porod term`) and a **condition** if needed (press 2, 300–340 nm), with unit, uncertainty and method. No term or chemical fits: add a general one (never rename one). | One quantity, one name: a variable is found in every project. |

**Your notebook still matters:** keep dated observations, surprises and failed attempts there (group and university policy). Write lab IDs in the notebook and the notebook page in NOMAD; anything that changes how data should be read also goes into NOMAD as an issue (G7).

## Identifiers

Parts are separated by underscores; hyphens only inside a part. Add `-2` to a descriptor only if an ID would otherwise repeat.

| Entry | Pattern | Example | Scope |
|---|---|---|---|
| Sample (incl. stocks, intermediates) | `PRG_<PROJECT>_<descriptor>_<YYYYMMDD>` (day made) | `PRG_SILICA_T2.9-N7.2-E26-C2.6-F1.4_20250329` | project |
| Run | `PRG_<PROJECT>_RUN_<descriptor>_<YYYYMMDD>` (day started) | `PRG_P3HT_RUN_heat-press-150C_20230816` | project |
| Measurement | `PRG_<PROJECT>_<TECHNIQUE>_<descriptor>_<YYYYMMDD>` | `PRG_CDSE_UVVIS_r2-plate3_20220504` | project |
| Analysis | `PRG_<PROJECT>_ANALYSIS_<descriptor>_<YYYYMMDD>` | `PRG_CDSE_ANALYSIS_optical-peaks_20220526` | project |
| Sample set | `PRG_<PROJECT>_SET_<descriptor>` | `PRG_SILICA_SET_Sobol-batch-APS-2025-03` | project |
| Campaign | `PRG_<PROJECT>_CAMP_<descriptor>` | `PRG_P3HT_CAMP_RRa-P3HT-SIS-films` | project |
| Substance | `PRG_SUB_<substance>_<supplier>-<product>_<lot>` (omit unknown parts; `<substance>`: the chemical's registry label) | `PRG_SUB_TEOS_Aldrich_WXBC2231V` | group |
| Instrument | `PRG_INS_<descriptor>` | `PRG_INS_Xeuss-3.0` | group |
| Protocol | `PRG_PROT_<descriptor>_v<version>` | `PRG_PROT_mesoporous-silica-Jubilee-batch_v1.0` | group |

- **`<PROJECT>`**: a registered code, 4–16 capitals or digits ([`schema/projects.yaml`](../../schema/projects.yaml)).
- **Descriptor = what distinguishes the sample** (composition or processing), never a batch counter: `RRa-05wt-150C`, `Cd0.05-Se0.1-OA0.25-OAm0.125-r2`. Mark replicates and controls (`-r2`, `-ctrl1`). Explain it in the project README.
- **Reuse group-wide IDs** (`PRG_SUB_`, `PRG_INS_`, `PRG_PROT_`) when the item is already registered.
- **Undated items** (old data) take the latest documented date of the same campaign at or before them, else the campaign's earliest documented date, with an issue saying so.
- IDs are minted and checked by [`tools/prg_eln/ids.py`](../../tools/prg_eln/ids.py) and the validator.

## Translated (old) data

| Situation | Do this |
|---|---|
| No date | As for undated items above |
| Sources disagree | Prefer the record made at the time (robot file, instrument header); a `conflict` issue with both values |
| Amounts planned, not logged | `amount_source: planned`; an issue if the log is lost |
| Undocumented column | Keep it as a parameter (quantity `legacy column`, subject = column header) with an `undocumented meaning` issue |
| Values only in a publication (tables, text) | Parameters with source `literature` and the table in `method` |
| Sample already in another project's upload | Record it again with that lab ID as an alias (scheme `lab ID in another upload`); references stay within an upload |
| File belongs to no sample | Keep it unlinked; list it in a campaign issue |
| Placeholders ("0", "nan", "unknown") | Leave blank |
| Missing axis or metadata recoverable from sibling files | Use it, plus an issue saying where it came from |
| Data not available (paper says "on request") | No upload until the data are obtained |

Not asked: hand-cleaning old data, fields beyond the small required core, or any rule without a tool that makes it easy.
