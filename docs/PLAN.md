# PRG Generic ELN for NOMAD Oasis: Plan (draft v0.5)

> **Status:** draft for discussion and iteration.
> **Companion documents:** [ONTOLOGY.md](ONTOLOGY.md) (data model) · [DATA_RULES.md](DATA_RULES.md) (the group's data standard).
> **Evidence base:** the 11 recent group papers in [`Background Docs/`](../Background%20Docs/README.md), and two campaigns translated and processed on NOMAD: a manual one ([`examples/p3ht-sis-preview/`](../examples/p3ht-sis-preview/README.md)) and a robotic one ([`examples/silica-solgel/`](../examples/silica-solgel/README.md)).
>
> **What changed in v0.5:**
> - **Made generic across projects** (§3.3). One shared core schema and Python toolkit for every project ([`schema/`](../schema/), [`tools/prg_eln/`](../tools/prg_eln/)); each project adds only a small schema extension and a translator or client. Adding a project: [NEW_PROJECT.md](NEW_PROJECT.md).
> - **IDs for every entry type** (D1), and a registry of project codes ([`schema/projects.yaml`](../schema/projects.yaml)).
> - **Issues and value provenance implemented** (ontology v0.4): open questions in the records are stored as issues on the entry, and amounts say whether they were planned, dispensed, weighed or translated.
>
> **What changed in v0.3–v0.4:**
> - **One standard for all data.** The two-track approach of v0.2 is dropped. Existing data are translated into the same standard as new data, as far as possible (§2).
> - **Unknown values are left blank** (§2).
> - **Simulations** are rare in this ELN. When needed they are documented following NOMAD's own practices for computational data and linked to the experiments they relate to; no custom simulation ontology (§4.4).
> - **Decisions agreed** (§9).

---

## 1. Purpose

Build an electronic laboratory notebook (ELN) layer for the Pozzo Research Group (PRG) that:

1. **Records synthesis and characterization as they happen**, for robotic, manual and mixed workflows, using one shared data model.
2. **Publishes into a NOMAD Oasis** (FAIRmat) as the system of record, so data are searchable, linked and ready to cite (DOI) without a separate cleanup effort at paper time.
3. **Costs the experimentalist less effort than the current practice** of spreadsheets, file names and notebooks. If it does not, it will not be used.

Out of scope for now: replacing instrument software or data-reduction pipelines, inventory and purchasing, and full automation of analysis.

---

## 2. One standard, applied to new and existing data

There is a single, preferred way to record data: the model in [ONTOLOGY.md](ONTOLOGY.md) and the rules in [DATA_RULES.md](DATA_RULES.md).

- **New work** is recorded to this standard as it happens, using templates, the Python client and instrument parsers, so most of the standard is met without extra typing.
- **Existing work** is **translated** into the same standard by converter scripts built on the shared toolkit (examples: [P3HT](../examples/p3ht-sis-preview/tools/build_upload.py), [SILICA](../examples/silica-solgel/tools/build_upload.py)). Translated entries use the same classes, fields, IDs and validation as new ones. Nothing is kept in a separate "legacy" format.

**When something cannot be recovered**, the translation does not guess:

| Situation | How it is recorded |
|---|---|
| The field does not apply (e.g., press temperature of an as-cast film) | **Left blank** |
| The value was never recorded or cannot be found (e.g., synthesis date of a 2023 film) | **Left blank** as well. Text fields may say "unknown"; a short note in the entry's description can explain what is missing. Never a placeholder such as 0. |
| Two sources disagree (e.g., 30 min rest in the table vs 60 min cooling in the paper) | Recorded as an **issue** on the entry, with both values; not silently resolved |
| An old identifier exists (sample number, label, well, robot UUID, file stem) | Kept as an **alias** of the newly issued lab ID |

Validation is the same for every entry. Missing required fields in translated entries are accepted and reported, so gaps stay visible without blocking the translation. New entries are expected to fill them at the time (rules R3 and R5).

**Adoption point.** New projects use the system from the start. In-flight projects adopt it at a natural boundary (the next plate, film batch or beamtime); their earlier data are translated. Which past campaigns are translated is decided by value (§9, Q9).

---

## 3. What we learned

### 3.1 From the 11 papers (requirements)

| Problem observed | Example from `Background Docs/` | How the standard addresses it |
|---|---|---|
| Data scattered across Zenodo, GitHub, journal ESI and "available on request" | TR-SANS (Hilburg 2025): no public data. P3HT/SIS: data only in an ESI zip. Silver nanoplates: GitHub only. | Data go to the Oasis during the work (R11); past data translated there |
| Sample identity is fragile | P3HT/SIS: #404 names different samples in different tables. Sol–gel: an SI table maps UUIDs to readable IDs. | ELN issues IDs (R1); old IDs kept as aliases |
| Sample ↔ data links live in file headers and file names | P3HT/SIS SAXS curves are linked only by a well code in the header | Lab ID in the instrument sample-name field (R2); converters match headers for past data |
| Sample tables and data files disagree | P3HT/SIS: 126 sample rows vs 106 SAXS curves | Measurement entries are created from files; mismatches become issues |
| "0" used to mean "not applicable" | P3HT/SIS: as-cast films at 0 °C | Blank, never a placeholder (R3) |
| Undocumented columns | P3HT/SIS "Align" column | Every column defined (R7); undefined legacy columns become issues |
| Process timing only in robot scripts | Timed peptide addition; 44–96 h aliquot schedules | Client logs steps with timestamps (R5) |
| Autonomous-loop provenance implicit | Silver nanoplates, npj gold phase maps | Iteration and Decision records |
| Archiving once, at publication | 1.2 GB and 2.4 GB zips assembled afterwards | Continuous upload; DOI from NOMAD at the end |
| Code and hardware versions archived separately | OT2-DOE, OT2-ADT, otto, Automation-Hardware | Runs reference protocol and code versions (R9) |
| Simulation results kept apart from the experiments they explain | Metadynamics MD (Lachowski 2023), HOOMD-blue and MC-DFM (Chiang 2025), nanoDDSCAT (Chiang 2024) | When uploaded, documented per NOMAD's computational practices and referenced from the related experimental entries |

The same skeleton recurs: substances → design table → samples in containers → screening → structural characterization → fitting/ML → (optionally) next conditions. Occasional simulations sit beside this skeleton and are linked to it by references.

### 3.2 From the P3HT/SIS preview on NOMAD 2.0.1 (implementation)

The preview ([`examples/p3ht-sis-preview/`](../examples/p3ht-sis-preview/README.md)) translated one published manual campaign into 51 entries. All 51 processed with NOMAD's own parser and normalizers, with no errors.

**NOMAD already gives us a lot.**
- The tabular parser reads instrument exports directly, and plot annotations show the curve.
- PubChem and CrossRef lookups fill substances and publications.
- Elemental composition is derived from formulas.
- References across entries work, workflow graphs are generated automatically, and custom quantities are searchable.

**Translation is feasible.** One script reconciled up to five identities per film and linked every curve to its sample. Most of the effort went into understanding the old table. That is the effort the standard removes for new work.

**NOMAD quirks to design around:**
1. Tabular unit conversion fails on single cells, so values are stored in the template's units.
2. Enum values from tables become numpy objects in newly created entries, so design-table columns are plain text.
3. Composition is derived only from component masses.
4. Entry creation from tables and campaign graph assembly need a running Oasis.

**Where YAML ends and Python begins.** A Python plugin is needed for:
- header-based instrument parsing
- ID minting
- composition from fractions
- validation
- search apps

**Dates.** NOMAD stamps entry-creation time when no date is given. Translated entries say in their description that the original date is unknown, so the stamp is not mistaken for the synthesis date.

### 3.3 From the second translation: robotic sol–gel silica (generality)

The automated silica campaign (Pelkie 2025) was translated with the same rules, core schema and toolkit as the manual P3HT/SIS films: 359 entries, from 6 substances (with lots) and 3 stock solutions to 68 robot-made samples, 68 synchrotron USAXS and 67 laboratory SAXS curves. Only two things had to be project-specific: six searchable design variables (a 70-line schema file) and the translator that knows where the records are. What the second project changed in the generic parts:

| Found with the silica data | Generic change |
|---|---|
| The same Xeuss, hot plate and supplier materials appear in both projects | Group-wide IDs for instruments, substances and protocols (`PRG_INS_…`, `PRG_SUB_…`, `PRG_PROT_…`); project-scoped IDs for runs, measurements, sets and campaigns (D1) |
| Robots dispense volumes; the robot table holds planned volumes, the (unarchived) log the dispensed ones | Components record volumes and say where an amount comes from: planned, dispensed, weighed, translated |
| Stocks (TEOS in ethanol, CTAB and F127 solutions) are made before the robot run | Stock = sample of `kind: stock` made by its own preparation run (D3, now exercised) |
| The robot notebook asks a person to re-home the robot and swap warm CTAB stock | `hybrid` mode is real and common |
| Paper and run-time record disagree (ammonia supplier) | The run-time record wins for the ID; the conflict becomes an issue |
| Lab SAXS headers carried the robot UUID; the beamline files only a cartridge well | R2 works where the lab ID reaches the instrument; facility data need the mapping captured at the beamline (Q11) |
| Instrument clocks in Seattle and Chicago | Each instrument records its time zone; timestamps are converted when read |
| Control-notebook, constants and design files explain the run | Runs and sample sets carry these files as produced (`run_files`, `design_files`) with the code version (R9) |
| Custom fields are searchable only within one upload (schema entry ID in the field name) | Cross-project search needs one shared schema: the Python plugin moves up in priority (Phase 2) |

---

## 4. Guiding principles

### 4.1 Low burden first (adoption is the main risk)

1. **The design table is the entry point.** One file creates the sample set, all samples, IDs and printable labels.
2. **Capture at the source.** Robots log their own steps; instrument files are linked to samples from IDs in their headers. People type only what no machine knows.
3. **Small required core, optional enrichment.** Gaps are flagged, not blocked.
4. **Templates and defaults; record deviations, not repetitions.**
5. **The system issues identifiers** and prints labels; it never reuses them.
6. **Meet people where they work:** spreadsheet template, Python/Jupyter client, NOMAD web forms, later a phone-friendly bench view.
7. **Give value back quickly:** sample-history pages, quick-look plots, search, one-click data package.
8. **Draft → complete,** checked at natural milestones.
9. **Rules only with tools.** Each rule in [DATA_RULES.md](DATA_RULES.md) ships with the template, client feature, parser or converter that makes it nearly free.

### 4.2 Best practice (FAIR) without extra typing

- Persistent IDs for samples, protocols, instruments and datasets; DOIs from NOMAD at publication.
- Provenance as entities, activities and agents (PROV-O style).
- Controlled vocabularies with free-text escape hatches.
- Community standards: NOMAD base sections, NeXus/NXcanSAS, PubChem/ChEBI, and NOMAD's computational data model for any simulation output.
- Version references for protocols, robot code and hardware.
- **Value provenance:** each value records whether it was entered, parsed, robot-logged, a protocol default or translated from existing records.

### 4.3 Robotic and manual parity

- One model, three execution modes: `manual`, `robotic`, `hybrid`. A robot is another agent that performs steps.
- Protocol (template) separate from run (what happened).
- Offline-tolerant capture: the client queues records and syncs later.

### 4.4 Simulations: prepared, not designed for

Simulations will rarely be uploaded to this ELN, so the model does not try to describe them. When one is needed:

- Follow **NOMAD's own best practices for computational data**: upload the simulation code's native input and output files so NOMAD's parsers and normalizers create standard computational entries (method, system, results, workflow). Where no parser exists for a code, upload the files with a short description of code, version and inputs.
- Do not describe a simulation as a sample, a measurement or an analysis. It has no physical sample.
- **Link it** to the related experimental entries (sample set, measurement, campaign) with a plain reference and a one-line note on the relation (e.g., "compared with these SAXS curves").

---

## 5. Architecture

```mermaid
flowchart LR
  subgraph Capture["Capture layer"]
    S[Design-table template<br/>CSV/XLSX]
    P[Python client<br/>robots + notebooks]
    W[NOMAD web ELN forms]
    F[Instrument parsers<br/>header → sample ID]
    T[Translators<br/>existing data → standard]
  end
  subgraph Oasis["NOMAD Oasis (system of record)"]
    SC[PRG schema plugin<br/>YAML now → Python package]
    U[(Uploads / entries)]
    SE[Search app, workflow graphs]
    DOI[Datasets + DOIs]
  end
  R[(Group storage<br/>large raw data)]
  S --> U
  P --> U
  W --> U
  F --> U
  T --> U
  F -. checksum + link .-> R
  SC --- U
  U --> SE
  U --> DOI
```

| Component | NOMAD provides (verified in preview) | We build |
|---|---|---|
| Schema | Base sections, YAML schema packages, ELN form annotations, display units, references | PRG core + per-project extensions, including issues; Python plugin once stable |
| Design-table import | Tabular parser: one new entry per row | Per-project templates (headers = schema names, units in names, blanks for unknown or not applicable) |
| Measurements | Tabular parser for text exports; plot annotations | Parsers that create measurements and link samples from header IDs; NXcanSAS export |
| Simulations (rare) | Computational data model, simulation parsers and workflows | Nothing up front; a reference from the related experimental entry when needed |
| Substances, publications | PubChem, CrossRef, elemental composition | Lot and certificate fields |
| Provenance | Automatic `workflow2` from runs, measurements and experiments | Iteration/Decision records |
| Identity | `lab_id` indexing | ID minting; label printing |
| Validation | — | One rule set for all entries; gaps in translated entries reported, not blocked |
| Existing data | — | Translators per campaign |
| Search | Custom quantities searchable | PRG search app (samples × measurements) |

Storage: reduced data and instrument text exports go into the Oasis. Very large raw data (detector images, multi-GB outputs) stay on group storage, referenced by path or URI plus checksum.

---

## 6. How it would feel to use

| Stage | Manual synthesis | Robotic synthesis | What the system records |
|---|---|---|---|
| **Plan** | Fill the design-table template | Same table feeds the robot | Protocol version, design variables |
| **Create** | Upload table → IDs → labels | Script uploads table or receives IDs | SampleSet, Samples, IDs, container positions |
| **Make** | Tick steps; note deviations | Client logs steps with timestamps | SynthesisRun, Steps, agents, substances/lots |
| **Measure** | Lab ID in the instrument's sample-name field | Loader writes lab ID into headers | Measurements linked to samples |
| **Analyze** | Notebook registers fits/models | Same | Analysis with inputs and code version |
| **Decide** (optional) | Rationale for the next set | Optimizer logs model state | Iteration, Decision |
| **Publish** | Select entries → dataset → DOI | Same | Citable package |

---

## 7. Roadmap

Each phase ends with a review before the next begins.

### Phase 0: Decisions and setup (current)
- **Done:** central NOMAD (2.0.1) used as the first test server via the `nomad-upload` skill. Docker Desktop installed for a local Oasis (first-run setup pending). Current status: [STATUS.md](STATUS.md).
- Get access to a test NOMAD Oasis; pin the NOMAD version.
- Settle the remaining open questions (§9).
- Review this plan, the ontology and the data rules with 3–4 group members spanning robotic, manual, beamline and computational work.

### Phase 1: Validate on an Oasis and translate three campaigns
- **Done:** P3HT/SIS translation (manual), now 85 entries with NXcanSAS curves and a campaign workflow split by condition; processed on central NOMAD.
- **Done:** sol–gel silica translation (robotic, lab + synchrotron), 359 entries, on the shared core schema and toolkit (§3.3).
- **Done:** ontology v0.4 in the schema: issues, translated-value provenance, amounts with their source.
- Still to confirm in the interface: forms, the campaign workflow graphs and the design-table route.
- Translate one more campaign with iterations and decisions: silver nanoplates (Chiang 2024) or CdSe (Politi 2023, hybrid, 625-sample library).
- Report the two tabular-parser issues to FAIRmat.
- Exit: each campaign's figures can be traced from data back to samples and protocol inside NOMAD.

### Phase 2: Tools and pilot
- Python plugin v0, starting from [`tools/prg_eln/`](../tools/prg_eln/) and [`schema/prg_eln.archive.yaml`](../schema/prg_eln.archive.yaml): one installed schema for all projects (cross-project search), ID minting, validation, Xeuss parser (header ID → sample link).
- Design-table templates for the pilot projects; label printing.
- Python client with an OT-2 integration example.
- Pilot with one active project (robotic + manual users) from its adoption point; measure burden.

### Phase 3: Instrument coverage
- Plate reader (UV-Vis/PL) and DLS parsers; NXcanSAS export.
- Beamtime support: proposal/facility metadata, bulk sample-to-measurement mapping.

### Phase 4: Campaigns, analysis and rollout
- Iteration/Decision records; code-version capture for analyses.
- Data-package export (NOMAD dataset + DOI, with code releases).
- Group-wide rollout and training; continue translating campaigns selected under Q9.

---

## 8. How we will know it works

- **Adoption:** share of new samples created through the system.
- **Burden:** time to register a 96-well plate run or a film batch (target: a few minutes); fields typed per sample beyond the design table (target: near zero).
- **Rule uptake:** share of new measurement files carrying a lab ID in the header (target: all).
- **Integrity:** zero ID collisions; every measurement file linked to a sample; required fields filled in new entries.
- **Translation:** person-hours per translated campaign (preview baseline: about one working session once the data are understood); share of required fields recovered vs left blank.
- **Reuse:** time to assemble a paper's data package (target: hours); one past campaign reanalyzed by someone other than its author.

---

## 9. Decisions

**Agreed:**

| # | Topic | Decision |
|---|---|---|
| D1 | ID scheme | Samples: `PRG_<PROJECT>_<descriptor>_<YYYYMMDD>`, e.g. `PRG_P3HT_RRa-01wt-150C_20230816`; the date is the day the sample was made; a `-2` suffix only if needed for uniqueness. Substances: `PRG_SUB_<substance>_<supplier>-<product>_<lot>`, e.g. `PRG_SUB_TEOS_Aldrich_WXBC2231V`, with unknown parts omitted. The same pattern covers every entry type (runs, measurements, sets, campaigns per project; instruments and protocols group-wide), listed in [DATA_RULES.md](DATA_RULES.md) R1. `<PROJECT>` is registered in [`schema/projects.yaml`](../schema/projects.yaml). Issued by the system. Robot UUIDs, old numbers, labels, wells and file stems are aliases. |
| D2 | Granularity | Every well is a Sample (created automatically from the design table). |
| D3 | Stock solutions | Samples with `kind: stock`. |
| D4 | Storage | Instrument text exports and reduced data in the Oasis; detector images and multi-GB outputs on group storage with checksums. |
| D5 | One standard | Existing data are translated into the standard as far as possible. Unknown and not-applicable values are left blank (never a placeholder). No separate track or format. |
| D6 | Simulations | Rare; not samples, measurements or analyses. When needed, documented with NOMAD's computational-data practices and linked to the related experimental entries. No custom simulation model for now. |

**Still open:**

| # | Question |
|---|---|
| Q7 | **Adoption point:** a group-wide date, or per project at its next natural boundary (proposed)? |
| Q8 | **Oasis hosting:** UW-hosted or FAIRmat-hosted; service accounts and tokens for robots. |
| Q9 | **Which past campaigns to translate?** Proposed criteria: data still in use, likely to be reanalyzed or combined, or needed for an upcoming paper or proposal. |
| Q10 | **Vocabulary ownership:** who curates step actions, techniques and alias schemes? |
| Q11 | **Facility data:** link beamline data by facility DOI or proposal number, or copy the reduced data? |
| Q12 | **Rule rollout:** which rules in [DATA_RULES.md](DATA_RULES.md) apply at adoption, and which wait for their tool? |

---

## 10. Main risks

| Risk | Mitigation |
|---|---|
| Users find it slower than spreadsheets | Design-table-first entry, auto-capture, few required fields; measure burden; drop rules that do not pay back. |
| Translating past data consumes the effort meant for new tools | Translate only selected campaigns (Q9); translators are scripts, not manual data entry; blanks instead of detective work. |
| Blanks hide missing information in new work | Validation reports blank required fields per entry and project; group meetings review them. |
| Rules ignored | Each rule ships with a tool; rule uptake is measured. |
| Over-engineered model | ~15 core concepts; project extensions only when needed; promote to the core when two projects need a field. |
| NOMAD version quirks | Pin the version; document workarounds; report upstream; isolate PRG logic in one plugin. |
| Robot or network failures lose records | Client queues locally and also writes logs to disk. |
| Large data overwhelm the Oasis | Reference-plus-checksum policy for large raw files. |
