# Plan: PRG generic ELN on NOMAD (v0.6)

> Data model: [ONTOLOGY.md](ONTOLOGY.md) · rules: [docs/rules](../rules/README.md) · current state: [STATUS.md](STATUS.md). Evidence: the 11 group papers in [`Background Docs/`](../../Background%20Docs/README.md) and three translated campaigns (P3HT, SILICA, CDSE).

## Purpose

1. Record synthesis and characterization as they happen, for manual, robotic and hybrid work, with one data model for every project.
2. Use NOMAD (central now, a group Oasis later) as the system of record: searchable, linked, citable without cleanup at paper time.
3. Cost students less effort than spreadsheets, file names and notebooks do today. If it does not, it will not be used.

Out of scope: replacing instrument software or reduction pipelines, inventory, full automation of analysis.

## Principles

- **One standard** for new and old data. Old records are translated into the same model; what cannot be recovered stays blank and conflicts become issues.
- **Low burden:** the campaign workbook is the entry point; machines capture what they know; small required core; every rule ships with a tool.
- **Community standards:** NOMAD base sections, NeXus application definitions, PubChem; versioned protocols and code; value provenance.
- **Robotic and manual parity:** one model, run modes manual / robotic / hybrid; protocol (template) separate from run (what happened).
- **One core for all projects:** shared schema, quantity terms and toolkit; a project adds only its README, parameters (from the shared terms) and, for old data, a translator.

## Architecture

| Part | NOMAD provides | We provide |
|---|---|---|
| Schema | base sections, YAML schema packages, references, plots | core `schema/prg_eln.archive.yaml` in one shared schema upload + quantity terms `schema/parameters.yaml`; later a Python plugin |
| Capture | web ELN forms, tabular parser | campaign workbook → upload (`tools/prg_batch.py`); translators for old data |
| Measurements | NeXus parser with H5Web | NXcanSAS and NXoptical_spectroscopy writers, plate-reader readers, per-sample figures |
| Provenance | `workflow2` and its graph | explicit campaign workflows; issues; analyses with code references |
| Quality | — | `tools/validate_upload.py` |
| Upload | API | `nomad-upload` skill and client (living uploads) |

Large raw data (detector images, multi-GB) stay on group storage with path and checksum.

## Decisions

| # | Decision |
|---|---|
| D1 | One ID convention for every entry type, issued by the system; project codes are 4–16 capitals or digits; descriptors encode composition or processing; old identifiers are aliases ([rules](../rules/README.md#identifiers)). |
| D2 | Every well or vial is a sample. |
| D3 | Stock solutions are samples with `kind: stock`. |
| D4 | Reduced data and exports in NOMAD; detector images and multi-GB outputs on group storage with checksums. |
| D5 | One standard; existing data translated; unknown and not-applicable values blank, never placeholders. |
| D6 | Simulations are rare; documented with NOMAD's computational practices and referenced from lab entries. |
| D7 | Every measurement in the community standard NOMAD reads, next to the original ([FORMATS](../rules/FORMATS.md), G4). |
| D8 | Each sample's entry shows its own data, also when one measurement covers many samples (G5). |
| D9 | One living upload per campaign, updated in place; private until publication; trials in TEST uploads. |
| D10 | NOMAD complements the laboratory notebook; each points to the other. |
| D11 | One core schema for every project (G10): no project sections; variables and results are parameters from shared quantity terms, so all projects search together. |

## Open questions

| # | Question |
|---|---|
| Q7 | Adoption point: group-wide date, or per project at its next natural boundary (proposed)? |
| Q8 | Oasis hosting (UW or FAIRmat); service accounts and tokens for robots. |
| Q9 | Which past campaigns to translate (proposed: data still in use, likely reused, or needed for a paper or proposal)? |
| Q10 | Who curates vocabularies (quantity terms, step actions, techniques, alias schemes)? |
| Q11 | Facility data: link by facility DOI or proposal, or copy reduced data? |
| Q12 | Which rules apply at adoption, and which wait for their tool? |
| Q13 | Data ownership: co-owners, group account or Oasis, and hand-over when students leave. |

## Roadmap

**Done:** shared core, toolkit, validator and upload client; rules by technique and standard formats; spreadsheet route; three campaigns translated and live on central NOMAD (manual films, robotic sol–gel, high-throughput plates with spectroscopy and analyses), with workflow graphs, NeXus entries and per-sample views confirmed in the interface.

**Next:**
1. Review with 3–4 group members; settle Q7–Q13.
2. Pilot: one active project records its next batches with a workbook into a living upload; measure the effort.
3. Local Oasis (Docker), then a group Oasis; the schema as a Python plugin (cross-project search, ID minting, Xeuss parser).

**Later:**
- Iteration and decision records for autonomous loops (translate silver nanoplates, Chiang 2024).
- Readers for microscopy, DLS, thermal analysis, GPC, NMR and electrochemistry (results as parameters, G10); test the remaining NeXus formats.
- Label printing, robot step logs, beamtime support.
- Report NOMAD issues to FAIRmat.

## How we will know it works

- **Adoption:** share of new samples created through the system.
- **Burden:** minutes to record a plate or film batch; fields typed per sample beyond the workbook (target: near zero).
- **Integrity:** no ID collisions; every file linked to a sample; files carry lab IDs.
- **Reuse:** hours, not weeks, to assemble a paper's data package; one campaign reanalyzed by someone else.

## Main risks

| Risk | Mitigation |
|---|---|
| Slower than spreadsheets | Workbook-first, auto-capture, few required fields; measure burden; drop rules that do not pay back |
| Translation eats the effort meant for new tools | Translate selected campaigns only (Q9); blanks instead of detective work |
| Over-engineered model | ~15 core concepts; new variables are parameters, not fields; core grows only when two projects need a field |
| NOMAD version quirks | Pin the version; document workarounds; one plugin later |
| Uploads tied to personal accounts | Ownership rule and group Oasis (Q13) |
