# Data model (v0.6)

> The schema is the source of truth: [`schema/prg_eln.archive.yaml`](../../schema/prg_eln.archive.yaml) (core v0.4) plus one small file per project ([P3HT](../../examples/p3ht-sis-preview/schema/prg_p3ht.archive.yaml), [SILICA](../../examples/silica-solgel/schema/prg_silica.archive.yaml), [CDSE](../../examples/cdse-sonochem/schema/prg_cdse.archive.yaml)). Tested on NOMAD 2.0.1 and 2.0.2. Plan: [PLAN.md](PLAN.md); rules: [docs/rules](../rules/README.md).

## Design choices

1. **Few classes, generic parameters**: about fifteen core concepts; project-specific variables are typed fields in a project section, anything else a `PRGParameter`.
2. **Core + project extensions**: a field moves into the core when a second project needs it; core changes are additive.
3. **Provenance (PROV-O style)**: samples are generated and used by runs and measurements carried out by people or robots.
4. **Protocol vs run**: a protocol says what should happen, a run records what did.
5. **Everything made is a sample**: stocks, intermediates, finals, aliquots, controls, distinguished by `kind` and linked by `derived_from`.
6. **The system mints IDs**; other identifiers are aliases.
7. **One standard** for new and translated data: blanks for unknown, issues for conflicts, nothing guessed.
8. **Values carry provenance** (`source`, `amount_source`).
9. **Standard data files** (NeXus) hold measured data; ELN entries hold context and link to them.

## Concepts and sections

| Concept | Section (NOMAD base) | Key fields |
|---|---|---|
| Substance | `PRGSubstance` (`PureSubstance`) | name, supplier, product, lot, grade, received, storage, PubChem |
| Sample | `PRGSample` + project section (`CompositeSystem`, `PlotSection`) | lab ID, kind, design values, components, `derived_from`, location, aliases, issues, figures |
| Ingredient | `PRGComponent` (`SystemComponent`) | mass, volume, mass/molar concentration, fractions, `amount_source` |
| Sample set | `PRGSampleSet` (`Collection`) | members, design files |
| Container position | `PRGLocation` (text) | holder, position |
| Instrument | `PRGInstrument` (`Instrument`) | name, facility, time zone |
| Protocol | `PRGProtocol` | name, version, step templates, reference |
| Run | `PRGSynthesisRun` (`Process`) with `PRGProcessStep` | protocol, mode, operator, date, steps, deviations, `run_files`, `code_version` |
| Measurement | `PRGMeasurement` (`Measurement`) | technique, instrument, samples, container, preparation, dilution, files, `sample_results` |
| Scattering | `ScatteringCurveMeasurement` + `ScatteringCurveResult` | wavelength, distance, background, reduction, `nexus_file` → NXcanSAS |
| Spectroscopy | `SpectroscopyMeasurement` + `SpectrumResult` | range, excitation, plate type, overview figure, `nexus_file` → NXoptical_spectroscopy; one result per sample |
| Per-sample result (any technique) | `PRGSampleResult` | sample, position, files, values |
| Analysis | `PRGAnalysis` (`Analysis`) | inputs, software, `code_reference`, parameters, result files |
| Campaign | `PRGCampaign` (`Entity` + explicit `workflow2`) | goal, project, README, sample sets, publications, related data |
| Issue | `PRGIssue` (on every entry type) | kind, description, affects, status, resolution |
| Parameter, alias | `PRGParameter`, `PRGAlias` | name, value, unit, role, source / scheme, value |

Not yet implemented: Container as an entity, Iteration and Decision (autonomous loops), typed microscopy and electrochemistry sections. Simulations are NOMAD computational entries referenced from lab entries, not PRG sections.

Vocabularies (techniques, step actions, kinds, sources, issue kinds) are the enums in the core schema; extend them there.

## Required fields

New entries fill these; translated entries may leave them blank when the records lack them (the gap is visible, not blocking).

| Entry | Required |
|---|---|
| Sample | lab ID, kind, design values, container + position |
| Run | protocol + version, samples, operator, start date |
| Measurement | technique, instrument, sample(s), files, standard-format file where one exists |
| Analysis | inputs, software and version or code reference |

## NOMAD 2.0.1 implementation notes

1. **References:** `../upload/archive/mainfile/<path>#data` (+ the target's `lab_id`). Only `m_def` uses the raw form `../upload/raw/schema/<file>#Section`; raw-form references do not resolve in the GUI.
2. **Cross-file schemas:** project sections use `base_sections: ['../upload/raw/schema/prg_eln.archive.yaml#PRGSample', nomad.datamodel.metainfo.plot.PlotSection]`. `PlotSection` must be listed again, or the GUI cannot render `figures`.
   **Shared schema upload** (tested 2026-12-09; [`schema/shared_upload.yaml`](../../schema/shared_upload.yaml)): entries may use a schema in another upload, `m_def: ../uploads/<id>/raw/schema/<file>#<Section>`; then a field has the same search key in every upload. Inside that upload, project schemas must name the core as `../uploads/<id>/raw/schema/prg_eln.archive.yaml#…` (`../upload/` resolves in the entry's upload). A search key includes the entry's own section, and a schema change needs every dependent upload reprocessed.
3. **Figures:** figures in repeated sub-sections are not shown, so multi-sample measurements (spectroscopy) carry an overview figure in their own `figures` and the builder writes each sample's plots and thumbnails into the sample. No string `template` in plotly layouts. Plot annotations on unit arrays log a harmless "truth value … ambiguous" warning; we avoid them.
4. **NeXus:** UTF-8 strings and exact enumeration values; each `.nxs` becomes its own entry ("<Definition> Experiment", H5Web). The ELN measurement links it via `nexus_file`.
5. **Workflows:** `Process` fills only outputs, so run inputs go in `workflow2.inputs`. The campaign is an `Entity` with a hand-written `workflow2` (NOMAD's `Experiment` normalizer breaks the graph); nested workflows group tasks. The graph shows on the campaign entry page; keep the campaign data short.
6. **Folders:** at most ~100 entry files per folder; no folder named `raw/` (H5Web strips it).
7. **Dates:** an empty `datetime` is stamped with upload time, so unknown dates are recorded as issues.
8. **Tabular parser:** values in template units; `str` instead of `Enum`; elemental composition only from component masses.
9. **Offline validation** cannot resolve two-level references or create tabular entries; the server does.
10. **Search:** project fields are searchable only within one upload until the schema is a plugin on an Oasis.

## Open modelling questions

1. Container transfers: full history, or current location plus `transfer` steps?
2. Is `Iteration` needed separately from `PRGSampleSet`?
3. Which design variables move into the core (concentration, temperature, time)?
4. Should relations between lab entries be typed (e.g. "replicates")?
5. Elements for samples made from volumes or molar concentrations (needs masses or a normalizer).
