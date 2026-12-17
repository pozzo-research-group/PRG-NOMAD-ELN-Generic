# Plan: PRG generic ELN on NOMAD

> Data model: [ONTOLOGY.md](ONTOLOGY.md) · rules: [docs/rules](../rules/README.md) · current state: [STATUS.md](STATUS.md). Evidence: the 11 group papers in [`Background Docs/`](../../Background%20Docs/README.md) and nine translated campaigns (four reference projects, five generality tests).

## Purpose

1. Record synthesis and characterization as they happen, for manual, robotic and hybrid work, with one data model for every project.
2. Use NOMAD (central now, a group Oasis later) as the system of record: searchable, linked, citable without cleanup at paper time.
3. Cost students less effort than spreadsheets, file names and notebooks do today. If it does not, it will not be used.

Out of scope: replacing instrument software or reduction pipelines, inventory, full automation of analysis.

## Principles

- **Low burden:** the campaign workbook is the entry point; machines capture what they know; small required core; every rule ships with a tool.
- **Community standards:** NOMAD base sections, NeXus, PubChem, BigSMILES; versioned protocols and code.
- **Manual and robotic parity:** one model; run mode manual, robotic or hybrid.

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

Rules that follow from a decision are written once, in [docs/rules](../rules/README.md); this table records only the choice.

| # | Decision |
|---|---|
| D1 | One system-issued ID per entry ([identifiers](../rules/README.md#identifiers)). |
| D2 | Every well or vial is a sample; stocks are samples (`kind: stock`). |
| D4 | Reduced data in NOMAD; detector images and multi-GB outputs on group storage with checksums ([large files](../rules/FORMATS.md#large-files)). |
| D5 | One standard; old data translated; unknowns blank (G3). |
| D6 | Simulations: computational entries when NOMAD parses them, otherwise analyses (G6). |
| D7 | Standard formats next to originals (G4); each sample shows its own data (G5). |
| D9 | One living upload per campaign, versioned (G8); no trial uploads; private until publication. |
| D10 | NOMAD complements the laboratory notebook; each points to the other. |
| D11 | One core schema for every project (G10), frozen between rare releases; project codes, parameter terms and chemical labels are registries beside it. |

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

**Done:** shared core schema with parameters (G10), substance structures, closed-loop decisions and upload versions; toolkit, validator and upload client; rules by technique and standard formats; spreadsheet route; four reference campaigns and five generality tests live on central NOMAD (the last two on the frozen core without a schema change), checked against the published figures.

**Next:**
1. Release core 1.0 and publish the schema upload, then the project uploads (STATUS, publication).
2. Review with 3–4 group members; settle Q7–Q13.
3. Pilot: one active project records its next batches with a workbook into a living upload; measure the effort.
4. Local Oasis (Docker), then a group Oasis; the schema as a Python plugin (cross-project search independent of schema uploads, ID minting, Xeuss parser).

**Later:**
- Readers for DLS, thermal analysis, GPC, NMR and electrochemistry (results as parameters, G10); test the remaining NeXus formats.
- A shared inventory upload (substances, instruments, protocols) referenced by every project.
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
