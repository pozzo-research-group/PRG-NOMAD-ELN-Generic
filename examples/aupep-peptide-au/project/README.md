# Peptide-directed synthesis of gold nanoparticles (project AUPEP)


| | |
|---|---|
| **Project code** | `AUPEP` |
| **People** | Kacper J. Lachowski (experiments), K. Vaddi, N. Y. Naser, F. Baneyx, Lilo D. Pozzo (PI, contact) |
| **Period** | Syntheses June 2021 – December 2021; USAXS October 2021; published 2022 |
| **Status** | Published |
| **Publications** | Lachowski et al., *Multivariate analysis of peptide-driven nucleation and growth of Au nanoparticles*, *Digital Discovery* 2022, 1, 427, [10.1039/d2dd00017b](https://doi.org/10.1039/d2dd00017b) |
| **Related data and code** | [Zenodo 10.5281/zenodo.6588769](https://doi.org/10.5281/zenodo.6588769) (spectra, USAXS, fluorescence, EM, notebooks, OT-2 script); [USAXS liquid sample holder, Zenodo 10.5281/zenodo.5899659](https://doi.org/10.5281/zenodo.5899659) |
| **Data standard and tools** | PRG ELN core schema, rules and toolkit: [pozzo-research-group/PRG-NOMAD-ELN-Generic](https://github.com/pozzo-research-group/PRG-NOMAD-ELN-Generic) (the core version and toolkit commit of each version are in the campaign entry; a copy of the core schema and the registries used (parameter terms, chemicals) are in `schema/`, the translator in `code/translator/`) |

## Overview

Gold-binding peptides can steer the nucleation and growth of gold nanoparticles, but their effect depends strongly on solution conditions, so single-condition comparisons can mislead. This project made Au nanoparticles with an Opentrons OT-2 in 48-well plates: HAuCl4 is reduced by HEPES in the presence of one of seven peptides (Z2, three lipidated and two substituted variants of Z2, and AG3). A 4 × 4 × 4 grid of peptide, HAuCl4 and HEPES concentrations was made for each peptide and read by UV-Vis 24 h later; separate batches of six peptides were measured by USAXS at the Advanced Photon Source.

## Goals and questions

1. How do peptide modifications (lipid tail, sequence order, amino-acid substitution) change Au nanoparticle formation across a wide range of conditions?
2. Can UV-Vis spectra, compared with functional data analysis, serve as a high-throughput proxy for structure?
3. How do the USAXS sizes (radius of gyration) relate to the spectra?

## Approach

- **Materials:** HAuCl4·3H2O (Sigma-Aldrich, ≥ 99.9 %), HEPES (EMD Chemicals), peptides from Biomatik (HPLC > 95 %, trifluoroacetate salt), ultrapure water (Direct-Q 3 UV). Stocks: peptide 5 × 10⁻² wt%, HEPES 1 × 10⁻¹ or 1 × 10⁻² wt%, HAuCl4 1 × 10⁻¹ wt%.
- **Synthesis (robotic):** the OT-2 dispenses peptide, HEPES, water and finally HAuCl4 (mixed by pipetting) into 48-well plates; the covered plates react at room temperature.
- **UV-Vis:** BioTek Epoch 2, in the synthesis plate, 24 h after synthesis, 300–995 nm; water subtracted.
- **USAXS:** APS beamline 9-ID-C, 21 keV, 90 s per sample, in a 48-well holder between Kapton windows; reduced with Indra and desmeared (Lake method).
- **Analysis:** automated Guinier analysis (AUTORG) of the desmeared curves after subtracting a flat high-q background.

## Design space

Logarithmically spaced levels. The UV-Vis series is a 4 × 4 × 4 grid per peptide (64 conditions, including no-peptide and no-HEPES conditions); the USAXS series, made separately, is 5 × 4 × 2 (40 conditions per peptide).

| Variable | Unit | UV-Vis series | USAXS series |
|---|---|---|---|
| Peptide | µM | 0, 40, 89, 200 | 40, 60, 89, 134, 200 |
| HAuCl4 | µM | 40, 68, 117, 200 | 40, 68, 117, 200 |
| HEPES | µM | 0, 10, 100, 1000 | 0, 1000 |

## Sample names

`PRG_AUPEP_<descriptor>_<YYYYMMDD>`. The descriptor is the peptide of the batch and the concentrations in µM, rounded:

`<peptide>-P<peptide µM>-Au<HAuCl4 µM>-H<HEPES µM>`, for example `PRG_AUPEP_Z2-P40-Au68-H100_20210713`.

- `P0` wells are the batch's no-peptide controls; they keep the peptide name of their batch.
- The date is the synthesis date from the OT-2 sample UID, which is kept as an alias (for example `2021-07-13Z2_S4_D1`).

## What is in the upload

| Entries | Count | Notes |
|---|---|---|
| Chemicals | 10 | HAuCl4, HEPES, water and 7 peptides (sequence, lipid tail) |
| Samples | 688 | 448 UV-Vis series (7 peptides × 64), 240 USAXS series (6 peptides × 40) |
| Runs | 13 | one OT-2 batch per peptide and series |
| Plate reads | 14 | UV-Vis, one per synthesis plate, with a plot of all wells, one result per well and an NXoptical_spectroscopy file |
| USAXS | 240 | desmeared curves (NXcanSAS), with smeared and background-subtracted files |
| Analyses | 1 | AUTORG radius of gyration, also written to each sample |

## Known issues and limitations

- Reaction volume per well, and which stock was used for each well, are not recorded.
- UV-Vis read times are not recorded (24 h after synthesis, per the paper).
- The USAXS series are separate syntheses, not the UV-Vis samples; AG3 was not measured by USAXS.
- The MZ2R sequence differs between the paper and the dataset README.
- Not yet translated: UV-Vis kinetics, pyrene fluorescence (critical micelle concentration), the MZ2 SAXS cylinder fit and electron microscopy.

## How to use and cite

Open the campaign entry for the workflow graph: batches, plate reads, USAXS curves and the Guinier analysis. Each plate read plots every well's spectrum; each sample shows its own spectrum or USAXS curve and, where AUTORG gave one, its radius of gyration (parameter *radius of gyration*). When using these data, cite the paper and the Zenodo dataset ([10.5281/zenodo.6588769](https://doi.org/10.5281/zenodo.6588769)).

**Schema.** Entries use the shared PRG schema upload on NOMAD; concentrations and results are parameters named as in every PRG project (e.g. *molar concentration of HAuCl4*, *radius of gyration*), so they can be searched together.

**Licence.** This upload is published under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Its entries are a structured translation of the published data; files are kept as in their source (Zenodo 10.5281/zenodo.6588769, CC BY 4.0). The paper and its ESI are cited by DOI, not copied.
