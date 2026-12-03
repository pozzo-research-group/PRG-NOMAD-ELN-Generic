# Anisotropic Gold Nanomaterial Synthesis Using Peptide Facet Specificity and Timed Intervention

**Authors:** K. J. Lachowski, H. T. Chiang, K. Torkelson, W. Zhou, S. Zhang, J. Pfaendtner, L. D. Pozzo  
**Journal:** Langmuir 2023, 39, 15878–15888  
**DOI:** [10.1021/acs.langmuir.3c01577](https://doi.org/10.1021/acs.langmuir.3c01577)

## Summary
Explains why substituting isoleucine for methionine in the Z2 gold-binding peptide (Z2M246I) yields 2D gold nanoplatelets, and uses robot-timed addition of Z2 (the OTTO script) to control growth. Combines UV-Vis, in situ SAXS, TEM, AFM, DLS and a cuvette sedimentation assay with metadynamics MD simulations.

## Experimental methods and instruments
OT-2 timed reagent addition (OTTO) in 48-well plates; UV-Vis; SAXS on Xenocs Xeuss 3.0 with a custom in situ holder; TEM; AFM; DLS; metadynamics MD simulations (GaussView-built peptides, PLUMED enhanced sampling).

## Data availability (as published)
Data and code for all figures: Zenodo 10.5281/zenodo.8303993. Robot timing code: github.com/pozzo-research-group/otto (archived Zenodo 10.5281/zenodo.24484809).

## Supplementary information
ACS Supporting Information la3c01577_si_001.pdf, downloaded through Europe PMC (PMC10653084).

## Contents of this folder

| Path | Source | Files | Size |
|---|---|---|---|
| `paper/Lachowski2023_Langmuir_la3c01577.pdf` | publisher | 1 | 7.3 MB |
| `supplementary/Lachowski2023_SI_la3c01577_si_001.pdf` | publisher | 1 | 14.0 MB |
| `data/zenodo-8303993_AuNP-Z2-timed_expt-sim-data` | [Zenodo 8303993](https://doi.org/10.5281/zenodo.8303993) | 227 | 2.7 GB |
| `code/zenodo-24484809_otto_v1.0.0` | [Zenodo 24484809](https://doi.org/10.5281/zenodo.24484809) | 38 | 599.0 KB |

## Notes
- The Zenodo data record is about 1.2 GB.

## ELN relevance
Time is a key variable: when each reagent was added relative to HAuCl4 is set by the robot script. That timing has to be logged per well, along with the in situ SAXS frames, to reconstruct the experiment.
