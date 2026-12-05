# Example: sonochemical CdSe nanocrystals (project CDSE)

The third campaign translated into the group's data standard, and the first one built around optical spectroscopy and well plates. Source: Politi et al., *A high-throughput workflow for the synthesis of CdSe nanocrystals using a sonochemical materials acceleration platform*, Digital Discovery 2023, 2, 1042 ([10.1039/d3dd00033h](https://doi.org/10.1039/d3dd00033h)); dataset [Zenodo 10.5281/zenodo.7709445](https://doi.org/10.5281/zenodo.7709445); SHAP code [pozzo-research-group/papers/qdots](https://github.com/pozzo-research-group/papers/tree/main/qdots).

It uses the same rules, core schema and toolkit as [P3HT](../p3ht-sis-preview/README.md) and [SILICA](../silica-solgel/README.md). The project introduction is [project/README.md](project/README.md).

## Contents

| Path | What it is |
|---|---|
| [`project/README.md`](project/README.md) | **The project introduction** (overview, goals, design space, sample-name legend, known issues). Copied into the upload and linked from the campaign. |
| [`schema/prg_cdse.archive.yaml`](schema/prg_cdse.archive.yaml) | Project schema: `CdSeSample` (four concentrations, replicate, sonicated, and the optical results derived for each sample). |
| [`tools/build_upload.py`](tools/build_upload.py) | Translator, built on the shared toolkit. |
| `upload/` (generated, not in git) | 3079 files, 164 MB: 2700 entries (2662 ELN + 38 NXcanSAS). |

## What was new, and how it was solved generically

| Needed for this dataset | Generic change (shared core or toolkit) | Effect on P3HT and SILICA |
|---|---|---|
| 96 spectra per plate read, in one export | `SpectroscopyMeasurement` + `SpectrumResult`: one entry per plate read with an overview plot of all wells; one result per well linked to its sample; the read also written as NeXus **NXoptical_spectroscopy** (`tools/prg_eln/nxoptical.py`), which NOMAD plots with H5Web | none (new sections) |
| Plate-reader exports | `tools/prg_eln/spectra.py`: column-per-well tables, BioTek Gen5 exports with their metadata (date, reader, plate type, range) | none |
| Derived results (peaks, sizes, McSAS, SHAP) | `PRGAnalysis` entries with inputs, code, result files and parameters; ID `PRG_<PROJECT>_ANALYSIS_…` | none |
| Concentrations in mol/L | `molar_concentration` on ingredients; workbook units `M`, `mM` | none |
| Dilution before measurement | `sample_preparation`, `dilution_factor`, `container` on every measurement | none |
| Exact names for 0.125 M levels | name-template format `{column:g}` | none |

P3HT and SILICA were rebuilt and re-validated with the extended core (no changes to their entries other than the schema copy).

## How the records were mapped

- **Samples.** 625 compositions × 3 replicates = 1875 sonicated samples, named by composition and replicate (`PRG_CDSE_Cd0.05-Se0.1-OA0.25-OAm0.125-r2_…`). Replicate 1 also has its 625 precursor mixtures as intermediate samples (`…-r1-formulated`), because they were measured before sonication; the sonicated samples are `derived_from` them. Replicates 2 and 3 were not measured before sonication, so formulation and sonication are steps of one run.
- **Ingredients.** Molar concentrations in the 0.5 mL mixture (planned); Cd and Se come from the replicate's TOP stocks; 1-octadecene is the balance.
- **Plate reads.** 8 assembled exports (UV-Vis and PL; before and after sonication for replicate 1) became 56 entries, one per plate and read, plus 56 NXoptical_spectroscopy files (one folder per read). Each entry shows a plot of all wells, keeps the export as produced and carries the dilution, plate type and excitation wavelength. Each sample's own entry plots its UV-Vis and PL spectra (replicate 1's pre-sonication spectra are on its precursor-mixture entry), labelled with the read and preparation.
- **Analyses.** The published per-sample optical features are written to each sample (`abs_peak_wavelength`, `estimated_diameter`, `pl_peak_wavelength`, `stokes_shift`, …) and kept in an analysis entry with the table and notebooks; NA (no peak) stays blank. SHAP has its own analysis entry.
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

```bash
DATA="../../Background Docs/2023_DigitalDiscovery_Politi_Sonochemical-CdSe-Nanocrystals"
python tools/build_upload.py "$DATA/data/zenodo-7709445_CdSe_UVVis-PL-SAXS/Politi_HT_Sonochemical_MAP_Supplementary_Data" \
    "$DATA/data/github-papers_qdots" "$DATA/supplementary/Politi2023_ESI_d3dd00033h1.pdf" upload
python ../../tools/validate_upload.py upload /tmp/cdse-processed
```
