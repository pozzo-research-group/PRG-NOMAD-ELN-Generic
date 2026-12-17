# Data model

> The schema is the source of truth: [`schema/prg_eln.archive.yaml`](../../schema/prg_eln.archive.yaml) (version and checksums in [`schema/shared_upload.yaml`](../../schema/shared_upload.yaml)) and the quantity terms in [`schema/parameters.yaml`](../../schema/parameters.yaml). Projects have no schema files of their own (the former project schemas are in git history before 2026-12-10). Plan: [PLAN.md](PLAN.md); rules: [docs/rules](../rules/README.md).

## Design choices

1. **Few classes, structured parameters** (G10): about fifteen core concepts, no project sections. A design variable, condition or result is a `PRGParameter`: `quantity` (term from `schema/parameters.yaml`), `subject` (a chemical by its label in `schema/substances.yaml`), `condition`, optional `statistic`, value, unit, uncertainty, method and provenance; `name` joins them (`radius of particles (mean, volume-weighted)`). New materials and techniques reuse the terms, so one search covers every project.
2. **Additive core:** a parameter becomes a typed field when a second project filters on it in the browser (so far `PRGSample.total_volume`); terms are added, never renamed.
3. **Provenance (PROV-O style):** runs and measurements, carried out by people or robots, use and generate samples. A protocol says what should happen, a run what did.
4. **Everything made is a sample** (stock, intermediate, final, aliquot, control), distinguished by `kind` and linked by `derived_from`. The system mints IDs; other names are aliases.
5. **Data in standard files** (NeXus); entries hold the context and link to them. Values carry their `source`.

## Concepts and sections

| Concept | Section (NOMAD base) | Key fields |
|---|---|---|
| Substance | `PRGSubstance` (`PureSubstance`) | name, supplier, product, lot, grade, received, storage; structure in `pure_substance` (formula, SMILES, molar mass, InChI, CAS, PubChem CID; homopolymers: repeat unit), `bigsmiles` (polymers) and `sequence`, `sequence_type`, `sequence_modifications` (peptide, peptoid, DNA, RNA); polymers: `number_average_molecular_weight` (Mn), `dispersity`; other properties (e.g. Mw) as parameters in `properties`; a 2D drawing of the structure in `figures` |
| Sample | `PRGSample` (`CompositeSystem`, `PlotSection`) | lab ID, kind, `total_volume`, parameters, components, `derived_from`, location, aliases, issues, figures |
| Ingredient | `PRGComponent` (`SystemComponent`) | mass, volume, mass/molar concentration, fractions, `amount_source` |
| Sample set | `PRGSampleSet` (`Collection`) | members, design files |
| Container position | `PRGLocation` (text) | holder, position |
| Instrument | `PRGInstrument` (`Instrument`) | name, facility, time zone |
| Protocol | `PRGProtocol` | name, version, step templates, reference |
| Run | `PRGSynthesisRun` (`Process`) with `PRGProcessStep` | protocol, mode, operator, date, steps, deviations, `run_files`, `code_version` |
| Measurement | `PRGMeasurement` (`Measurement`) | technique, instrument, samples, container, preparation, dilution, files, settings (`parameters`), `figures`, `nexus_files` + `nexus_definition` (any NeXus standard), `sample_results` |
| Scattering | `ScatteringCurveMeasurement` + `ScatteringCurveResult` | wavelength, distance, background, reduction, `nexus_file` → NXcanSAS; conditions of each curve in `values` |
| Spectroscopy | `SpectroscopyMeasurement` + `SpectrumResult` | range, excitation, plate type, overview figure, `nexus_file` → NXoptical_spectroscopy; one result per sample or per spectrum of a series, its conditions in `values` |
| Per-sample result (any technique) | `PRGSampleResult` | sample, position, files, values |
| Analysis | `PRGAnalysis` (`Analysis`) | inputs, software, `code_reference`, parameters, result files, `figures` (model predictions, maps, fits), `decisions` (`PRGDecision` → the sample set proposed or selected next, or stop) |
| Campaign | `PRGCampaign` (`Entity` + explicit `workflow2`) | goal, project, README, sample sets, publications, related data; `upload_version`, `schema_version` (+ SHA-256, schema upload) and `versions` (v0.9) |
| Issue | `PRGIssue` (on every entry type) | kind, description, affects, status, resolution |
| Parameter, alias | `PRGParameter`, `PRGAlias` | quantity, subject, condition, statistic, name, value or text, unit, uncertainty, method, role, source, term IRI / scheme, value |

