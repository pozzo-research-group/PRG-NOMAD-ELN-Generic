# Data-driven exploration of silver nanoplate formation in multidimensional chemical design spaces

**Authors:** H. T. Chiang, K. Vaddi, L. D. Pozzo  
**Journal:** Digital Discovery 2024, 3, 2252–2264  
**DOI:** [10.1039/d4dd00211c](https://doi.org/10.1039/d4dd00211c)

## Summary
Autonomous framework that explores a multidimensional silver-nanoparticle synthesis space, balancing cheap UV-Vis screening with costlier SAXS and TEM according to information gained, to learn design rules for plate thickness, radius and polydispersity.

## Experimental methods and instruments
Opentrons OT-2 synthesis; UV-Vis; SAXS on Xenocs Xeuss 3.0 (SasView fitting); TEM; DLS; Bayesian/active learning with an AI agent.

## Data availability (as published)
Data and processing scripts, including exploration algorithms and SAXS fitting: github.com/pozzo-research-group/papers/tree/main/Silver Nanoplates.

## Supplementary information
RSC ESI d4dd00211c1 (28 pp., downloaded manually): reagent-concentration histograms, a repeated campaign, amplitude–phase distance, SHAP analyses for plate thickness/radius/concentration, nanoDDSCAT refractive-index effects, UV-Vis vs SAXS size comparisons for PVP/tannic acid/AgNO3, and TEM/SEM images of samples above/below the threshold.

## Contents of this folder

| Path | Source | Files | Size |
|---|---|---|---|
| `paper/Chiang2024_DigitalDiscovery_d4dd00211c.pdf` | publisher | 1 | 1.2 MB |
| `supplementary/Chiang2024_ESI_d4dd00211c1.pdf` | publisher | 1 | 30.2 MB |
| `data/github-papers_Silver-Nanoplates` | GitHub `pozzo-research-group/papers` | 824 | 287.2 MB |

## Notes
- No Zenodo data record exists for this paper; data were copied from the GitHub `papers` repository (about 300 MB).

## ELN relevance
Closed-loop campaign: each iteration's proposed conditions, the decision to measure by UV-Vis/SAXS/TEM and the results feed the next iteration. An ELN would capture the iteration and decision provenance that is now only implicit in scripts.
