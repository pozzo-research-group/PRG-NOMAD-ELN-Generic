# PRG data rules (draft v0.3)

> **For:** everyone in the group who makes, measures or simulates.
> **Applies to:** all data in the group's ELN. New work follows these rules as it is recorded. Existing data are translated into the same form by converter scripts, as far as the old records allow; anything that cannot be recovered is left blank (see R3). There is one standard, not an old one and a new one ([PLAN.md](PLAN.md) §2).
> **Principle:** a rule is adopted only together with the tool that makes it easy. "Tool" says what does the work for you; "When" says whether the rule applies at your project's adoption point or once its tool exists.

Every rule comes from a real problem met while reconstructing the data behind the group's recent papers ([`Background Docs/`](../Background%20Docs/README.md), [P3HT/SIS preview](../examples/p3ht-sis-preview/README.md)).

## The rules

| # | Rule | Why (what went wrong before) | Tool | When |
|---|---|---|---|---|
| **R1** | **Get IDs from the ELN before you make the samples.** Never reuse or renumber an ID. Your own labels are welcome, as extras. | One P3HT/SIS film had five identities, and #404 meant different films in different tables. | Design-table upload mints IDs `PRG_<PROJECT>_<descriptor>_<YYYYMMDD>` (e.g. `PRG_P3HT_RRa-01wt-150C_20230816`) and prints labels. | At adoption |
| **R2** | **Put the lab ID where the instrument records it:** sample-name field, header or file name. | SAXS curves were linked to samples only by a well code that repeated across plates. | Instrument parsers read the ID and attach the file to the sample. | At adoption (Xeuss first) |
| **R3** | **Plan in the design-table template**, one row per sample and units in the column name (`press_temperature_C`). **Leave a cell blank when the value is unknown or does not apply.** Never use 0, "-" or "n/a" as a placeholder. | "0 °C" was recorded for films that were never pressed; synthesis dates are simply missing. | Per-project template; validation flags placeholders. | At adoption |
| **R4** | **Containers have IDs too.** Record positions as container ID + position (`PLATE-0012:C4`). | Well C4 existed on several plates and holders. | Container entries and labels; template columns `holder`, `position`. | When labels are printed |
| **R5** | **Record when things happen, at the time:** run start dates and step times. | No synthesis dates survive for the P3HT/SIS films; timed additions lived only in robot scripts. | Client step logging; form timestamps. | At adoption |
| **R6a** | **Name and document every source material.** Each substance gets an ID `PRG_SUB_<substance>_<supplier>-<product>_<lot>` and records its provenance: supplier, product, lot, date received, who received it, storage, and certificates. For in-house materials, link the run that made it. | A sample's composition only means something if its ingredients can be traced to a specific bottle or batch. Lot-to-lot differences (molecular weight, dispersity, purity) often explain results. | Substance entries; PubChem fills identifiers from the name. | At adoption |
| **R6** | **Record amounts as measured** (weighed masses, dispensed volumes), not only derived fractions. | Fractions alone don't let NOMAD compute composition, and they hide weighing errors. | Template columns for masses/volumes; robot logs volumes. | At adoption |
| **R7** | **Every column has a definition.** If a column's meaning isn't written down, document it or leave it out. | An "Align" column in a published sample table has no documented meaning. | Template header comments; schema descriptions. | At adoption |
| **R8** | **Keep instrument output as produced** (raw and reduced) and attach it to its entry; don't rename away the ID. | Data were assembled into zips at publication time, separated from their samples. | Parsers and client upload files as produced; large files referenced with checksums. | With each parser |
| **R9** | **Reference the protocol and code version** for every run and analysis (protocol version, git tag or Zenodo DOI). | Robot code and hardware were archived separately from the data they produced. | Protocol entries; the client records script and code versions. | With the client |
| **R10** | **Write down deviations and conflicts; don't resolve them silently.** | The table gives a 30 min rest; the paper says 60 min cooling. Nobody now knows which is right. | `deviation` on steps; issues on entries. | At adoption |
| **R11** | **Upload as you go:** at the end of each run, measurement session or beamtime. | Datasets of 1.2 and 2.4 GB were rebuilt after publication; some data are only "available on request". | Client and Oasis upload; NOMAD dataset + DOI at the end. | At adoption |
| **R12** | **If you upload a simulation** (rare), upload the code's native input and output files so NOMAD documents it as a computational entry, and reference it from the related lab entry with a one-line note. It is not a sample, measurement or analysis. | MD, particle-dynamics and scattering-calculation results sat in separate folders with no link to the experiments they explain. | NOMAD's simulation parsers; a reference field on lab entries. | When needed |

## What we are *not* asking

- **No hand-cleaning of old data.** Translators convert selected past campaigns into this standard. You may be asked to confirm a few values; anything nobody knows stays blank.
- **No fields beyond the small required core.** Everything else is optional and can be added later.
- **No fixed notebook style.** Free-text notes and rich text are always allowed.
- **No new rules without a tool.** If a rule costs you time and its tool doesn't exist yet, say so and it waits.

## Checklist for your next batch

1. Pick the protocol and fill the design-table template, leaving blanks for unknown or not applicable (R3, R6, R7).
2. Upload it, then print labels (R1, R4).
3. Make the samples; tick steps or let the robot log them; note deviations (R5, R9, R10).
4. Measure with the lab ID in the sample-name field (R2).
5. Upload files and the run at the end of the session (R8, R11).
6. Uploading a simulation (rare)? Use NOMAD's native support for the code's files and link it from the related lab entry (R12).
