# Example: automated sol–gel silica (project SILICA)

The second campaign translated into the group's data standard, and the first robotic one. Source: Pelkie, Yung, Wylie, Pozzo, *Accelerated sol–gel synthesis of nanoporous silica via integrated small angle X-ray scattering with an open-source automation platform*, Digital Discovery 2025, 4, 3018 ([10.1039/d5dd00274e](https://doi.org/10.1039/d5dd00274e)), and its dataset ([Zenodo 10.5281/zenodo.16994907](https://doi.org/10.5281/zenodo.16994907)).

It uses the same rules ([DATA_RULES.md](../../docs/DATA_RULES.md)), core schema ([`schema/prg_eln.archive.yaml`](../../schema/prg_eln.archive.yaml)) and toolkit ([`tools/prg_eln/`](../../tools/prg_eln/)) as the [P3HT/SIS example](../p3ht-sis-preview/README.md). The only project-specific pieces are listed below. How to do the same for another project: [NEW_PROJECT.md](../../docs/NEW_PROJECT.md).

## Contents

| Path | What it is |
|---|---|
| [`workbook/SILICA_campaign.xlsx`](workbook/SILICA_campaign.xlsx) | **The campaign as a student would have recorded it**, one workbook for `tools/prg_batch.py build` ([docs/SPREADSHEET.md](../../docs/SPREADSHEET.md)); made from the published records by [`workbook/make_workbook.py`](workbook/make_workbook.py). It produces the same samples and IDs as the translator below. |
| [`project/README.md`](project/README.md) | **The project introduction** (overview, goals, approach, design space, sample-name legend, known issues). Copied to `README.md` at the root of the upload and linked from the campaign entry. |
| [`schema/prg_silica.archive.yaml`](schema/prg_silica.archive.yaml) | Project schema: `SilicaSolGelSample` extends the core `PRGSample` with the six design variables (TEOS, ammonia, water and ethanol volume fractions; CTAB and F127 concentrations) and the total volume. |
| [`tools/build_upload.py`](tools/build_upload.py) | Translator: reads the published records and writes the entries with the shared toolkit. |
| `upload/` (generated, not in git) | The upload folder (571 files, 36 MB) written by the build script (see Rebuild and check). The current copy is in NOMAD (see [STATUS](../../docs/dev/STATUS.md)). |

## What is in the upload (359 entries)

| Entries | Count | From |
|---|---|---|
| Substances `PRG_SUB_…` | 6 | Robot constants file (suppliers, lots, densities) and paper section 2.1. TEOS, ammonium hydroxide and ethanol carry lot numbers; water is "made on site" (Millipore Direct-Q). |
| Stock solutions (`kind: stock`) | 3 | TEOS in ethanol 1:1.85, CTAB 15 mg/mL, F127 50 mg/mL (paper section 2.3). |
| Samples `PRG_SILICA_<composition>_20250329` | 68 | Published composition table: 63 Sobol compositions and 5 controls. Robot UUID, dataset name and paper sample number (for 8 samples) are aliases. Components hold the planned volume of each stock or reagent. |
| Instruments | 4 | Science-Jubilee (acts as agent), Xeuss 3.0, APS 12-ID-E USAXS, hot plate. |
| Protocols | 2 | Stock preparation; robotic synthesis (9 steps with tools), citing Kim et al. 2010. |
| Synthesis runs | 2 | Stock preparation (manual); robotic batch synthesis (hybrid), with the control notebook, sample table, constants and configuration attached. |
| Sample set | 1 | The Sobol batch, with the sampling notebook and composition bounds as design files. |
| USAXS measurements | 68 | APS 12-ID-E, 2025-03-30/31. Reduced curve, unreduced fly scan (HDF5) and NXcanSAS in one folder per measurement. |
| SAXS measurements | 67 | Xeuss 3.0, 2025-04-11/12. Linked to samples by the robot UUID in the file header. |
| NXcanSAS curves | 135 | One NeXus entry per curve, plotted by NOMAD. |
| Campaign | 1 | Workflow: synthesis (stocks → robot run → 68 samples), then one sub-workflow per instrument. |
| Schema files | 2 | Core and project. |

## How the records were mapped

- **Identity and names.** The robot gave every sample a UUID; the dataset also uses names like `SobolBatch_18`, and the paper calls eight samples "Sample 1–8". Each sample now has one lab ID whose descriptor is its composition, e.g. `PRG_SILICA_T0.83-N1.8-E37-C5-F6.9_20250329 (dataset `SobolBatch_18`, paper sample 1)` (legend in [project/README.md](project/README.md)); the UUID, dataset name and paper number are aliases. The five controls share one composition and are `-ctrl1` … `-ctrl5` in synthesis order.
- **Dates.** The batch notebook, sample table and log name are dated 2025-03-29, the start of a 24-hour campaign. Sample IDs use that date; samples made after midnight would date to 2025-03-30, which the archived records cannot tell (issue on each sample).
- **Amounts.** The robot sample table gives the volume of each stock or reagent per sample (summing to the 10 mL target). These are recorded as `planned`, because the log of dispensed volumes was not archived.
- **SAXS link by header.** The Xeuss files carry the UUID in their sample fields; the translator links them that way and checks the published table agrees (it does for all 67).
- **USAXS link by table.** The beamline files record only the cartridge well (e.g. `A3_1`), so they are linked through the published table. The well, instrument run number and APS experiment number are kept.
- **Times.** File timestamps are converted with each instrument's time zone (Seattle, Chicago).

## What could not be recovered (recorded as issues)

| Issue | Where |
|---|---|
| Ammonium hydroxide supplier: Sigma in the paper, Fisher Scientific (lot 146981) in the robot constants file. The ID follows the run-time record. | Substance, campaign |
| Run log with per-sample times and dispensed volumes not archived. | Samples, run |
| CTAB and F127 lots, NH3 concentration of the ammonia solution not recorded. | Substances |
| USAXS empty-container background files named in the dataset README are not in the dataset; backgrounds for instrument IDs 2081–2108 are not specified. | USAXS measurements |
| Intensity units of the reduced USAXS curves are not stated in the files. | USAXS measurements |
| Two unreduced USAXS scans (`A1_0_1986.h5`, `A2_0_1987.h5`) belong to no sample in the table; kept unlinked. | Campaign |
| USAXS wavelength 0.5895 Å in the paper vs 0.5904 Å in the files (files recorded). | Campaign |
| Control 1 has no laboratory SAXS curve. | That sample |

Not translated yet: the fully automated run of 2025-03-28 (code only in the dataset), DLS, electron microscopy, and the SasView model fits of ESI section S2 (future Analysis entries).

## Rebuild and check

```bash
DATA="../../Background Docs/2025_DigitalDiscovery_Pelkie_Automated-Sol-Gel-Silica-SAXS"
python tools/build_upload.py "$DATA/data/zenodo-16994907_automated-mesoporous-silica_data-and-code/automated-mesoporous-silica-main" \
    "$DATA/supplementary/Pelkie2025_ESI_d5dd00274e2.pdf" upload
python ../../tools/validate_upload.py upload /tmp/silica-processed     # needs nomad-lab (see docs/dev/STATUS.md)
```

The build is reproducible (a rebuild changes no files) and safe in folders synced by iCloud or Dropbox: it writes into a staging folder and then updates the upload folder in place.
