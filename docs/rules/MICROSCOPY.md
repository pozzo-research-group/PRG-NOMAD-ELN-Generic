# Data rules: microscopy (TEM, STEM, SEM, AFM, optical)

> **For:** electron microscopy (TEM, STEM, SEM, with EDS/EELS), scanning probe microscopy (AFM) and optical microscopy.
> **Builds on:** the [rules for all data](README.md) (G1–G9) and the [ID conventions](README.md#identifiers). Community practice followed here: keep original vendor files with their metadata, open image formats with calibration (TIFF/OME-TIFF), and FAIRmat's NeXus definitions for electron microscopy (NXem) as the long-term standard.
> **Other techniques:** [synthesis](SYNTHESIS.md) · [scattering](SCATTERING.md) · [spectroscopy](SPECTROSCOPY.md) · [other measurements](OTHER_TECHNIQUES.md).

## Rules

These add to the [rules for all data](README.md): G2 (sample ID in the file), G4 (files as produced + standard format), G5 (preparation on the measurement), G6 (derived values as analyses) and the others apply as written.

| # | Rule | Why |
|---|---|---|
| **MIC-1** | **Keep the original files** (DM3/DM4, EMD, SER/EMI, vendor TIFF; AFM IBW, SPM, NID), never only exported pictures or screenshots; keep image series together, one folder per session and sample. | Originals carry the pixel size, settings and full bit depth; pictures with burned-in scale bars cannot be measured reliably. |
| **MIC-2** | **The scale comes from the calibration in the file**, not from the scale bar. Record pixel size and magnification, and the calibration date or standard when known. | Sizes measured from scale bars carry avoidable errors of several percent. |
| **MIC-3** | **Record the imaging conditions**: accelerating voltage, mode (BF, DF, HAADF; SE, BSE), detector, spot size or probe current, working distance, dose or exposure; AFM tip, mode, scan rate, set point, resolution. | Contrast, resolution and beam damage depend on these; images taken under different conditions cannot be compared. |
| **MIC-4** | **Record the specimen preparation** (G5): grid or substrate, dilution and solvent, drop-casting or spin-coating, washing or ligand removal, staining, coating, drying. | Preparation creates artefacts (aggregation on drying, washing changes); readers must know what was imaged. |
| **MIC-5** | **Record how images were chosen**: number of images, fields of view and areas sampled, random or selected, and whether selected images are representative. | Microscopy shows small areas; statistics are only meaningful if the selection is known. |
| **MIC-6** | **For particle sizes and counts (G6), record**: software and version (e.g. Fiji/ImageJ), thresholds and filters, number of particles counted, size definition (diameter, Feret), and the image set used. | Sizes depend strongly on segmentation choices; with the method recorded they can be repeated and compared with scattering. |
| **MIC-7** | **Spectroscopic maps (EDS, EELS) keep their spectra and calibration**, not only the coloured maps. | Maps are interpretations of spectra; the spectra allow quantification and re-analysis. |
| **MIC-8** | **Imaging several samples in one session** (multi-sample holder, grid box, wafer, plate): record which position holds which sample before imaging, and name or group the files by position or sample ID. | Images are linked to the right sample only if the map from position to sample exists; afterwards it has to be reconstructed. |

## What to record

| Level | Each session (one sample) |
|---|---|
| **Required** | sample ID, instrument, date, technique and mode, original files, pixel size or magnification, accelerating voltage (EM) or tip and mode (AFM), specimen preparation |
| **Recommended** | detector, probe current or dose, working distance, number of images and how they were chosen, calibration standard, EDS/EELS settings, AFM scan rate and set point |

## Files and formats

- **Original vendor files**, as produced.
- **Standard format (G4):** electron microscopy as NeXus **NXem**, AFM/STM as **NXafm**/**NXstm**, converted with NOMAD's *NeXus data converter* or `dataconverter` (pynxtools-em, pynxtools-spm). NOMAD then reads and displays the images with their calibration. Details: [Standard formats](FORMATS.md).
- **Optical microscopy**: no NeXus definition yet; calibrated OME-TIFF plus the original. Avoid JPEG for data.
- **Analysis outputs**: segmentation masks, particle tables (CSV), macro or script used.
- **Large data** (tomography series, 4D-STEM, long movies): see [large files](FORMATS.md#large-files).

## In NOMAD (schema)

| Concept | Section | Status |
|---|---|---|
| A session on one sample, with files | `PRGMeasurement` (technique TEM, STEM, SEM, AFM; `raw_files`; `sample_preparation`; instrument) | available |
| A session on many samples at once (multi-sample holder, grid box, wafer map, well plate) | one `PRGMeasurement` with one `PRGSampleResult` per sample (position, its images, values) | available |
| Image thumbnails on each sample's entry | figures on `PRGSample`, added by the tools from TIFF/PNG files (full files stay with the measurement) | available |
| Particle sizing, counting, segmentation | `PRGAnalysis` (software, parameters, result files) + per-sample fields in the project schema | available |
| Typed microscopy settings (voltage, pixel size, mode, detector) | `MicroscopyMeasurement` in the core schema | planned (use parameters and description meanwhile) |
| Electron microscopy in NeXus NXem | central NOMAD has the pynxtools-em reader: convert vendor files to NXem with it and upload the `.nxs` | available on the server; not yet tested in our workflow |
| AFM/STM in NeXus (NXspm family) | central NOMAD has the pynxtools-spm reader | available on the server; not yet tested in our workflow |

## Why it matters

Microscopy gives direct images of what scattering and spectroscopy average over, which makes it essential for validating models, but only if the images can be measured again and their selection is known. Original files and recorded conditions make images quantitative data instead of illustrations.
