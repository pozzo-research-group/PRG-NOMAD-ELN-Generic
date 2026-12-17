# Example: sonochemical CdSe nanocrystals (project CDSE)

High-throughput plate campaign with optical spectroscopy, translated into the group's standard. Source: Politi et al., *A high-throughput workflow for the synthesis of CdSe nanocrystals using a sonochemical materials acceleration platform*, Digital Discovery 2023, 2, 1042 ([10.1039/d3dd00033h](https://doi.org/10.1039/d3dd00033h)); dataset [Zenodo 10.5281/zenodo.7709445](https://doi.org/10.5281/zenodo.7709445); SHAP code [pozzo-research-group/papers/qdots](https://github.com/pozzo-research-group/papers/tree/main/qdots).

Contents of the upload: [project/README.md](project/README.md). It is the reference for plate reads (one entry per read, one result per well, NXoptical_spectroscopy) and analysis entries. Like every project, it uses the shared core schema with parameters ([rule G10](../../docs/rules/README.md)).

## Contents

| Path | What it is |
|---|---|
| [`project/README.md`](project/README.md) | Project introduction; copied into the upload |
| [`tools/build_upload.py`](tools/build_upload.py) | Translator from the Zenodo dataset and notebooks |
| `upload/` (generated, not in git) | 2793 entries |

## How the records were mapped

- **Samples.** 625 compositions × 3 replicates = 1875 sonicated samples, named by composition and replicate (`PRG_CDSE_Cd0.05-Se0.1-OA0.25-OAm0.125-r2_…`). Replicate 1 also has its 625 precursor mixtures as intermediate samples (`…-r1-formulated`), because they were measured before sonication; the sonicated samples are `derived_from` them. Replicates 2 and 3 were not measured before sonication, so formulation and sonication are steps of one run.
- **Ingredients.** Molar concentrations in the 0.5 mL mixture (planned); Cd and Se come from the replicate's TOP stocks; 1-octadecene is the balance.
- **Plate reads.** 8 assembled exports (UV-Vis and PL; before and after sonication for replicate 1) became 56 entries, one per plate and read, plus 56 NXoptical_spectroscopy files (one folder per read). Each entry shows a plot of all wells, keeps the export as produced and carries the dilution, plate type and excitation wavelength. Each sample's own entry plots its UV-Vis and PL spectra (replicate 1's pre-sonication spectra are on its precursor-mixture entry), labelled with the read and preparation.
- **Analyses.** The published per-sample optical features are written to each sample as result parameters (*peak wavelength of absorbance (first excitonic peak)*, *diameter of particles*, *peak wavelength of photoluminescence (excitation 325 nm)*, *Stokes shift*, …) and kept in an analysis entry with the table and notebooks; NA (no peak) stays blank. SHAP has its own analysis entry.
- **SAXS subset.** 10 compositions made again, sonicated (row B) and not (row A): UV-Vis read (BioTek export with its real date and time), SAXS curves as made and diluted (NXcanSAS, with the WAXS/MAXS/SAXS files), and 18 McSAS fits whose summary statistics are parsed into the analysis entries.

## What could not be recovered (recorded as issues)

| Issue | Where |
|---|---|
| Two exports have no wavelength axis (row numbers, or nothing); the axis of the matching exports is used | Replicate 1 UV-Vis and PL plate reads |
| Synthesis dates of replicates 2 and 3, and all read dates of the assembled exports | Samples, runs, plate reads |
| UV-Vis exports reach 900 nm and PL starts at 370 nm; the paper says 300–700 nm | Campaign |
| SAXS dilution: "5-fold" in the paper, "dil2" in file names; n-decane background not in the dataset | SAXS entries, campaign |
| Synthesis plate labware differs between paper and OT-2 table; no chemical lots | Campaign, chemicals |
| Two McSAS-fit parameters have no stated units; one subset sample gave no SAXS signal | Analyses, campaign |

## Rebuild and check

Source data (not in git), in `source_data/`: [Zenodo 10.5281/zenodo.7709445](https://doi.org/10.5281/zenodo.7709445) unzipped (`Politi_HT_Sonochemical_MAP_Supplementary_Data/`) and the SHAP notebooks folder [`qdots/` of pozzo-research-group/papers](https://github.com/pozzo-research-group/papers/tree/779bcf9d772b81d35d418272b01c5c0d3c5c6266/qdots) (commit 779bcf9). From this folder:

```bash
python tools/build_upload.py source_data/Politi_HT_Sonochemical_MAP_Supplementary_Data source_data/qdots upload
python ../../tools/validate_upload.py upload /tmp/cdse-processed
```
