# PRG data rules

> **For:** everyone in the group who makes or measures samples. New to this? Read [START_HERE.md](../START_HERE.md) first.
> **One home for all rules:** this page has the rules for all data and the ID conventions; each technique has its own page for what is specific to it.
> The same rules apply to every project and to old data translated into the system; anything that cannot be recovered stays blank.

## Keep your laboratory notebook

These rules and NOMAD **do not replace your laboratory notebook**. NOMAD holds the structured record: samples, amounts, settings, files and their links, made to be searched and reused. Your notebook remains the place for what you observe and think while you work: colours, precipitates, unexpected events, failed attempts, ideas, sketches and decisions. Many of these only turn out to matter later. The notebook is also often the record that research integrity, intellectual property and safety reviews rely on.

They work together:

- **Write in the notebook as you work**, following good practice: dated entries, in ink or a group-approved electronic notebook, nothing erased (strike through with a single line), and observations written down when they happen, not reconstructed later.
- **Cross-reference both ways**: write the lab IDs (samples, runs, campaign) in the notebook, and put the notebook reference (e.g. "Notebook 3, p. 45") in the notes of the NOMAD run or sample.
- **Carry over what matters for the data**: an observation that affects how a result should be read (a cloudy sample, a spill, an instrument fault) also goes into NOMAD, as a note or an issue (G7).
- **Attach scans or photos** of the relevant notebook pages to the run when they explain the data.
- **Follow the group's and the university's notebook policies** on format, storage and retention; NOMAD adds to them and does not change them.

## Find the rules for your work

