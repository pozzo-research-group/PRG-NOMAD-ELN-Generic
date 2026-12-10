# Example: automated sol–gel silica (project SILICA)

Robotic campaign translated into the group's standard. Source: Pelkie, Yung, Wylie, Pozzo, *Accelerated sol–gel synthesis of nanoporous silica via integrated small angle X-ray scattering with an open-source automation platform*, Digital Discovery 2025, 4, 3018 ([10.1039/d5dd00274e](https://doi.org/10.1039/d5dd00274e)), and its dataset ([Zenodo 10.5281/zenodo.16994907](https://doi.org/10.5281/zenodo.16994907)).

Contents of the upload: [project/README.md](project/README.md). Shared rules, core schema and toolkit as for every project ([NEW_PROJECT.md](../../docs/NEW_PROJECT.md)). Samples are plain core samples; composition, processing and results are parameters named from the group's terms ([rule G10](../../docs/rules/README.md), [`schema/parameters.yaml`](../../schema/parameters.yaml)), so they search together with every other project.

## Contents

| Path | What it is |
|---|---|
| [`project/README.md`](project/README.md) | Project introduction; copied into the upload |
| [`workbook/SILICA_campaign.xlsx`](workbook/SILICA_campaign.xlsx) | The campaign as a student would record it (same samples and IDs as the translator); made by [`make_workbook.py`](workbook/make_workbook.py) |
| [`tools/build_upload.py`](tools/build_upload.py) | Translator from the published records |
| `upload/` (generated, not in git) | 357 entries |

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

Not translated: the fully automated run of 2025-03-28, DLS, electron microscopy, SasView fits.

## Rebuild and check

```bash
DATA="../../Background Docs/2025_DigitalDiscovery_Pelkie_Automated-Sol-Gel-Silica-SAXS"
python tools/build_upload.py "$DATA/data/zenodo-16994907_automated-mesoporous-silica_data-and-code/automated-mesoporous-silica-main" upload
python ../../tools/validate_upload.py upload /tmp/silica-processed     # needs nomad-lab (see docs/dev/STATUS.md)
```
