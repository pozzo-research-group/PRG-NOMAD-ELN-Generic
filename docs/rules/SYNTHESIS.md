# Data rules: synthesis and sample preparation

> **For:** anyone who makes samples: by hand, with a liquid handler or robot, in a glovebox, at a beamline.
> **Builds on:** the [rules for all data](README.md) (G1–G9) and the [ID conventions](README.md#identifiers). This page adds what is specific to making things.
> **Other techniques:** [scattering](SCATTERING.md) · [spectroscopy](SPECTROSCOPY.md) · [microscopy](MICROSCOPY.md) · [other measurements](OTHER_TECHNIQUES.md).

## Rules

These add to the [rules for all data](README.md) (G1–G9), which already cover IDs, blanks, files, preparation for measurements, analyses, issues and uploading.

| # | Rule | Why |
|---|---|---|
| **SYN-1** | **Plan in a design table** before you make anything: one row per sample, one column per design variable with its unit, then IDs (G1). | The plan is fixed before results can bias it, and it becomes the sample records without retyping. |
| **SYN-2** | **Every ingredient is a registered chemical or a recorded stock.** Chemicals carry supplier, product, grade, lot, date received and storage; stock solutions are samples (`kind: stock`) made in their own preparation run. | Purity, lot and stock age are frequent hidden variables; a recipe that points to exact bottles and stocks can be reproduced and debugged. |
| **SYN-3** | **Record amounts as delivered**, with units, and say whether each is planned, weighed, dispensed (robot log) or measured. | Composition, yield and error estimates need real amounts; a target is not a measurement. |
| **SYN-4** | **Record the procedure as steps, at the time**: action, order, start time, duration, temperature, atmosphere, mixing, tool, vessel. Follow a versioned protocol and write down only the deviations (G7). | Order of addition, timing and temperature routinely change outcomes; times written later are guesses; deviations explain outliers. |
| **SYN-5** | **Record the conditions that are easy to forget**: atmosphere (air, N2, glovebox), humidity when relevant, vessel and scale, stirring or sonication settings, light exposure. | They are rarely varied on purpose, so rarely written down, yet they decide reproducibility between labs and years. |
| **SYN-6** | **Robots keep their own record**: control script or notebook and its version, input tables, deck layout, configuration and the **execution log** go with the run. | The log is the only true record of what a robot did, when, and with which volumes. |
| **SYN-7** | **A new sample for each stage that matters**: intermediates that are measured, stored or used separately get their own ID and a `derived_from` link. Steps that only lead on to the next one stay steps of a run. | Measurements must point to the material actually measured; the provenance chain stays explicit without inventing samples nobody handled. |
| **SYN-8** | **Work-up is part of synthesis**: washing, centrifugation, purification, drying and yield are steps of the run (or a separate run if done later). | Purification changes the material; yields and losses are results in their own right. |
| **SYN-9** | **Containers have IDs too**: record positions as container + position (`PLATE-0012:C4`). | Positions such as "C4" repeat on every plate and holder; only container + position identifies one place through transfers and storage. |
| **SYN-10** | **Record storage and age**: where a sample is kept, under what conditions, and when it is measured relative to synthesis. | Many materials age, aggregate or degrade; the time between synthesis and measurement is often a variable. |
| **SYN-11** | **Label controls and replicates** (`kind: reference/control`, replicate in the descriptor). | Reproducibility and baselines can only be assessed if they can be found. |

## What to record

| Level | Synthesis run | Each sample |
|---|---|---|
| **Required** | protocol + version, date, operator, mode (manual / robotic / hybrid), instruments, steps (or protocol default), inputs (chemicals, stocks, parent samples) | ID, kind, design values, ingredients with amounts and their source, container + position |
| **Recommended** | atmosphere, temperature profile, mixing, deviations, robot files and log, code version | yield, appearance, storage location and conditions, aliases (robot UUID, well), notes |

Units: SI or common lab units stated in the column header (`temperature_C`, `time_min`, `volume_uL`, `concentration_M`). Chemicals are named so PubChem can identify them (the substance entry fills formula and identifiers).

## Files and formats

Measurement formats are in [Standard formats](FORMATS.md). For synthesis records:

- **Design table** (the campaign workbook, [SPREADSHEET.md](../SPREADSHEET.md)): the plan and the record of samples.
- **Robot files as produced**: script/notebook, input CSV, constants/configuration, deck layout, log. Never only a summary.
- **Notebook pages**: scans or photos of the relevant pages when they explain the run ([Keep your laboratory notebook](README.md#keep-your-laboratory-notebook)).

## In NOMAD (schema)

| Concept | Section | Status |
|---|---|---|
| Chemical (bottle/lot) | `PRGSubstance` | available |
| Stock, intermediate, final sample, control | `PRGSample` (+ project section with design variables) | available |
| Ingredient with amount | `PRGComponent` (mass, volume, molar or mass concentration, fractions, `amount_source`) | available |
| Procedure template | `PRGProtocol` with `PRGProcessStep` templates | available |
| Execution | `PRGSynthesisRun` (steps, deviation, `run_files`, `code_version`, issues) | available |
| Robot step log parsed into timed steps | client | planned |

## Why it matters

Synthesis records are what turn a result into a reproducible recipe. Recorded in a structured way, they also become training data: compositions, conditions and outcomes from many campaigns can be combined to map synthesis spaces, which is only possible when every project records them the same way.
