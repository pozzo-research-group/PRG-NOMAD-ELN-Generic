# Rules: synthesis and sample preparation

> Adds to the [rules for all data](README.md) (G1–G10). For anyone making samples by hand, robot or both.

| # | Rule |
|---|---|
| **SYN-1** | **Plan in a design table** first: one row per sample, one column per design variable with its unit; IDs before synthesis (G1). |
| **SYN-2** | **Every ingredient is a registered chemical or a recorded stock.** Chemicals are named by their label in `schema/substances.yaml` (G10) and carry supplier, product, grade, lot, date received, storage. Stocks are samples (`kind: stock`) made in their own run. |
| **SYN-3** | **Record amounts as delivered**, with units, and their source: `weighed`, `dispensed` (robot log), `measured`, `planned`, `derived` or `translated`. Values taken from a publication carry source `literature`. |
| **SYN-4** | **Record the procedure as steps, at the time** (action, order, time, duration, temperature, atmosphere, mixing). Follow a versioned protocol; record only deviations (G7). |
| **SYN-5** | **Record easily forgotten conditions**: atmosphere, humidity when relevant, vessel and scale, stirring or sonication settings, light. |
| **SYN-6** | **Robots keep their own record**: control script or notebook and version, input tables, deck layout, configuration, execution log, attached to the run. |
| **SYN-7** | **A new sample for each stage that matters**: intermediates that are measured, stored or used separately get an ID and `derived_from`; transient stages stay steps. |
| **SYN-8** | **Work-up is part of synthesis**: washing, purification, drying and yield are steps (or a later run). |
| **SYN-9** | **Containers have IDs**: positions are container + position (`PLATE-0012:C4`). |
| **SYN-10** | **Record storage and age**: where and how a sample is kept, and time between synthesis and measurement. |
| **SYN-11** | **Label controls and replicates** (`kind: reference/control`, replicate in the descriptor). |
| **SYN-12** | **Closed loops record their decisions**: each iteration is a sample set; the analysis that chose the next one carries a decision (`decision(...)`: action, sample set, decided by algorithm or person, rationale such as the acquisition function). |

## What to record

| | Run | Each sample |
|---|---|---|
| **Required** | protocol + version, date, operator, mode (manual/robotic/hybrid), instruments, steps, inputs | ID, kind, design parameters (G10), ingredients with amounts and source, container + position |
| **Recommended** | atmosphere, temperatures, deviations, robot files and log, code version | yield, appearance, storage, aliases, notes |

Units in headers (`temperature_C`, `volume_uL`, `concentration_M`). **Chemical identity:** a name PubChem finds (`pubchem_name`); otherwise `smiles`; polymers `bigsmiles` (one `{...}` per block, e.g. `{[][$]CC([$])c1ccccc1[]}`); peptides, peptoids, DNA and RNA `sequence`, `sequence_type`, `sequence_modifications` (e.g. `N-terminal myristoyl`). Formula, molar mass and a 2D drawing follow from these.

**Files:** the campaign workbook; robot files as produced (script, input CSV, configuration, log), never only a summary; notebook scans when they explain the run.

**Schema:** `PRGSubstance`, `PRGSample` (design variables as parameters, G10), `PRGComponent`, `PRGProtocol`/`PRGProcessStep`, `PRGSynthesisRun` (`run_files`, `code_version`).
