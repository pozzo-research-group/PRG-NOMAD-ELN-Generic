# PRG-NOMAD-ELN-Generic

A generic electronic laboratory notebook for the Pozzo Research Group: one data standard, a shared NOMAD schema and tools that turn synthesis and characterization records into linked, searchable NOMAD entries.

| You are | Read |
|---|---|
| A student | [START_HERE](docs/START_HERE.md) → [SPREADSHEET](docs/SPREADSHEET.md) → [data rules](docs/rules/README.md) ([standard formats](docs/rules/FORMATS.md)); later [USING_NOMAD_DATA](docs/USING_NOMAD_DATA.md), [GLOSSARY](docs/GLOSSARY.md) |
| Setting up a project | [NEW_PROJECT](docs/NEW_PROJECT.md), [README template](docs/templates/PROJECT_README.md) |
| An agent (Claude Code) | [CLAUDE.md](CLAUDE.md), the skills [`prg-new-project`](.claude/skills/prg-new-project/SKILL.md) (a new user's dataset to a living upload) and [`nomad-upload`](.claude/skills/nomad-upload/SKILL.md) (server operations) |
| A maintainer | [docs/dev](docs/dev/README.md): status, plan, data model |

**Reference projects** (live on NOMAD): [P3HT](examples/p3ht-sis-preview/README.md) (manual films, SAXS), [SILICA](examples/silica-solgel/README.md) (robotic sol–gel, SAXS/USAXS), [CDSE](examples/cdse-sonochem/README.md) (plates, UV-Vis/PL, analyses), [AUPEP](examples/aupep-peptide-au/README.md) (plates, UV-Vis, synchrotron USAXS).

**Shared code:** [`schema/`](schema/) (core schema; registries of parameter terms, project codes and chemicals) · [`tools/prg_batch.py`](tools/prg_batch.py) (workbook → upload) · [`tools/prg_eln/`](tools/prg_eln/__init__.py) (toolkit) · [`tools/validate_upload.py`](tools/validate_upload.py) (checks) · [`tools/nomad_data.py`](tools/nomad_data.py) (read our NOMAD data from Python) · [`tools/reproduce_paper_figures.py`](tools/reproduce_paper_figures.py) (redraws published figures from NOMAD data, to validate uploads). Credentials: git-ignored `.env` (see `.env.example`). Generated upload folders are not in git.

[`Background Docs/`](Background%20Docs/README.md) holds 11 group papers used as requirements and test cases (papers and data stay local; only the READMEs are in git).
