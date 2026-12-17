# Sonochemical high-throughput synthesis of CdSe nanocrystals (project CDSE)


| | |
|---|---|
| **Project code** | `CDSE` |
| **People** | Maria Politi (experiments), F. Baum, K. Vaddi, E. Antonio, J. Vasquez, B. P. Bishop, N. Peek, V. C. Holmberg, Lilo D. Pozzo (PI, contact) |
| **Period** | Replicate 1 synthesized August 2021; SAXS subset January–February 2023; published 2023 |
| **Status** | Published |
| **Publications** | Politi et al., *Digital Discovery* 2023, 2, 1042, [10.1039/d3dd00033h](https://doi.org/10.1039/d3dd00033h) |
| **Related data and code** | [Zenodo 10.5281/zenodo.7709445](https://doi.org/10.5281/zenodo.7709445) (spectra, SAXS, notebooks); [SHAP analysis](https://github.com/pozzo-research-group/papers/tree/main/qdots); [OT2-DOE](https://doi.org/10.5281/zenodo.24486012); [sonication station](https://github.com/machineagency/sonication_station) |
| **Data standard and tools** | PRG ELN core schema, rules and toolkit: [pozzo-research-group/PRG-NOMAD-ELN-Generic](https://github.com/pozzo-research-group/PRG-NOMAD-ELN-Generic) (the core version and toolkit commit of each version are in the campaign entry; a copy of the core schema and the registries used (parameter terms, chemicals) are in `schema/`, the translator in `code/translator/`) |

## Overview

CdSe nanocrystals and magic-size clusters are model quantum-dot materials whose optical properties depend on size. Hot-injection synthesis is slow and uses large volumes, which makes broad screening impractical. This project built a sonochemical materials acceleration platform. An Opentrons OT-2 formulates 96-well plates, an open-hardware sonication station (Jubilee with a QSonica probe) sonicates each well, and plate readers measure UV-Vis absorbance and photoluminescence. A full factorial screen of precursor and ligand concentrations was run in triplicate (1875 samples), and a subset was characterized by SAXS.

## Goals and questions

1. Can a low-cost, open-hardware sonochemical platform screen a large CdSe synthesis space quickly and reproducibly?
2. How do the Cd and Se precursor concentrations and the oleic acid and oleylamine ligand concentrations affect the optical features (first excitonic peak, size, photoluminescence, Stokes shift)?
3. Which conditions give magic-size clusters, and which give broader size distributions?

## Approach

- **Materials:** cadmium acetate and selenium dissolved in trioctylphosphine (0.5 M and 1.0 M stocks, made fresh for each replicate); oleic acid, oleylamine and 1-octadecene (all Sigma-Aldrich).
- **Formulation (robotic):** OT-2 dispenses stocks and ligands into deep-well 96-well plates, 0.5 mL per well, 1-octadecene to volume.
- **Synthesis (robotic):** each well is sonicated for 5 min of active pulses (10 min total, 50 % of 100 W, 20 kHz); the probe is cleaned in hexanol and ethanol between wells.
- **Characterization:** UV-Vis absorbance (BioTek Epoch 2, 1:10 in 1-octadecene) and photoluminescence (BioTek Synergy H1, 1:100, excitation 325 nm), about 24 h after synthesis. SAXS of a 10-composition subset on the Xeuss 3.0, as made and diluted in n-decane.
- **Analysis:** peak extraction and size estimate from the first excitonic peak; SHAP analysis of the design variables; McSAS size distributions from SAXS.

## Design space

Full factorial, 5 levels each: 5^4 = 625 compositions, each made in three replicates.

| Variable | Unit | Levels |
|---|---|---|
| Cadmium acetate | M | 0, 0.025, 0.05, 0.075, 0.1 |
| Selenium | M | 0, 0.025, 0.05, 0.075, 0.1 |
| Oleic acid | M | 0, 0.125, 0.25, 0.375, 0.5 |
| Oleylamine | M | 0, 0.125, 0.25, 0.375, 0.5 |

## Sample names

`PRG_CDSE_<descriptor>_<YYYYMMDD>`. The descriptor is the composition in mol/L, then the replicate or series:

`Cd<M>-Se<M>-OA<M>-OAm<M>-r<replicate>`, for example `PRG_CDSE_Cd0.05-Se0.1-OA0.25-OAm0.125-r2_20220504`.

- `-r1-formulated`: the precursor mixture of replicate 1 before sonication (measured, so recorded as its own sample).
- `-sx` and `-sx-unsonicated`: the SAXS subset, sonicated and not.
- Plate code (`1-A1`), plate and well, and the OT-2 sample UID are kept as aliases.
- Dates: replicate 1 from the OT-2 sample UIDs; replicates 2 and 3 have no recorded synthesis date, so their IDs use the date of their export files.

## What is in the upload

| Entries | Count | Notes |
|---|---|---|
| Chemicals | 9 | suppliers and grades; lots not recorded |
| Stocks | 6 | Cd/TOP and Se/TOP for each replicate |
| Samples | 2520 | 3 × 625 sonicated, 625 precursor mixtures (replicate 1), 20 SAXS-subset samples |
| Runs | 32 | stocks, OT-2 formulation and sonication per plate |
| Plate reads | 57 | UV-Vis and PL, one entry per plate and read with a plot of all wells, one result per well, and an NXoptical_spectroscopy file |
| SAXS | 38 | merged curves (NXcanSAS) with their WAXS/MAXS/SAXS files |
| Analyses | 21 | published optical features, SHAP, 18 McSAS fits, subset comparison |

## Known issues and limitations

- Replicates 2 and 3 have no recorded synthesis or read dates.
- Two exports lack a wavelength axis; the axis of the matching exports is used (noted on those entries).
- Wavelength ranges in the files (UV-Vis to 900 nm, PL from 370 nm) differ from the paper (300–700 nm).
- The SAXS dilution is "5-fold" in the paper and "dil2" in the file names.
- Plate labware differs between the paper and the OT-2 table; chemical lots are not recorded.

## How to use and cite

Open the campaign entry for the workflow graph: replicates, plate runs, plate reads and analyses. Each plate-read entry plots every well's spectrum; each sample carries its composition and, where a peak was found, its optical results as parameters (*peak wavelength of absorbance (first excitonic peak)*, *diameter of particles*, *peak wavelength of photoluminescence (excitation 325 nm)*, *Stokes shift*). When using these data, cite the paper and the Zenodo dataset ([10.5281/zenodo.7709445](https://doi.org/10.5281/zenodo.7709445)).

**Licence.** This upload is published under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Its sample, run and measurement entries are a structured translation of the published data; files are kept as in their source. Sources: Zenodo 10.5281/zenodo.7709445 (CC BY 4.0) and the SHAP analysis files from GitHub `pozzo-research-group/papers` (GPL-3.0). The paper's ESI is cited by DOI, not copied.
