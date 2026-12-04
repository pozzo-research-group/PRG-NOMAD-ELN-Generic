# PRG data rules

> **For:** everyone in the group who makes or measures samples. New to this? Read [START_HERE.md](START_HERE.md) first.
> **This page is the single reference** for the rules and the ID conventions; other documents link here.
> The same rules apply to every project and to old data translated into the system; anything that cannot be recovered stays blank.

## The rules

Each rule comes from a real problem in the group's past data. The last column says what helps you **today**; *planned* means the tool does not exist yet. A rule whose tool is missing costs you time, so say so and it can wait.

| # | Rule | Why | Help available now |
|---|---|---|---|
| **R1** | **Give every sample its ID before you make it** ([format below](#identifiers)). Never reuse or renumber. Your own labels, robot UUIDs and well positions are kept as aliases. | One film once had five names, and "#404" meant different films in different tables. | The workbook build mints IDs from run date and sample label ([SPREADSHEET.md](SPREADSHEET.md)). *Planned:* labels. |
| **R2** | **Put the ID where the instrument records it**: sample-name field, header or file name. At a facility that cannot take it, upload the position-to-ID list with the data. | Files that carry the ID link themselves; files that carry only a well code need detective work. | Type it at the instrument. *Planned:* parsers that attach files by ID. |
| **R3** | **Plan in a design table**: one row per sample, units in the column names (`press_temperature_C`), **blank when unknown or not applicable**, never 0, "-" or "n/a". | "0 °C" was recorded for films that were never pressed. | Campaign workbook (`prg_batch.py template`); the build rejects placeholders. |
| **R4** | **Containers have IDs too**; record positions as container + position (`PLATE-0012:C4`). | Well C4 existed on several plates. | Template columns `holder`, `position`. *Planned:* labels. |
| **R5** | **Record when things happen, at the time**: run dates, step times. | No synthesis dates survive for one published series. | Run entries; instruments record their time zone. *Planned:* robot step logging. |
| **R6** | **Record amounts as delivered** (weighed, dispensed), and say whether a value is planned or measured. | Fractions alone hide weighing errors and don't give NOMAD a composition. | `amount <ingredient> [unit]` columns and `amount_source` in the workbook. |
| **R6a** | **Record every chemical down to the lot**: supplier, product, lot, grade, date received, storage. Stock solutions are samples made from these chemicals. | Lot-to-lot differences often explain results. | Substance entries; PubChem fills identifiers. |
| **R7** | **Every column has a definition.** If its meaning isn't written down, document it or leave it out. | A published table has an "Align" column nobody can explain. | Schema field descriptions; project README. |
| **R8** | **Keep instrument files as produced** (raw and reduced) with their entries; add the standard format (NXcanSAS for SAXS/SANS). | Data assembled into zips at publication lose their links. | NXcanSAS converter in `tools/prg_eln`. |
| **R9** | **Reference the protocol and code version**, and keep a robot run's own files (notebook, sample table, settings, **log**). | A robot's dispense log was lost; only planned volumes survive. | Run entries hold code version and run files. |
| **R10** | **Write down deviations and conflicts**; don't resolve them silently. | A table says 30 min rest, the paper 60 min cooling; nobody knows which. | Step deviations; issues on every entry. |
| **R11** | **Upload as you go**, to the campaign's one living upload (after each batch, session or beamtime). Never delete and rebuild it. | Datasets rebuilt after publication; "available on request". | `prg_batch.py build` then `nomad_client.py add`; NOMAD web upload; Claude Code. |
| **R12** | **Simulations (rare):** upload the code's native files so NOMAD parses them, and link them from the related lab entry. | Simulations sat in folders with no link to their experiments. | NOMAD's simulation parsers. |
| **R13** | **Keep a project README** ([template](templates/PROJECT_README.md)): overview, goals, approach, and what your sample names mean. | Readers need the context before the numbers make sense. | The template; builds put it in every upload. |

## Identifiers

An ID has parts separated by underscores; hyphens appear only inside a part. Add `-2` to the descriptor only if an ID would otherwise repeat.

| Entry | Pattern | Example | Scope |
|---|---|---|---|
| Sample (including stocks) | `PRG_<PROJECT>_<descriptor>_<YYYYMMDD>` (day made) | `PRG_SILICA_T2.9-N7.2-E26-C2.6-F1.4_20250329` | project |
| Substance | `PRG_SUB_<substance>_<supplier>-<product>_<lot>` (omit unknown parts) | `PRG_SUB_TEOS_Aldrich_WXBC2231V` | group |
| Run | `PRG_<PROJECT>_RUN_<descriptor>_<YYYYMMDD>` (day started) | `PRG_P3HT_RUN_heat-press-150C_20230816` | project |
| Measurement | `PRG_<PROJECT>_<TECHNIQUE>_<descriptor>_<YYYYMMDD>` (day measured) | `PRG_P3HT_SAXS_RRa-01wt-150C_20230816` | project |
| Sample set | `PRG_<PROJECT>_SET_<descriptor>` | `PRG_SILICA_SET_Sobol-batch-APS-2025-03` | project |
| Campaign | `PRG_<PROJECT>_CAMP_<descriptor>` | `PRG_P3HT_CAMP_RRa-P3HT-SIS-films` | project |
| Instrument | `PRG_INS_<descriptor>` | `PRG_INS_Xeuss-3.0` | group |
| Protocol | `PRG_PROT_<descriptor>_v<version>` | `PRG_PROT_mesoporous-silica-Jubilee-batch_v1.0` | group |

- **`<PROJECT>`** is a registered code of 2–8 capitals or digits (list: [`schema/projects.yaml`](../schema/projects.yaml)). Ask Lilo for one.
- **The descriptor says what distinguishes the sample**, its composition or processing, never a batch counter: `RRa-05wt-150C` (5 wt% RRa-P3HT, pressed at 150 °C); `T2.9-N7.2-E26-C2.6-F1.4` (TEOS, ammonia, ethanol in vol%; CTAB, F127 in mg/mL). Mark replicates and controls (`-ctrl1`). Explain the code in your project README.
- **Group-wide entries are shared** across projects: use the existing `PRG_SUB_…`, `PRG_INS_…` or `PRG_PROT_…` ID if the item is already registered.
- **Old data without dates** use the earliest documented date, with an issue saying so.

## What we are *not* asking

- No hand-cleaning of old data; anything nobody knows stays blank.
- No fields beyond the small required core; the rest is optional.
- No fixed notebook style; free-text notes are always welcome.
- No new rule without a tool that makes it easy.
