# PRG NOMAD ELN

**The Pozzo Research Group's electronic lab notebook on [NOMAD](https://nomad-lab.eu): one data standard for every project, from the chemical bottle to the published figure.**

[![Core schema 1.0.0](https://img.shields.io/badge/core_schema-1.0.0-1b64be)](schema/shared_upload.yaml)
[![NOMAD 2.0.2](https://img.shields.io/badge/NOMAD-2.0.2-1b64be)](https://nomad-lab.eu)
[![License: MIT](https://img.shields.io/badge/license-MIT-6b6b6b)](LICENSE)

Samples, recipes, robot runs, measurements and analyses become linked, searchable NOMAD entries. Every project shares one frozen core schema, one vocabulary of parameters and one registry of chemicals, so a question such as *"every sample made with more than 50 µM HAuCl4"* has one answer across all projects. Students record their work in a spreadsheet; old datasets are translated by a short script; both are checked locally before anything reaches NOMAD.

```mermaid
flowchart LR
  W[Campaign workbook<br/>or translator] --> B[prg_eln toolkit<br/>IDs · parameters · NeXus]
  B --> V[validate_upload.py<br/>lint 0 · errors 0]
  V --> N[(NOMAD living upload<br/>one per campaign)]
  S[Shared core schema 1.0.0<br/>parameter terms · chemicals] -.-> B
  N --> Q[nomad_data.py<br/>search across projects]
```

## Start here

| You are | Read |
|---|---|
| A student recording work | [START_HERE](docs/START_HERE.md) → [campaign workbook](docs/SPREADSHEET.md) → [data rules](docs/rules/README.md) |
| Starting a project | [NEW_PROJECT](docs/NEW_PROJECT.md) and the [project README template](docs/templates/PROJECT_README.md) |
| Using the data | [USING_NOMAD_DATA](docs/USING_NOMAD_DATA.md): the browser and Python |
| An agent (Claude Code) | [CLAUDE.md](CLAUDE.md) and the skills [`prg-new-project`](.claude/skills/prg-new-project/SKILL.md) (a dataset to its own upload) and [`nomad-upload`](.claude/skills/nomad-upload/SKILL.md) (server operations) |
| A maintainer | [docs/dev](docs/dev/README.md): status, plan, data model |

Words you may not know: [GLOSSARY](docs/GLOSSARY.md).

## Install

Python 3.12, in a fresh environment (versions match central NOMAD; details in [STATUS](docs/dev/STATUS.md#environment)):

```bash
git clone https://github.com/pozzo-research-group/PRG-NOMAD-ELN-Generic
cd PRG-NOMAD-ELN-Generic
python3.12 -m venv ~/.venvs/nomad && ~/.venvs/nomad/bin/pip install -r requirements.txt
cp .env.example .env          # then add your NOMAD token; .env is never committed
```

Reading data needs only `numpy pandas matplotlib h5py` (see [USING_NOMAD_DATA](docs/USING_NOMAD_DATA.md)).

## Minimal example

Start a campaign workbook, or build and check the SILICA example from its workbook (a few minutes, no NOMAD account needed; first download its source data, [Zenodo 10.5281/zenodo.16994907](https://doi.org/10.5281/zenodo.16994907), into `examples/silica-solgel/source_data/` as its [README](examples/silica-solgel/README.md) says):

```bash
python tools/prg_batch.py template SILICA my_campaign.xlsx      # empty workbook for a registered project
python tools/prg_batch.py build examples/silica-solgel/workbook/SILICA_campaign.xlsx --upload-dir /tmp/silica-upload
python tools/validate_upload.py /tmp/silica-upload /tmp/silica-checked
```

Read the group's data back from NOMAD:

```python
import sys; sys.path.insert(0, "tools")
from nomad_data import search
search(params={"molar concentration of HAuCl4": (">=", 50, "umol/L")})   # every project at once
```

## What is in this repository

| Folder | Contents |
|---|---|
| [`schema/`](schema/) | The frozen core schema (`prg_eln.archive.yaml`, released as 1.0.0) and three registries beside it: parameter terms, project codes, chemicals |
| [`docs/rules/`](docs/rules/README.md) | The data rules G1–G10, identifiers, and one page per technique and for [standard formats](docs/rules/FORMATS.md) |
| [`tools/`](tools/) | Toolkit [`prg_eln/`](tools/prg_eln/__init__.py), workbook builder [`prg_batch.py`](tools/prg_batch.py), [`validate_upload.py`](tools/validate_upload.py), versions, the chemical registry, [`nomad_data.py`](tools/nomad_data.py) and [`reproduce_paper_figures.py`](tools/reproduce_paper_figures.py) (redraws published figures from NOMAD data, to check uploads) |
| [`examples/`](examples/) | Four reference projects with their translators and workbooks (source data downloaded into each `source_data/`) |
| [`.claude/skills/`](.claude/skills/) | Agent skills for new projects and for NOMAD servers |
| [`Background Docs/`](Background%20Docs/README.md) | Notes on the group papers used as requirements and test cases (papers, supplementary files and data are not in git) |

## Data on NOMAD

Eight projects are living uploads on central NOMAD, all on core 1.0.0 (private until published; group members can view them in the NOMAD group *Pozzo Research Group*):

| Project | Paper | What it holds |
|---|---|---|
| [P3HT](examples/p3ht-sis-preview/README.md) | [Soft Matter 2024](https://doi.org/10.1039/d4sm00495g) | Polymer blend films, SAXS and USAXS |
| [SILICA](examples/silica-solgel/README.md) | [Digital Discovery 2025](https://doi.org/10.1039/d5dd00274e) | Robotic sol–gel silica, SAXS and USAXS |
| [CDSE](examples/cdse-sonochem/README.md) | [Digital Discovery 2023](https://doi.org/10.1039/d3dd00033h) | 2,520 CdSe syntheses, UV-Vis, PL, SAXS, analyses |
| [AUPEP](examples/aupep-peptide-au/README.md) | [Digital Discovery 2022](https://doi.org/10.1039/d2dd00017b) | Peptide-directed gold nanoparticles, UV-Vis, USAXS |
| AGPLATE | [Digital Discovery 2024](https://doi.org/10.1039/d4dd00211c) | Closed-loop silver nanoplates, UV-Vis, SAXS, TEM, SEM |
| AUPHASE | [npj Comput. Mater. 2025](https://doi.org/10.1038/s41524-025-01822-z) | Autonomous gold phase mapping, UV-Vis |
| AUTIME | [Langmuir 2023](https://doi.org/10.1021/acs.langmuir.3c01577) | Timed intervention in gold synthesis, in situ SAXS, AFM, MD |
| MEMDIFF | [Digital Discovery 2026](https://doi.org/10.1039/d5dd00523j) | Automated membrane diffusion tests, SAXS |

Upload IDs and links: [STATUS](docs/dev/STATUS.md#uploads-on-central-nomad-private-unpublished). Each upload carries a copy of the schema and registries it was built with (`schema/`) and its translator (`code/translator/`).

## Maintainer and help

Maintained by Lilo Pozzo ([Pozzo Research Group](https://pozzorg.com), University of Washington). Report problems or ask questions in [GitHub Issues](https://github.com/pozzo-research-group/PRG-NOMAD-ELN-Generic/issues). Changes to the core schema are a group decision ([CLAUDE.md](CLAUDE.md#changing-shared-code-or-schema)).

## How to cite

See [`CITATION.cff`](CITATION.cff) (GitHub's *Cite this repository*). Data: cite each project's NOMAD dataset DOI once published, together with its paper.

## License

Code and documentation: [MIT](LICENSE). Data on NOMAD: CC BY 4.0.
