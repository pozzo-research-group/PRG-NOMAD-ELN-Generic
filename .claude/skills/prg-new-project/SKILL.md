---
name: prg-new-project
description: Guide a new PRG group member from their own dataset (new lab work or the records of a paper) to their own living NOMAD upload that follows the group's rules (IDs, frozen core schema, parameter terms, chemical labels, standard formats, versions). Use when someone wants to put a new project, campaign, experiment or dataset into NOMAD, start a project, set up a campaign workbook, translate old records, or asks "how do I get my data into NOMAD".
---

# prg-new-project

Takes a new user from their data to their own **living upload** on NOMAD. The rules are in the docs; this skill is the order of work and the points where you must stop and ask. Server operations (upload, add, share, status) go through the [`nomad-upload`](../nomad-upload/SKILL.md) skill.

## Before anything

Read [CLAUDE.md](../../../CLAUDE.md) (the checklist every upload must satisfy, and the *Never* list), [docs/dev/STATUS.md](../../../docs/dev/STATUS.md) (uploads in use, environment) and [docs/NEW_PROJECT.md](../../../docs/NEW_PROJECT.md). Then the technique pages in [docs/rules/](../../../docs/rules/README.md) for the user's data, and [FORMATS](../../../docs/rules/FORMATS.md).

## 1. Ask (one round, AskUserQuestion)

- **What data:** new lab work (default: the **campaign workbook**, no code) or existing records, e.g. a paper's dataset (a **translator** script)?
- **Techniques and files:** which instruments, which file types, how files name the samples (G2).
- **Project:** short code (4–16 capitals or digits) and title; the lead; papers (DOIs) if any.
- **Sharing:** can every file be published under CC BY 4.0 (journal PDFs never; cited by DOI)? Files over ~0.9 MB that cannot be split stay on group storage with a public copy (FORMATS, large files).
- **Server:** central NOMAD or a group Oasis (`NOMAD_URL` in the user's own `.env`; never read or print it, never ask for the token).

Stop if the data are not available (a paper saying "on request" is not data) or not the user's to share.

## 2. Register (repository files only, never sent to NOMAD)

1. **Project code** in [`schema/projects.yaml`](../../../schema/projects.yaml) (title, lead, papers; optional `columns` and a `descriptor` template). Never reuse or rename a code.
2. **Chemicals:** every chemical has one **label**, the same in every project; its PRG_SUB_ ID and every parameter subject use it (`subject_of(substance)` in code). Clone the private repository `pozzo-research-group/PRG-chemical-inventory` next to this one (organization members can read it), then list the user's chemicals by name or CAS:
   `python tools/prg_eln/substances.py "silver nitrate" 584-08-7 ...`
   It answers one of three cases:
   - **Project chemical** (in [`schema/substances.yaml`](../../../schema/substances.yaml), already used by a project): use its label as is (`HAuCl4`, `CTAB`, `silver nitrate`).
   - **Inventory chemical** (in the lab inventory, no project yet): its label is PubChem's title, often long (`Potassium Carbonate`, `POLY(ETHYLENE GLYCOL) DIACRYLATE`). Agree a short label with the user and rename the key in the private `substances.yaml` (commit there); entries marked `review` need their identity checked first.
   - **New to the group** (in neither: synthesized in house, a new purchase, a peptide): choose a short, unambiguous label and give its identity in the chemicals sheet or translator (`pubchem_name`, else `smiles`; polymers `bigsmiles` and Mn; peptides `sequence`); a label never changes once used, since it becomes part of IDs. Ask the user to have the bottle added to the campus inventory, so the next export ties to it.
   A match is a candidate, not a proof: check grade, form and, for polymers, molar mass (one CAS and PubChem compound covers PEGDA of Mn 250 to 20k, and `PEGDA` alone resolves to `PEGDA 700`); a different product gets its own label (`PEGDA 575`). After the first build, `python tools/build_substance_registry.py examples/*/upload trials/*/upload <the new upload>` puts the project's chemicals into the public registry with their labels; show the user the new entries and any `review` flags. `param()` then refuses a synonym (`AgNO3` → `silver nitrate`). Never copy inventory files or the full registry into this public repository.
3. **Parameters:** each design variable, condition and result is a term of [`schema/parameters.yaml`](../../../schema/parameters.yaml) with subject and condition (`molar concentration of HAuCl4`, `temperature (press)`). No term fits: propose a general one to the user (added by reviewed pull request, never renamed).
4. **The core schema is frozen** (`schema/prg_eln.archive.yaml`). If the data do not fit the core sections and parameters, **stop and explain** to the user what does not fit and why; a release is their decision. Never edit the schema, not even a comment.

## 3. Build

- **Workbook (new work):** `python tools/prg_batch.py template <CODE> <folder>/<CODE>_campaign.xlsx`, fill it with the user ([SPREADSHEET](../../../docs/SPREADSHEET.md)), then `python tools/prg_batch.py build <workbook> --changes "<what this batch adds>"`. Problems are listed by sheet and row: explain them; do not edit the user's workbook without asking.
- **Translator (existing records):** in the git-ignored `trials/<code>/build_upload.py`, its source data in `trials/<code>/source_data/` (record the DOI or commit it came from); copy the closest example (`examples/*/tools/build_upload.py`) and keep only what is specific. Use `UploadBuilder(..., schema_upload=True, translator=__file__, versions=<versions.yaml>)`, `Minter` for IDs, `param(...)`, `subject_of(substance)` for chemical subjects, `issue(...)` for every gap. Fail loudly on a missing column or file; compare counts with the source; never guess a value (blank plus an issue). `python tools/new_version.py <versions.yaml> "<changes>"` before each build that will be sent.
- Old data: [rules for translated data](../../../docs/rules/README.md#translated-old-data). Derived numbers go in analysis entries (G6). One read of many samples is one measurement (G5).

The builder writes `schema/` into the upload (a copy of the core under a name NOMAD does not process, and the registries used) and, for translators, `code/translator/`.

## 4. Check

1. `python tools/validate_upload.py <upload> <tmp>`: **lint 0 problems, processing 0 errors** (offline-only reference errors are fine). Environment: STATUS, Environment.
2. Go through the CLAUDE.md checklist (IDs, references, standard formats, figures, issues, layout: ≤100 entry files per folder, no `raw/` folder, README at the root, campaign `Entity` with `workflow2`).
3. Old data with a paper: add its key figure to `tools/reproduce_paper_figures.py`.
4. Show the user a summary: counts by entry type, issues recorded, files kept on group storage, anything inferred.

## 5. Create the living upload (with the user's go-ahead)

Say which server. Central NOMAD allows **10 unpublished uploads** per user and has no trial uploads: check how many are in use (STATUS) before creating one. Then, with the `nomad-upload` skill: `upload` once (name `PRG <CODE>: <title>`), share with the group, write the upload ID into the project README and STATUS. Every later batch: new version, build, validate, `add` (entry IDs are kept; never delete and recreate). Files that leave the build are removed with `remove`, not by re-creating the upload.

## Never

Publish (the user does, in the GUI, schema upload first); delete an upload unless asked; commit or push unless asked; commit generated folders, `nomad_reports/`, inventories or large data; print `.env`; guess values.
