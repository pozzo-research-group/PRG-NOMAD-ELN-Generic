# Automated sol–gel synthesis of mesoporous silica (project SILICA)


| | |
|---|---|
| **Project code** | `SILICA` |
| **People** | Brenden Pelkie (experiments, automation), C. Y. Yung, Z. R. Wylie, Lilo D. Pozzo (PI, contact) |
| **Period** | Batch campaign 29–31 March 2025 at the Advanced Photon Source; lab SAXS April 2025; published 2025 |
| **Status** | Published |
| **Publications** | Pelkie, Yung, Wylie & Pozzo, *Digital Discovery* 2025, 4, 3018, [10.1039/d5dd00274e](https://doi.org/10.1039/d5dd00274e) |
| **Related data and code** | Dataset and code: [Zenodo 10.5281/zenodo.16994907](https://doi.org/10.5281/zenodo.16994907), [GitHub automated-mesoporous-silica](https://github.com/pozzo-research-group/automated-mesoporous-silica); hardware: [Science-Jubilee](https://science-jubilee.readthedocs.io/), [AFL sample loader](https://github.com/pozzo-research-group/AFL-sample-loader) |
| **Data standard and tools** | PRG ELN core schema, rules and toolkit: [pozzo-research-group/PRG-NOMAD-ELN-Generic](https://github.com/pozzo-research-group/PRG-NOMAD-ELN-Generic) (the core version and toolkit commit of each version are in the campaign entry; a copy of the core schema and the registries used (parameter terms, chemicals) are in `schema/`, the translator in `code/translator/`) |

## Overview

Mesoporous silica nanoparticles are used in separations, catalysis and drug delivery. Their particle size, dispersity and internal pore order depend sensitively on the composition of the sol–gel recipe, which makes them slow to optimize by hand. This project built an open-hardware platform that makes the particles robotically and characterizes them by small-angle X-ray scattering. The robot is Science-Jubilee with syringe tools, the sample transfer uses the NIST-AFL loader, and the scattering was measured at a synchrotron and on a lab instrument. The campaign recorded here screens the composition space of a room-temperature synthesis that uses two surfactants: CTAB as the pore template and Pluronic F127 against aggregation.

## Goals and questions

1. Can an open-hardware robot make colloidal mesoporous silica reproducibly, with SAXS integrated into the workflow?
2. How do the amounts of TEOS, ammonia, water, ethanol, CTAB and F127 control particle size, dispersity and the order of the internal pores?
3. Provide a starting data set for later autonomous (closed-loop) optimization.

Findings reported in the paper:
- Compositions low in TEOS, high in ethanol and low in F127 favour monodisperse particles.
- High CTAB is needed for ordered pores (2D hexagonal or gyroid); low F127 also favours order.

## Approach

- **Materials:** TEOS (Sigma-Aldrich), ammonium hydroxide solution, anhydrous ethanol (Decon Labs), CTAB (TCI), Pluronic F127 (Sigma), ultra-pure water. Lots are recorded where known.
- **Stocks (manual):** TEOS diluted 1:1.85 in ethanol; CTAB 15 mg/mL and F127 50 mg/mL in water.
- **Synthesis (robotic, hybrid):** 10 mL per sample in septum-capped 20 mL vials on Science-Jubilee. The robot adds ethanol, water, ammonia, CTAB and F127, mixes, adds TEOS, mixes again, and the particles grow for 2 h at ambient conditions. About 20 min of robot time per sample. A person re-homes the robot between samples and swaps in warm CTAB stock.
- **Characterization:** USAXS at APS beamline 12-ID-E (liquid cartridge cells); SAXS on the Xenocs Xeuss 3.0 (UW). DLS and TEM/SEM on selected samples.
- **Analysis:** SasView polydisperse-sphere fits; composition–scattering maps; SHAP on peak features.

## Design space

Compositions were chosen by constrained Sobol sampling within these bounds (volume fractions sum to 1): 80 valid compositions, of which 63 were made, plus 5 controls of one fixed composition.

| Variable | Unit | Range |
|---|---|---|
| TEOS | volume fraction | 0.0035 – 0.04 |
| Ammonium hydroxide solution | volume fraction | 0.01 – 0.08 |
| Ethanol | volume fraction | 0.2 – 0.4 |
| Water | volume fraction | 0.3 – 1 (balance) |
| CTAB | mg/mL | 1 – 10 |
| Pluronic F127 | mg/mL | 0 – 30 |

## Sample names

`PRG_SILICA_<descriptor>_<YYYYMMDD>`. The descriptor is the composition, so samples can be told apart and sorted at a glance:

`T<TEOS vol%>-N<ammonia solution vol%>-E<ethanol vol%>-C<CTAB mg/mL>-F<F127 mg/mL>`, two significant figures, water is the balance.

- `PRG_SILICA_T2.9-N7.2-E26-C2.6-F1.4_20250329`: 2.9 vol% TEOS, 7.2 vol% ammonia solution, 26 vol% ethanol, 2.6 mg/mL CTAB, 1.4 mg/mL F127.
- Controls share one composition and are numbered in synthesis order: `T1.7-N4.8-E30-C2.9-F10-ctrl1` … `-ctrl5`.
- The robot UUID, the dataset name (e.g. `SobolBatch_18`) and the paper's sample number are kept as aliases.
- Stocks are named by content, e.g. `PRG_SILICA_CTAB-aq-15mgmL_20250329`.

The date is the campaign start (2025-03-29); the per-sample synthesis log was not archived.

## What is in the upload

| Entries | Count | Notes |
|---|---|---|
| Substances | 6 | with suppliers and, where recorded, lots |
| Stock solutions | 3 | made by a manual preparation run |
| Samples | 68 | 63 compositions + 5 controls; planned volumes of every ingredient |
| Runs | 2 | stock preparation (manual); robotic batch synthesis (hybrid) with its notebook, tables and configuration |
| Measurements | 135 | 68 USAXS (APS) + 67 SAXS (Xeuss), each with its files and an NXcanSAS curve |
| Campaign | 1 | workflow: synthesis, then one group per instrument |

## Known issues and limitations

- The robot's run log (per-sample times, dispensed volumes) is not in the dataset; volumes are the planned values.
- Ammonium hydroxide supplier: Sigma in the paper, Fisher Scientific (lot 146981) in the robot's constants file.
- CTAB and F127 lots and the NH3 concentration of the ammonia solution were not recorded.
- USAXS background files named in the dataset README are not in the dataset; two raw USAXS scans belong to no sample.
- Not yet in this upload: the fully automated run of 2025-03-28, DLS, electron microscopy, SasView fits.

## How to use and cite

Start from the campaign entry: its workflow graph leads from the reagents to every sample and curve. Each sample's composition is recorded as parameters (e.g. *mass concentration of CTAB*, *volume fraction of TEOS*), named as in every PRG project so they can be searched together. When using these data, cite the paper and the Zenodo dataset ([10.5281/zenodo.16994907](https://doi.org/10.5281/zenodo.16994907)).

**Licence.** This upload is published under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Its sample, run and measurement entries are a structured translation of the published data; files are kept as in their source. Source: Zenodo 10.5281/zenodo.16994907 (CC BY 4.0). The paper's ESI is cited by DOI, not copied.
