# Conjugated polymer / elastomer blend films (project P3HT)


| | |
|---|---|
| **Project code** | `P3HT` |
| **People** | Sage C. Scheiwiller (experiments), Jitendra P. Mata (ANSTO, SANS), Lilo D. Pozzo (PI, contact) |
| **Period** | Films measured from August 2023; published July 2024 |
| **Status** | Published |
| **Publications** | Scheiwiller, Mata & Pozzo, *Soft Matter* 2024, 20, 6247, [10.1039/d4sm00495g](https://doi.org/10.1039/d4sm00495g) |
| **Related data** | Raw data and supplementary figures in the paper's ESI ([10.1039/d4sm00495g](https://doi.org/10.1039/d4sm00495g)) |
| **Data standard and tools** | PRG ELN core schema, rules and toolkit: [pozzo-research-group/PRG-NOMAD-ELN-Generic](https://github.com/pozzo-research-group/PRG-NOMAD-ELN-Generic) (the core version and toolkit commit of each version are in the campaign entry; a copy of the core schema and the registries used (parameter terms, chemicals) are in `schema/`, the translator in `code/translator/`) |

## Overview

Stretchable electronics need materials that conduct and also stretch. One route is to blend a conjugated polymer, here poly(3-hexylthiophene) (P3HT), into a thermoplastic elastomer, polystyrene-block-polyisoprene-block-polystyrene (PS–PI–PS, "SIS"). Whether the blend keeps the elastomer's nanostructure, and whether processing can order or align it, decides both mechanical and electronic properties. This project used X-ray and neutron scattering to see how P3HT loading and heat-press processing change the morphology of the blend films.

## Goals and questions

1. How much P3HT can be loaded into PS–PI–PS before the elastomer's nanostructure is distorted? (Answer: little distortion up to about 5 wt%.)
2. How do press temperature and pressing mode change the morphology? (Pressing above the Tg of polystyrene and the Tm of P3HT gives more ordered mesophase domains.)
3. Can the blends be flow-aligned to give anisotropic structures, and how does P3HT loading affect alignment?

## Approach

- **Materials:** regio-random P3HT (Rieke Metals, product 4007, Mn 63 kg/mol) and regioregular P3HT (42–77 kDa); PS–PI–PS with 22 wt% styrene (Aldrich); chloroform (Fisher).
- **Preparation (manual):** co-dissolve in chloroform at 50 °C, cast on a watch glass, dry; then three radial heat presses (5, 5, 15 min) in a 15 mm shim at 110, 150 or 250 °C, cutting and restacking between presses.
- **Characterization:** SAXS and Bonse–Hart USAXS on the Xenocs Xeuss 3.0 (UW), films mounted in a 96-well-format holder; SANS at ANSTO (Quokka); TGA and DSC.
- **Analysis:** SasView/sasmodels with bumps.

## Design space (this upload)

| Variable | Unit | Values | Notes |
|---|---|---|---|
| RRa-P3HT loading | wt% | 1, 5, 10, 15 (plus SIS-only control) | in PS–PI–PS |
| Processing | – | as cast; radial 3-press | |
| Press temperature | °C | 110, 150, 250 | blank for as-cast films |

## Sample names

`PRG_P3HT_<descriptor>_<YYYYMMDD>`. The descriptor encodes composition and processing: conjugated polymer, loading and condition.

- `RRa-05wt-150C`: 5 wt% regio-random P3HT, radially pressed at 150 °C.
- `RRa-05wt-cast`: the same composition, as cast.
- `RRa-05wt-150C-castfilm`: the cast film that was then pressed into `RRa-05wt-150C`.
- `SIS-control-150C`: elastomer only, pressed at 150 °C.

The date is the series' first documented date (2023-08-16, first SAXS), because synthesis dates were not recorded.

## What is in the upload

| Entries | Count | Notes |
|---|---|---|
| Substances | 3 | RRa-P3HT, PS–PI–PS, chloroform |
| Samples | 30 | 17 films (16 blends + 1 control) and 13 intermediate cast films |
| Runs | 4 | solution casting; pressing at 110, 150, 250 °C |
| Measurements | 20 | 16 SAXS, 4 USAXS, each with its XSACT file and an NXcanSAS curve |
| Campaign | 1 | workflow: casting, then one group per processing condition |

## Known issues and limitations

- Synthesis dates, lots and storage were not recorded.
- The sample table gives a 30 min rest after pressing; the paper says 60 min cooling.
- The legacy sample table has an undocumented "Align" column (kept as a parameter).
- Regioregular P3HT series, intentionally aligned films, SANS and TGA/DSC are not yet in this upload.

## How to use and cite

Start from the campaign entry: its workflow graph leads to every run, sample and curve. Each film's composition and pressing are recorded as parameters (e.g. *mass fraction of RRa-P3HT*, *temperature (press)*), named as in every PRG project so they can be searched together. When using these data, cite the paper above and this NOMAD dataset (its DOI is on the dataset page).

**Licence.** This upload is published under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Its sample, run and measurement entries are a structured translation of the published data; files are kept as in their source. Source: raw data from the paper's ESI (Royal Society of Chemistry); supplier characterization (GPC, NMR) is in the ESI, cited by DOI rather than copied.
