# PRG Generic Synthesis-Workflow Ontology (draft v0.5)

> **Status:** draft for discussion. Small enough to iterate on, and general enough to describe every paper in [`Background Docs/`](../../Background%20Docs/README.md).
> **Companion documents:** [PLAN.md](PLAN.md) · [data rules](../rules/README.md).
> **Reference implementation:** the shared core schema [`schema/prg_eln.archive.yaml`](../../schema/prg_eln.archive.yaml) with one small extension per project ([P3HT](../../examples/p3ht-sis-preview/schema/prg_p3ht.archive.yaml), [SILICA](../../examples/silica-solgel/schema/prg_silica.archive.yaml)); NOMAD 2.0.1, §6.
>
> **What changed in v0.5:** the model is now implemented once for all projects and exercised by a manual and a robotic campaign. Issue, value provenance and Component amounts are implemented (§6.9); IDs cover every entry type (design choice 6).
>
> **What changed in v0.3–v0.4:**
> - **One standard.** Translated data use the same classes and validation as new data; there is no legacy status (§1).
> - **Unknown values are left blank**, like not-applicable ones; never a placeholder (§3.4).
> - **Simulations** are not modelled in detail. When needed, they follow NOMAD's own practices for computational data and are linked to experimental entries by reference (§3.3).

---

## 1. Design choices

