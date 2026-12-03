# PRG-NOMAD-ELN-Generic
This is a generic Electronic Laboratory Notebook for typical PRG workflows that uploads into NOMAD 

## Documents
- [docs/STUDENT_GUIDE.md](docs/STUDENT_GUIDE.md): **introduction for students: data-management practices, uploading to NOMAD, and using NOMAD to find and reuse data, with the P3HT/SIS example.**
- [docs/STATUS.md](docs/STATUS.md): **current status and next steps; start here when resuming.**
- [docs/NEW_PROJECT.md](docs/NEW_PROJECT.md): how to bring a project into the ELN: what is shared, what each project adds, and the steps.
- [docs/templates/PROJECT_README.md](docs/templates/PROJECT_README.md): template for each project's introduction (overview, goals, approach, sample-name legend).
- [docs/PLAN.md](docs/PLAN.md): plan (one data standard for new and translated existing data; architecture; roadmap; decisions). Draft v0.5.
- [docs/ONTOLOGY.md](docs/ONTOLOGY.md): data model for general synthesis workflows, with NOMAD mapping and coverage of the group's recent papers. Draft v0.5.
- [docs/DATA_RULES.md](docs/DATA_RULES.md): the group's data standard, as rules each paired with the tool that makes it easy, plus the ID conventions. Draft v0.4.

## Shared by all projects
- [schema/prg_eln.archive.yaml](schema/prg_eln.archive.yaml): core NOMAD schema package (substances, samples, runs, measurements, campaigns, issues, components with amounts).
- [schema/projects.yaml](schema/projects.yaml): registered project codes (the `<PROJECT>` part of lab IDs).
- [tools/prg_eln/](tools/prg_eln/__init__.py): Python toolkit: ID minting and checks, upload writing (references, workflows, steps, issues, time zones), NXcanSAS conversion.
- [tools/validate_upload.py](tools/validate_upload.py): offline check of an upload folder (lint, NOMAD processing, parser matches).
- [.claude/skills/nomad-upload/](.claude/skills/nomad-upload/SKILL.md): Claude Code skill to upload an ELN data folder to NOMAD (central or Oasis) and report processing. Credentials go in a git-ignored `.env` (see `.env.example`).

## Projects (translated campaigns)
- [examples/p3ht-sis-preview/](examples/p3ht-sis-preview/README.md): **P3HT**, manual ([project introduction](examples/p3ht-sis-preview/project/README.md)). Heat-pressed P3HT/SIS films: 85 entries with SAXS/USAXS as NXcanSAS, a campaign workflow split by condition, and a visual preview.
- [examples/silica-solgel/](examples/silica-solgel/README.md): **SILICA**, robotic ([project introduction](examples/silica-solgel/project/README.md)). Automated sol–gel silica on Science-Jubilee: 359 entries, from reagent lots and stocks to 68 samples, 68 USAXS (APS) and 67 SAXS (Xeuss) curves.
- [Background Docs/](Background%20Docs/README.md): 11 recent group papers with their supplementary information and public data, used as requirements evidence and test cases.