| You are… | Read |
|---|---|
| making samples (by hand or robot), preparing stocks | [Synthesis](SYNTHESIS.md) |
| measuring SAXS, WAXS, USAXS, SANS or USANS | [Scattering](SCATTERING.md) |
| measuring UV-Vis, photoluminescence, fluorescence, FTIR or Raman | [Spectroscopy](SPECTROSCOPY.md) |
| imaging with TEM, STEM, SEM, AFM or an optical microscope | [Microscopy](MICROSCOPY.md) |
| measuring electrochemistry, DLS, TGA, DSC, GPC, NMR, XRD, XPS, running simulations, or using a new technique | [Other techniques](OTHER_TECHNIQUES.md) |
| choosing the file format to upload, for any technique | [Standard formats](FORMATS.md) |
| naming anything | [Identifiers](#identifiers) below |

Each technique page lists its rules with reasons, what to record (required and recommended), file formats, and the NOMAD schema sections to use. The rules below apply to all of them.

## Rules for all data

The last column says what helps you **today**; *planned* means the tool does not exist yet. A rule whose tool is missing costs you time, so say so and it can wait.

| # | Rule | Why | Help available now |
|---|---|---|---|
| **G1** | **Give every sample its ID before you make it** ([format below](#identifiers)). Never reuse or renumber. Your own labels, robot UUIDs and well positions are kept as aliases. | A permanent ID connects a sample to every measurement, analysis and paper that uses it, for people and software. IDs assigned after the fact collide, change and leave records nobody can match up. | The workbook build mints IDs ([SPREADSHEET.md](../SPREADSHEET.md)). *Planned:* labels. |
| **G2** | **Put the ID where the instrument records it**: sample-name field, header or file name. Where an instrument or facility cannot take it, upload the position-to-ID list with the data. | A file that carries the ID links itself to its sample; otherwise the link must be reconstructed from memory or plate maps, and errors creep in. | Type it at the instrument. *Planned:* parsers that attach files by ID. |
| **G3** | **Leave a value blank when it is unknown or does not apply**, never 0, "-" or "n/a". Put units in column headers, and **define every column** you record. | Blanks keep searches and statistics honest, because a placeholder is read as a real value. Units and definitions make every number reusable without guessing. | Campaign workbook; the build rejects placeholders; schema field descriptions. |
| **G4** | **Standard format first.** Upload every measurement in the standard format NOMAD reads directly (NeXus for scattering, optical spectroscopy, Raman, ellipsometry, electron microscopy, scanning probe, XPS, …; see [Standard formats](FORMATS.md)), **together with** the original file as produced. Where no standard exists, use the [fallback](FORMATS.md#fallback-when-no-standard-exists): open CSV with units, and the data in the entry with a figure so NOMAD shows them. | Standard files are read, plotted and searched by NOMAD and opened by the community's tools without custom code; originals hold everything else. Data that only open in vendor software are lost when the software is. | Writers in `tools/prg_eln` (NXcanSAS, NXoptical_spectroscopy); NOMAD's NeXus data converter and pynxtools readers (EM, SPM, Raman, ellipsometry, XPS); the validator flags missing standard files. |
| **G5** | **Preparing a sample for a measurement is not a new sample**: dilution, solvent, cell, substrate or plate loading go on the measurement. **One read of many samples is one measurement** (plate, holder, grid, wafer, tray), with **one result per sample** linked to it by position or label. **Every sample's entry shows its own data** from every measurement: curves and spectra as plots, images as thumbnails, each labelled with the measurement and how the sample was prepared. | The result belongs to the sample, while the preparation explains how the signal was obtained. One entry per read matches how the instrument works; per-sample results and views let anyone open a sample and see everything measured on it, without searching through plates. | Measurement fields `sample_preparation`, `dilution_factor`, `container`; per-sample results (`SpectrumResult`, `ScatteringCurveResult`, `PRGSampleResult`); the tools add the sample views automatically. |
| **G6** | **Derived values are analyses**: peak positions, sizes, fits and models come from an analysis entry naming its inputs, method, software and version. Values for one sample are also written to that sample, marked as derived. | A derived number is only as good as its method; recording it lets anyone repeat or improve the analysis, and keeping it on the sample makes it searchable. | `PRGAnalysis` entries; per-sample fields in the project schema. |
| **G7** | **Write down deviations, conflicts and open questions**; don't resolve them silently. | A documented conflict can be checked and resolved later; an undocumented one cannot even be noticed. | Step deviations; issues on every entry. |
| **G8** | **Upload as you go**, to the campaign's one living upload, after each batch, session or beamtime. Never delete and rebuild it. | Records are most complete right after the work; coauthors see results immediately; the data are ready at publication; links and bookmarks stay valid. | `prg_batch.py build` then `nomad_client.py add`; NOMAD web upload; Claude Code. |
| **G9** | **Keep a project README** ([template](../templates/PROJECT_README.md)): overview, goals, approach, and what your sample names mean. | Readers, whether a new student, a reviewer or you years later, need the context before the numbers make sense. | The template; builds put it in every upload. |

## Identifiers

An ID has parts separated by underscores; hyphens appear only inside a part. Add `-2` to the descriptor only if an ID would otherwise repeat.

| Entry | Pattern | Example | Scope |
|---|---|---|---|
| Sample (including stocks and intermediates) | `PRG_<PROJECT>_<descriptor>_<YYYYMMDD>` (day made) | `PRG_SILICA_T2.9-N7.2-E26-C2.6-F1.4_20250329` | project |
| Substance (chemical) | `PRG_SUB_<substance>_<supplier>-<product>_<lot>` (omit unknown parts) | `PRG_SUB_TEOS_Aldrich_WXBC2231V` | group |
| Run | `PRG_<PROJECT>_RUN_<descriptor>_<YYYYMMDD>` (day started) | `PRG_P3HT_RUN_heat-press-150C_20230816` | project |
| Measurement | `PRG_<PROJECT>_<TECHNIQUE>_<descriptor>_<YYYYMMDD>` (day measured) | `PRG_P3HT_SAXS_RRa-01wt-150C_20230816`; a plate read: `PRG_CDSE_UVVIS_r2-plate3_20220504` | project |
| Analysis | `PRG_<PROJECT>_ANALYSIS_<descriptor>_<YYYYMMDD>` | `PRG_CDSE_ANALYSIS_optical-peaks_20220526` | project |
| Sample set | `PRG_<PROJECT>_SET_<descriptor>` | `PRG_SILICA_SET_Sobol-batch-APS-2025-03` | project |
| Campaign | `PRG_<PROJECT>_CAMP_<descriptor>` | `PRG_P3HT_CAMP_RRa-P3HT-SIS-films` | project |
| Instrument | `PRG_INS_<descriptor>` | `PRG_INS_Xeuss-3.0` | group |
| Protocol | `PRG_PROT_<descriptor>_v<version>` | `PRG_PROT_mesoporous-silica-Jubilee-batch_v1.0` | group |

- **`<PROJECT>`** is a registered code of 2–8 capitals or digits (list: [`schema/projects.yaml`](../../schema/projects.yaml)). Ask Lilo for one.
- **The descriptor says what distinguishes the sample**, its composition or processing, never a batch counter: `RRa-05wt-150C` (5 wt% RRa-P3HT, pressed at 150 °C); `T2.9-N7.2-E26-C2.6-F1.4` (TEOS, ammonia, ethanol in vol%; CTAB, F127 in mg/mL). Mark replicates and controls (`-r2`, `-ctrl1`). Explain the code in your project README.
- **Group-wide entries are shared** across projects: reuse the existing `PRG_SUB_…`, `PRG_INS_…` or `PRG_PROT_…` ID if the item is already registered.
- **Old data without dates** use the earliest documented date, with an issue saying so, so the ID stays valid without pretending to know more than the records show.
- **IDs are checked** by the tools ([`tools/prg_eln/ids.py`](../../tools/prg_eln/ids.py)) and by the validator.

## What we are *not* asking

- No hand-cleaning of old data; anything nobody knows stays blank.
- No fields beyond the small required core; the rest is optional.
- No fixed notebook style; free-text notes are always welcome.
- No new rule without a tool that makes it easy.