1. **Few classes, generic parameters.** About fifteen core concepts. Chemistry-specific detail goes into typed fields in a *project extension*, or into generic **Parameters**.
2. **Core + project extensions.** The core (`PRGSample`, `PRGSynthesisRun`, `PRGMeasurement`, …) is shared. A project adds subclasses with its typed design variables (preview: `P3HTFilmSample`). A field moves into the core when two projects need it.
3. **Provenance backbone (PROV-O style).** Entities are generated and used by activities carried out by agents (people or robots).
4. **Template vs. instance.** A **Protocol** describes what should happen; a **SynthesisRun** records what did.
5. **Everything made in the lab is a Sample.** Stocks, intermediates, final materials, aliquots and controls are distinguished by `kind` and linked by `derived_from`.
6. **The system mints identity.** Every entry has an immutable lab ID; labels, old numbers, robot UUIDs, plate + well and file stems are **aliases**. The ID conventions are defined in [data rules](../rules/README.md#identifiers). Substances carry provenance fields: source type (purchased, synthesized in-house, gift, made on site), supplier product name, lot, grade, date received, received by, storage location, certificates, the synthesis run for in-house materials, and a provenance note.
7. **One standard for all data.** New records and records translated from existing data use the same classes, fields and validation. Translation fills what it can; what it cannot stays blank, and conflicts are recorded as issues. Nothing is guessed.
8. **Values carry provenance.** Each parameter records whether it was entered, parsed, robot-logged, a protocol default, or translated from existing records.
9. **Simulations use NOMAD's own model.** The PRG schema covers laboratory work. Occasional simulation results are documented with NOMAD's computational data model and linked to the related lab entries.
10. **Built on NOMAD base sections** (§5), as a schema package (YAML now, Python plugin later).

---

## 2. Concept overview

```mermaid
classDiagram
  direction LR
  class Campaign
  class Iteration
  class Decision
  class Protocol
  class SynthesisRun
  class Step
  class SampleSet
  class Sample
  class Substance
  class Container
  class Measurement
  class DataFile
  class Analysis
  class Instrument
  class Agent
  class Parameter
  class Alias
  class Issue

  Campaign "1" o-- "*" Iteration : contains
  Campaign "1" o-- "*" SampleSet : contains
  Iteration --> Decision : ends with
  Decision --> SampleSet : proposes next
  Protocol <.. SynthesisRun : instance_of
  SynthesisRun "1" *-- "*" Step : has_steps
  SynthesisRun --> SampleSet : generates
  SampleSet "1" o-- "*" Sample : members
  Step --> Substance : uses
  Step --> Sample : uses / acts_on
  Sample --> Sample : derived_from
  Sample --> Container : located_in
  Sample "1" *-- "*" Alias : also_known_as
  Measurement --> Sample : characterizes
  Measurement --> Instrument : performed_with
  Measurement "1" *-- "*" DataFile : produces
  Analysis --> DataFile : uses
  Analysis --> Sample : about
  SynthesisRun --> Agent : performed_by
  Measurement --> Agent : performed_by
  Step --> Parameter : has
  Sample --> Parameter : has
  Issue ..> Sample : flags any entry
```

Simulation entries, when present, are NOMAD computational entries outside this diagram, referenced from a Campaign, SampleSet or Measurement (§3.3).

---

## 3. Core concepts

Each concept's name in the preview schema is given in brackets.

### 3.1 Materials and things

| Concept | Definition | Key attributes (minimal core **bold**) | Paper examples |
|---|---|---|---|
| **Substance** [`PRGSubstance`] | An as-received chemical or biomolecule, identified down to the lot. | **name**, **supplier**, lot, catalog no., PubChem CID / CAS (auto-filled from a name), Mn and dispersity, regioregularity, sequence, isotopic labeling, certificates | HAuCl4; Z2 peptides; RRa-P3HT (Rieke 4007); deuterated chloroform |
| **Sample** [`PRGSample` + extension] | Any material prepared or handled in the lab. `kind` ∈ {stock, intermediate, final, aliquot, reference/control}. | **lab ID**, **kind**, label, aliases, composition (components with masses or fractions), design values, `derived_from`, location, status | Stock in TOP; a plate well; a heat-pressed P3HT/SIS film; lipid-coated silica → DNA-tethered → assembled; an H-cell aliquot |
| **SampleSet** [`PRGSampleSet`; `P3HTFilmDesignTable`] | Samples designed or made together, created from a **design table**. | **lab ID**, **members**, design table, purpose | 625-condition CdSe library; one OT-2 plate; the 17-film RRa-P3HT series |
| **Container** [preview: `PRGLocation` text fields] | Labware with addressable positions. | **ID/barcode**, **type**, design reference | 96-well plate; USAXS liquid holder; H-cell holder |

### 3.2 Laboratory activities

| Concept | Definition | Key attributes | Paper examples |
|---|---|---|---|
| **Protocol** [`PRGProtocol`] | Versioned template for a preparation. | **name**, **version**, step templates, design variables, code/hardware reference, SOP | OT2-DOE v1.1; OT2-ADT v1.0.0; radial 3-press v1.0 |
| **SynthesisRun** [`PRGSynthesisRun`] | One execution of a protocol. | **protocol + version**, **mode** ∈ {manual, robotic, hybrid}, **operator**, **start date**, samples, inputs, instruments, steps | Solution casting of 17 films; 3-press at 150 °C |
| **Step** [`PRGProcessStep`] | One action within a run. | **action** (§4.1), time or duration, temperature, parameters, **deviation** | "press 5 min at 150 °C"; "add Z2 at t = 5 min" |
| **Measurement** [`PRGMeasurement`; `ScatteringCurveMeasurement`] | Characterization of samples on an instrument. | **technique**, **instrument**, **samples** (+ holder position), **date**, mode, configuration, data files | Xeuss SAXS; USAXS; plate-reader UV-Vis; TR-SANS |
| **Analysis** [planned] | Computation that derives results from existing data. `kind` ∈ {reduction, fit, statistics/ML, visualization}. | **kind**, **inputs**, **software + version**, results | SasView fits; FPCA; SHAP; autophasemap |

### 3.3 Simulations (when needed)

Simulations are expected to be rare in this ELN, so the PRG schema does not model them. When one is uploaded:

- **Use NOMAD's practices for computational data.** Upload the code's native input and output files so NOMAD's parsers and normalizers create standard computational entries (method, system, results, workflow). For a code without a NOMAD parser, upload the files with a short description of code, version and inputs.
- **It is not a Sample, Measurement or Analysis.** It has no physical sample or material.
- **Link it** from the related laboratory entry (Campaign, SampleSet or Measurement) with a reference and a one-line note on the relation, for example "MC-DFM calculation compared with these SAXS curves".

Group examples: metadynamics MD (Lachowski 2023), HOOMD-blue particle dynamics and MC-DFM scattering calculations (Chiang 2025), nanoDDSCAT (Chiang 2024).

### 3.4 Campaign and decision layer

| Concept | Definition | Key attributes | Paper examples |
|---|---|---|---|
| **Campaign** [`PRGCampaign`] | Goal-directed study grouping runs, measurements and analyses (and references to any related simulations). | **title**, **goal**, sample sets, activities, related simulation entries, publications | "Morphology of RRa-P3HT / SIS films" |
| **Iteration** [planned] | One design → make → measure → learn cycle. | **index**, sets, measurements, analyses, Decision | Active-learning rounds (silver, npj gold) |
| **Decision** [planned] | Choice of what to do next, by an algorithm or a person. | **made_by**, inputs, model version, outputs, rationale | "SAXS on these 4 wells"; "next 12 compositions" |

### 3.5 Supporting concepts

| Concept | Definition | Key attributes |
|---|---|---|
| **Agent** | Person or robot that performed an activity. | name, ORCID / NOMAD user; robot ID + software version |
| **Instrument** [`PRGInstrument`] | Equipment, including robots and beamlines. | **ID**, **type**, manufacturer/model, configuration, calibration |
| **DataFile** | File produced or used by an activity. | **path/URI**, **checksum**, **level** ∈ {raw, reduced, derived}, format, storage location |
| **Parameter** [`PRGParameter`] | Named value for design variables, settings, conditions and results. | **name**, **value**, **unit**, role ∈ {design, fixed, observed, result}, **source** (§4.3) |
| **Alias** [`PRGAlias`] | Additional identifier. | **scheme** (§4.3), **value** |
| **Issue** [planned, on every entry] | A recorded problem: conflicting, undocumented or suspect information. | **kind** ∈ {conflict, undocumented, suspect}, **description**, affected field, values from each source, **status** ∈ {open, resolved}, resolution |
| **Publication** [NOMAD `PublicationReference`] | Paper or dataset DOI. | DOI (metadata auto-filled from CrossRef) |

**Blank values.** A field is left blank when its value is unknown or does not apply. Placeholders (0, "-", "n/a") are never used. Text fields may say "unknown", and the entry description can note what is missing (e.g., "original synthesis date not recorded").

*Preview examples:*
- The P3HT/SIS synthesis dates are blank, with a note in the description.
- The 30 min rest (table) vs 60 min cooling (paper) becomes an Issue of kind `conflict`.
- The "Align" column becomes an Issue of kind `undocumented`, with its values kept as a parameter.

---

## 4. Controlled vocabularies (starter lists, extensible)

### 4.1 Step actions
`dispense/add` · `mix/stir` · `transfer` · `dilute` · `wait/age` · `heat/anneal` · `cool` · `sonicate` · `irradiate` · `cast/coat/deposit` · `dry/evaporate` · `press` · `cut/stack` · `separate/wash/centrifuge` · `functionalize/attach` · `load` · `aliquot/sample` · `seal` · `other`

### 4.2 Measurement techniques
`UV-Vis absorbance` · `photoluminescence` · `fluorescence` · `plate-reader absorbance` · `SAXS` · `USAXS` · `WAXS` · `SANS` · `DLS` · `TEM` · `SEM` · `STEM` · `AFM` · `TGA` · `DSC` · `GPC` · `NMR` · `other` (map to CHMO terms later)

### 4.3 Other enumerations
- Sample `kind`: stock · intermediate · final · aliquot · reference/control
- Entry `status`: draft · complete
- Run `mode`: manual · robotic · hybrid
- Measurement `mode`: ex situ · in situ · time-resolved · operando
- DataFile `level`: raw · reduced · derived
- Parameter `role`: design · fixed · observed · result
- Parameter `source`: entered · parsed · robot log · protocol default · translated from existing records
- Alias `scheme`: legacy sample number · lab label · robot UUID · plate and well · file stem · facility ID · other
- Issue `kind`: conflict · undocumented · suspect
- Analysis `kind`: reduction · fit · statistics/ML · visualization

---

## 5. Mapping to NOMAD (verified in the preview with nomad-lab 2.0.1 unless marked)

| PRG concept | NOMAD base section | Verified | Notes |
|---|---|---|---|
| Substance | `PureSubstance` (+ `PubChemPureSubstanceSection`) | ✓ | PubChem fill; elemental composition from formula |
| Sample | `CompositeSystem` | ✓ | Components as `SystemComponent` references; composition needs masses |
| SampleSet | `Collection` (+ `TableData`) | ✓ (entry creation from table needs Oasis) | |
| Container | `Entity` | planned | Preview uses text fields |
| Protocol | `Entity` + `EntryData` | ✓ | |
| SynthesisRun / Step | `Process` / `ProcessStep` | ✓ | Samples → workflow outputs; steps → tasks |
| Measurement | `Measurement` (ELN record: sample, instrument, settings, files) | ✓ | Its result links to a standard data entry. Scattering: **NeXus NXcanSAS** file parsed by NOMAD's NeXus parser (pynxtools), shown in H5Web. Other techniques: tabular parser on text exports until a community format exists. |
| Analysis | `Analysis` / `AnalysisResult` | planned | |
| Instrument | `Instrument` | ✓ | |
| Campaign | `Experiment` | ✓ | Activities as steps; plus references to related simulation entries |
| Publication | `PublicationReference` | ✓ | CrossRef fill |
| Iteration, Decision | custom `Activity` | planned | |
| Issue | custom repeating subsection on a shared base section | planned | Searchable so open issues can be listed |
| Simulation (when needed) | NOMAD computational entries from its simulation parsers | not used yet | Not part of the PRG schema; referenced from lab entries |

External alignment (later): PROV-O, CHMO, ChEBI/PubChem, NeXus/NXcanSAS, QUDT.

---

## 6. Implementation notes for NOMAD 2.0.1

1. **References.** Use `../upload/archive/mainfile/<path>#data` for all references between entries, and also store the target's `lab_id`. The raw form (`../upload/raw/<path>#/data`) parses, but the NOMAD interface reports "Could not resolve the url" in reference fields and workflow links stay empty (both seen on central NOMAD). Only the schema is referenced in raw form: `m_def: ../upload/raw/schema/prg_eln.archive.yaml#SectionName`.
   - **Folder names:** do not name an upload folder `raw/`. NOMAD's NeXus viewer strips a leading `raw/` from file paths ("File not found"); the preview uses `instrument_data/`.
2. **Design-table fields.**
   - Store values in the template's units; tabular `unit:` conversion fails on scalar cells.
   - Use `str` with documented allowed values instead of `Enum`; enum values become numpy objects in table-created entries.
   - Empty cells stay empty (unknown or not applicable).
3. **Composition.** Derived from component masses only; fractions are stored but not converted.
4. **Dates.** An empty `datetime` is stamped with entry-creation time. Translated entries say in their description that the original date is unknown.
5. **Offline testing.** `nomad parse` resolves `../upload/raw/` relative to the mainfile; an Oasis resolves it from the upload root. Use `tools/validate_upload.py`. New-entry creation and cross-entry workflow assembly need a running Oasis.
6. **YAML vs Python.** YAML covers sections, forms, plots and table import. Header-based parsing, ID minting, composition from fractions, validation and search apps need a Python plugin.
7. **Standard data formats first.** NXcanSAS files must use UTF-8 string datasets (fixed-length bytes are ignored by the parser) and enumeration values exactly as defined (e.g. radiation `Fixed Tube X-ray`).
   Reduced SAS curves are written as **NXcanSAS** (NeXus application definition for reduced small-angle scattering data; supported by DAWN, SasView, Mantid). NOMAD parses them as their own entries with a standard viewer, and the ELN measurement's result references that entry. Raw exports stay alongside. Check `pynx inspect-appdef <NXdef>` for other techniques before inventing a custom layout.
8. **Workflows are written explicitly where NOMAD does not build them.**
   - `Process` fills only outputs, so the inputs of a synthesis run go in the entry's `workflow2.inputs`.
   - Measurement outputs come from `results`.
   - The campaign is an `Entity` with a hand-written `workflow2`, in which every task lists its inputs and outputs. This is because NOMAD's `Experiment` normalizer replaces the tasks with bare references, and the graph then shows unconnected boxes (seen on central NOMAD).
9. **Core and project schemas (since v0.5).** One core file holds every generic section; each project adds a small file whose sections extend core ones across files: `base_sections: ['../upload/raw/schema/prg_eln.archive.yaml#PRGSample', nomad.datamodel.metainfo.plot.PlotSection]` (PlotSection listed again because the NOMAD interface does not find plots inherited across files). Both files go into every upload. Generic pieces added to the core while translating the second project:
   - `PRGIssue` (kind, description, affects, status, resolution) on substances, samples, runs, measurements and campaigns;
   - `PRGComponent`: a `SystemComponent` with volume, volume fraction, mass concentration and `amount_source` (planned, dispensed, weighed, measured volume, derived, translated);
   - `translated from existing records` as a value source; `made on site` as a substance source;
   - measurements: aliases, background (name and file), data reduction, sample environment;
   - runs: `code_version` and `run_files`; sample sets: `design_files`; instruments: facility and time zone; campaigns: project code and `related_data` (DOIs/URLs of datasets, code and related simulations).
   - added with the CdSe translation (core v0.3, additive): `SpectroscopyMeasurement` + `SpectrumResult` (one entry per read, one result per sample; overview figure on the measurement and NeXus NXoptical_spectroscopy file, because figures in repeated sub-sections are not shown on the entry page; each sample entry also carries figures with its own spectra, labelled by read and preparation, written by the builder); `PRGAnalysis` (NOMAD `Analysis` with software, code reference, result files, parameters); `molar_concentration` on ingredients; `container`, `sample_preparation` and `dilution_factor` on measurements.
10. **Upload folders.**
    - At most about 100 entry files per folder (one folder per measurement, plate or run): NOMAD warns "many aux files in its directory" above that (seen with 134 and 625 files, not with 68). The validator enforces it.
    - Build uploads outside synced folders, or sync into them in place: deleting and recreating a folder in iCloud Drive or Dropbox makes "name 2.ext" copies, which become extra entries. The toolkit's builder and the upload client handle both.
11. **Campaign entry layout.** The workflow graph is on the campaign *entry's* page (current interface: `nomad-lab.eu/projects/<upload>/entries/<entry>`; classic interface: the entry's Overview tab), not on the upload/project page. In the classic interface the data card comes before the graph. Keep the campaign's data short (goal, project, README link, sample sets, publications, issues) and let `workflow2` carry the links to runs and measurements; a list of 137 activities hid the silica graph below the fold.
12. **Offline validation limits.** Two things only a server does: resolving a reference whose target itself references other entries (e.g. sample → stock → substance) and creating entries from a design table. The validator reports these as offline-only.

