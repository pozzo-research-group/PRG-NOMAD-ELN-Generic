# Example: heat-pressed P3HT/SIS films (project P3HT)

The first campaign translated into the group's data standard: manual synthesis followed by laboratory SAXS and USAXS. Source: Scheiwiller, Mata & Pozzo, *Soft Matter* 2024, 20, 6247 ([10.1039/d4sm00495g](https://doi.org/10.1039/d4sm00495g)), and its ESI raw-data archive.

It uses the same rules ([docs/rules](../../docs/rules/README.md)), core schema ([`schema/prg_eln.archive.yaml`](../../schema/prg_eln.archive.yaml)) and toolkit ([`tools/prg_eln/`](../../tools/prg_eln/__init__.py)) as [SILICA](../silica-solgel/README.md) and [CDSE](../cdse-sonochem/README.md). The project introduction is [project/README.md](project/README.md); the current NOMAD upload is listed in [STATUS](../../docs/dev/STATUS.md).

## Contents

| Path | What it is |
|---|---|
| [`project/README.md`](project/README.md) | **The project introduction** (overview, goals, design space, sample-name legend, known issues). Copied into the upload and linked from the campaign. |
| [`workbook/P3HT_campaign.xlsx`](workbook/P3HT_campaign.xlsx) | **The campaign as a student would record it** for `tools/prg_batch.py build` ([SPREADSHEET.md](../../docs/SPREADSHEET.md)); made from the published records by [`workbook/make_workbook.py`](workbook/make_workbook.py). Gives the same samples and IDs as the translator. |
| [`schema/prg_p3ht.archive.yaml`](schema/prg_p3ht.archive.yaml) | Project schema: `P3HTFilmSample` (composition and pressing variables) and `P3HTFilmDesignTable` (design-table route). |
| [`tools/build_upload.py`](tools/build_upload.py) | Translator from the legacy ESI tables and XSACT files, built on the shared toolkit. |
| [`design-table-upload/`](design-table-upload/) | Alternative route: NOMAD's tabular parser creates the sample entries from a CSV (needs a server; not yet tested there). |
| [`tools/export_preview_data.py`](tools/export_preview_data.py), [`preview/`](preview/) | A static visual preview of the processed entries. |
| `upload/` (generated, not in git) | 108 files: 85 entries (65 ELN + 20 NXcanSAS). |

## How the records were mapped

```mermaid
flowchart LR
  S[RRa-P3HT, PS-PI-PS, chloroform<br/>PRGSubstance] --> C[Solution casting<br/>PRGSynthesisRun]
  C --> F[13 cast films<br/>intermediate samples]
  C --> A[4 as-cast films]
  F --> P[Pressing at 110 / 150 / 250 °C<br/>3 runs]
  P --> X[13 pressed films]
  A & X --> M[16 SAXS + 4 USAXS<br/>ScatteringCurveMeasurement → NXcanSAS]
```

- **Samples.** One ID per film, named by composition and processing (`PRG_P3HT_RRa-01wt-150C_20230816`); every legacy identifier is an alias. One film had five (SAXS table #452, USAXS table #404, two lab labels, well `Overnight_Run:C4`). Each pressed film is `derived_from` its cast film, which is an intermediate sample because the provenance chain needs it.
- **Curves.** SAXS files are linked to samples by the well code in their header, USAXS files by their sample-name header. Each `.dat` is kept and converted to NXcanSAS; the campaign graph groups them by processing condition.
- **Times.** Xeuss file times are converted from Seattle local time.

## What could not be recovered (recorded as issues)

| Issue | Where |
|---|---|
| No synthesis dates: IDs use the series' first SAXS date (2023-08-16) | Samples, runs |
| Rest after pressing: 30 min in the table, 60 min cooling in the paper | Press runs |
| Undocumented "Align" column (value kept as a parameter) | Samples |
| No lots, dates received or storage for the polymers | Substances |
| "0 °C" placeholder for as-cast films in the legacy table (left blank here) | — |

Not yet included: the regioregular P3HT series, intentionally aligned films, SANS, TGA and DSC.

## Rebuild and check

```bash
ESI="../../Background Docs/2024_SoftMatter_Scheiwiller_P3HT-SIS-Elastomer-Blends"
python tools/build_upload.py "$ESI/data/RSC-ESI-d4sm00495g1_RawData" "$ESI/supplementary/Scheiwiller2024_ESI_d4sm00495g2.pdf" upload
python ../../tools/validate_upload.py upload /tmp/p3ht-processed      # environment: docs/dev/STATUS.md
python tools/export_preview_data.py upload /tmp/p3ht-processed preview/data.json
```
