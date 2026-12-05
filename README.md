# PRG-NOMAD-ELN-Generic
This is a generic Electronic Laboratory Notebook for typical PRG workflows that uploads into NOMAD 

## Students: start here
1. [docs/START_HERE.md](docs/START_HERE.md): what this is, why it matters, your notebook, every batch in short, your first week, how data get into NOMAD (10-minute read).
2. [docs/SPREADSHEET.md](docs/SPREADSHEET.md): record your work in a campaign workbook and send it to NOMAD with one command.
3. [docs/rules/](docs/rules/README.md): the data rules: rules for all data and ID conventions on the first page, one page per technique (synthesis, scattering, spectroscopy, microscopy, other incl. electrochemistry), and [standard formats](docs/rules/FORMATS.md) to upload so NOMAD can read your data.
4. [docs/templates/PROJECT_README.md](docs/templates/PROJECT_README.md): the template for your project's introduction.
5. Later: [docs/USING_NOMAD_DATA.md](docs/USING_NOMAD_DATA.md) (finding and analyzing data, yours and public) and [docs/GLOSSARY.md](docs/GLOSSARY.md).

## Setting up a project (student with mentor)
- [docs/NEW_PROJECT.md](docs/NEW_PROJECT.md): code, README, design table, project schema, the campaign's living upload.
- Worked examples: **P3HT**, manual ([introduction](examples/p3ht-sis-preview/project/README.md), [workbook](examples/p3ht-sis-preview/workbook/P3HT_campaign.xlsx), [build notes](examples/p3ht-sis-preview/README.md)); **SILICA**, robotic ([introduction](examples/silica-solgel/project/README.md), [workbook](examples/silica-solgel/workbook/SILICA_campaign.xlsx), [build notes](examples/silica-solgel/README.md)); **CDSE**, high-throughput plates with UV-Vis and PL spectra ([introduction](examples/cdse-sonochem/project/README.md), [build notes](examples/cdse-sonochem/README.md)).

## Shared tools
- [schema/prg_eln.archive.yaml](schema/prg_eln.archive.yaml): core NOMAD schema for all projects; [schema/projects.yaml](schema/projects.yaml): registered project codes.
- [tools/prg_batch.py](tools/prg_batch.py): campaign workbook → upload folder (`template`, `build`);
- [tools/prg_eln/](tools/prg_eln/__init__.py): Python toolkit (IDs, writing upload folders, NXcanSAS); [tools/validate_upload.py](tools/validate_upload.py): offline check of an upload folder.
- [.claude/skills/nomad-upload/](.claude/skills/nomad-upload/SKILL.md): Claude Code skill to create uploads, add batches to them and report processing. Credentials go in a git-ignored `.env` (see `.env.example`).

## Maintainers
- [docs/dev/](docs/dev/README.md): status and next steps (read first when resuming), plan, data model.
- [Background Docs/](Background%20Docs/README.md): 11 recent group papers with their supplementary information and public data, used as requirements evidence and test cases.

Generated upload folders (`examples/*/upload/`) are not kept in git. Rebuild them with each example's build script; the data themselves live in NOMAD.