---

## 7. Coverage check against the 11 papers

| Paper | Mode | SampleSet / containers | Key steps | Measurements | Analyses | Simulations (if uploaded) |
|---|---|---|---|---|---|---|
| Lachowski 2022, peptide-gold | robotic (OT-2) | well-plate library × 7 peptides | dispense, mix, wait | UV-Vis, fluorescence, USAXS, TEM, SEM | FPCA | — |
| Politi 2023, CdSe | hybrid | 625 conditions, 96-well plates | dispense, sonicate, dilute, transfer | UV-Vis, PL, SAXS | McSAS, SHAP | — |
| Vaddi 2023, phase maps | — (reanalysis) | existing sets | — | existing SAXS | autophasemap | — |
| Lachowski 2023, timed gold | robotic (OT-2, timed) | 48-well plates | add at timed offsets, wait | UV-Vis, in situ SAXS, TEM, AFM, DLS | — | metadynamics MD |
| Chiang 2024, silver nanoplates | robotic (OT-2) | iterative plates | dispense, mix, wait | UV-Vis, SAXS, TEM, DLS | SasView, SHAP | nanoDDSCAT |
| **Scheiwiller 2024, P3HT/SIS** (in the preview) | manual | 17-film series | dissolve, cast, dry, press ×3, cut/stack, cool | SAXS, USAXS (preview); SANS, TGA, DSC (not yet) | SasView/bumps | — |
| Hilburg 2025, TR-SANS LNPs | manual | LNP formulations (H/D) | formulate, mix in situ | SAXS, SANS, TR-SANS, DLS | kinetic fits | — |
| Vaddi 2025, gold phase mapping | robotic | iterative plates | dispense, wait | UV-Vis, TEM | neural processes, BoTorch | — |
| **Pelkie 2025, sol–gel silica** (translated) | robotic/hybrid (Jubilee + AFL) | 68 vials, cartridges, well plate | prepare stocks, dispense, mix, age, load | SAXS, USAXS (translated); DLS, TEM (not yet) | SasView, SHAP | — |
| Chiang 2025, DNA bonds | hybrid | derivation chain | coat, functionalize, add bridge DNA, wait | SAXS, DLS, SEM-STEM | — | HOOMD-blue, MC-DFM |
| Benstead 2026, membrane diffusion | hybrid | H-cells → aliquot plates | irradiate, load, aliquot every Δt, dilute | plate-reader UV-Vis, SAXS | diffusion fits | — |

