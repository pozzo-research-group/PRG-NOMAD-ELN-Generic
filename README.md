# PRG-NOMAD-ELN-Generic
This is a generic Electronic Laboratory Notebook for typical PRG workflows that uploads into NOMAD 

## Documents
- [docs/STUDENT_GUIDE.md](docs/STUDENT_GUIDE.md): **introduction for students: data-management practices, uploading to NOMAD, and using NOMAD to find and reuse data, with the P3HT/SIS example.**
- [docs/STATUS.md](docs/STATUS.md): **current status and next steps; start here when resuming.**
- [docs/PLAN.md](docs/PLAN.md): plan (one data standard for new and translated existing data; architecture; roadmap; decisions). Draft v0.4.
- [docs/ONTOLOGY.md](docs/ONTOLOGY.md): data model for general synthesis workflows, with NOMAD mapping (verified in the preview) and coverage of the group's recent papers. Draft v0.4.
- [docs/DATA_RULES.md](docs/DATA_RULES.md): the group's data standard, as twelve rules each paired with the tool that makes it easy. Draft v0.3.
- [examples/p3ht-sis-preview/](examples/p3ht-sis-preview/README.md): implementation preview. A YAML schema package plus a 51-entry NOMAD upload for the P3HT/SIS film series, validated with nomad-lab 2.0.1.
- [.claude/skills/nomad-upload/](.claude/skills/nomad-upload/SKILL.md): Claude Code skill to upload an ELN data folder to NOMAD (central or Oasis) and report processing. Credentials go in a git-ignored `.env` (see `.env.example`).
- [Background Docs/](Background%20Docs/README.md): 11 recent group papers with their supplementary information and public data, used as requirements evidence and test cases.
