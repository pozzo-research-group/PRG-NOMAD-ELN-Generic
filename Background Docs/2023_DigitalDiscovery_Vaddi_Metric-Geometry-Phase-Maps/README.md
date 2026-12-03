# Metric geometry tools for automatic structure phase map generation

**Authors:** K. Vaddi, K. Li, L. D. Pozzo  
**Journal:** Digital Discovery 2023, 2, 1471  
**DOI:** [10.1039/d3dd00105a](https://doi.org/10.1039/d3dd00105a)

## Summary
Computational tool for automatically extracting phase maps from high-throughput scattering/spectroscopy profiles using shape-aware (amplitude–phase) distances and functional clustering. Demonstrated on SAXS profiles of polymer-blend systems (APS 12-ID-C) and on benchmark diffraction data.

## Experimental methods and instruments
SAXS of polymer blends (APS 12-ID-C) and benchmark XRD data; elastic functional data analysis (fdasrsf); clustering in metric space; Ray for parallelism.

## Data availability (as published)
All data and code for the case studies: github.com/pozzo-research-group/papers/tree/main/autophasemap. Package: autophasemap (now archived as Zenodo 10.5281/zenodo.24484865).

## Supplementary information
RSC ESI d3dd00105a1 (2 pp., downloaded manually): amplitude-distance computations between SAXS profiles (BCC lattice shift; Pluronic case-study templates).

## Contents of this folder

| Path | Source | Files | Size |
|---|---|---|---|
| `paper/Vaddi2023_DigitalDiscovery_d3dd00105a.pdf` | publisher | 1 | 1.8 MB |
| `supplementary/Vaddi2023_ESI_d3dd00105a1.pdf` | publisher | 1 | 308.5 KB |
| `data/github-papers_autophasemap` | GitHub `pozzo-research-group/papers` | 42 | 131.6 MB |
| `code/zenodo-24484865_autophasemap_v1.0.0` | [Zenodo 24484865](https://doi.org/10.5281/zenodo.24484865) | 21 | 830.4 KB |

## Notes
- The case-study data are on GitHub only (no Zenodo data record); they were copied from the `papers` repository.

## ELN relevance
Mostly a reanalysis of existing measurement sets. Without recorded composition metadata linked to each scattering profile, the phase-map input has to be rebuilt by hand.