**Stress points still to test:**
- timing as a design variable
- measurements coupled to a process
- periodic aliquots
- derivation chains
- measurement-choice decisions
- isotopic contrast

**Shown in the translations:**
- supplier characterization attached to Substances (P3HT/SIS)
- multi-step manual processing with intermediates (P3HT/SIS)
- identity reconciliation during translation (both)
- stocks as samples made by a preparation run, robotic hybrid runs, lot-level substances, planned amounts (silica)
- lab and facility instruments in one campaign; header-linked vs table-linked files (silica)

---

## 8. Required fields (same for new and translated entries)

New entries are expected to fill these at the time. In translated entries they may be blank when the old records do not contain them; validation reports such gaps but accepts the entry.

| Entity | Required | Usually auto-filled |
|---|---|---|
| Sample | kind, design values from the template, container + position | lab ID, label, set, creator, date |
| SampleSet | design table or member list | lab ID, members |
| SynthesisRun | protocol + version, samples, operator, start date | steps from template or robot log |
| Step | action; timestamp (robot) or tick time (form) | defaults from protocol |
| Measurement | technique, sample, files | instrument settings parsed from headers |
| Analysis | inputs, software version | date, author |

Validation on save checks:
- required fields, with blanks reported
- no placeholders (0, "-", "n/a") in place of blanks
- units consistent with the template
- lab IDs present in new instrument files

---

## 9. Questions for review

**Settled:**
- `Sample.kind` is enough; stocks are not a separate class.
- Every well is a Sample.
- Robot UUIDs and old numbers are aliases.
- One standard for all data; unknown and not-applicable values are left blank.
- Simulations are rare and follow NOMAD's computational-data practices, referenced from lab entries.

**Still open:**
1. Container positions: full transfer history, or current location plus `transfer` steps?
2. Is `Iteration` needed separately from `SampleSet` when each iteration makes one set?
3. Which design variables move into the core (concentration, volume, temperature, time)?
4. Is the step-action list adequate (electrochemical, flow)?
5. Should relationships between lab entries be typed (e.g., sample "replicates" sample)?
6. Should Issue resolution need a second person, or can the author resolve their own?