Closed loops: each iteration is a sample set; the analysis that chose it carries a `PRGDecision`. Simulations: NOMAD computational entries when NOMAD parses the code's files, otherwise analyses (G6). Not implemented: containers as entities, typed microscopy, electrochemistry and simulation sections, references between uploads (a sample in two projects is recorded twice, linked by alias).

Vocabularies (techniques, step actions, kinds, sources, issue kinds, statistics) are the enums in the core schema; quantity terms are in `schema/parameters.yaml`. Extend them there.

## Required fields

New entries fill these; translated entries may leave them blank when the records lack them (the gap is visible, not blocking).

| Entry | Required |
|---|---|
| Sample | lab ID, kind, design parameters, container + position |
| Run | protocol + version, samples, operator, start date |
| Measurement | technique, instrument, sample(s), files, standard-format file where one exists |
| Analysis | inputs, software and version or code reference |

## NOMAD implementation notes

Tested on NOMAD 2.0.2 (central NOMAD); server and upload behaviour: [upload skill](../../.claude/skills/nomad-upload/SKILL.md).

1. **References:** `../upload/archive/mainfile/<path>#data` (+ the target's `lab_id`). Only `m_def` uses the raw form `../upload/raw/schema/<file>#Section`; raw-form references do not resolve in the GUI.
2. **Shared schema upload** ([`schema/shared_upload.yaml`](../../schema/shared_upload.yaml)): entries use the core in another upload, `m_def: ../uploads/<id>/raw/schema/prg_eln.archive.yaml#<Section>`, so a field has one search key in every upload (the key includes the entry's section, hence core sections only). A section extending the core names it the same way (`../upload/` resolves in the entry's own upload) and lists `PlotSection` again, or `figures` do not render. A schema change needs every dependent upload reprocessed.
3. **Figures:** figures in repeated sub-sections are not shown, so multi-sample measurements (spectroscopy) carry an overview figure in their own `figures` and the builder writes each sample's plots and thumbnails into the sample. No string `template` in plotly layouts. Plot annotations on unit arrays log a harmless "truth value … ambiguous" warning; we avoid them.
4. **NeXus:** UTF-8 strings and exact enumeration values; each `.nxs` becomes its own entry ("<Definition> Experiment", H5Web). The ELN measurement links it via `nexus_file` (typed measurements) or `nexus_files` + `nexus_definition`.
5. **Workflows:** `Process` fills only outputs, so run inputs go in `workflow2.inputs`. The campaign is an `Entity` with a hand-written `workflow2` (NOMAD's `Experiment` normalizer breaks the graph); nested workflows group tasks. The graph shows on the campaign entry page; keep the campaign data short.
6. **Folders:** at most ~100 entry files per folder; no folder named `raw/` (H5Web strips it).
7. **Dates:** an empty `datetime` is stamped with upload time, so unknown dates are recorded as issues.
8. **Elements** come from component masses or a substance formula only.
9. **Unknown fields are ignored silently** (e.g. `parameters` on a substance, whose sub-section is `properties`); the validator reports them.
10. **Search:** a parameter's name and value are separate search items, so name+value conditions are paired in Python (`search(params=...)`).

## Open modelling questions

1. Container transfers: full history, or current location plus `transfer` steps?
2. Which parameters become typed core fields for browser filtering (`total_volume` so far)?
3. Should relations between lab entries be typed (e.g. "replicates")?
4. Elements for samples made from volumes or molar concentrations (needs masses or a normalizer).
5. Shared entries across uploads: one inventory upload for substances, instruments and protocols (and samples used by two projects), referenced as `../uploads/<id>/archive/mainfile/…`; today each upload holds its own copy under the same group-wide lab ID.
