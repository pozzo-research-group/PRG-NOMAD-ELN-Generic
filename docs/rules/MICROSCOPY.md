# Rules: microscopy (TEM, STEM, SEM, AFM, optical)

> Adds to the [rules for all data](README.md) (G1–G10). Standards: NeXus **NXem** (electron microscopy), **NXafm/NXstm** (scanning probe); calibrated OME-TIFF for optical.

| # | Rule |
|---|---|
| **MIC-1** | **Keep original files** (DM3/DM4, EMD, vendor TIFF; IBW, SPM), never only pictures or screenshots; one folder per session and sample. |
| **MIC-2** | **Scale comes from the file's calibration**, not the scale bar; record pixel size, magnification, calibration. |
| **MIC-3** | **Record imaging conditions**: voltage, mode, detector, probe current, working distance, dose; AFM tip, mode, scan rate, set point. |
| **MIC-4** | **Record specimen preparation** (G5): grid or substrate, dilution, deposition, washing, staining, coating, drying. |
| **MIC-5** | **Record how images were chosen**: number, fields sampled, random or selected. |
| **MIC-6** | **Sizes and counts (G6)**: software and version, thresholds, particles counted, size definition, image set. |
| **MIC-7** | **EDS/EELS maps keep their spectra and calibration**, not only coloured maps. |
| **MIC-8** | **Many samples in one session**: record position → sample before imaging; name files by position or ID. |

**Required per session:** sample ID, instrument, date, technique and mode, original files, pixel size, voltage (EM) or tip and mode (AFM), preparation. **Recommended:** detector, dose, working distance, image selection, calibration standard.

**Files:** originals plus NXem or NXafm/NXstm made with NOMAD's *NeXus data converter* or `dataconverter` ([FORMATS](FORMATS.md)); optical images as OME-TIFF (no JPEG for data); segmentation masks, particle tables and scripts on the analysis.

**Schema:** `PRGMeasurement` (technique, `raw_files`, `sample_preparation`) with NXem files in `nexus_files` (`nexus.convert`), previews in its `figures` (`image_figures`) and settings as `parameters` (`nexus.tfs_settings` reads Thermo Fisher TIFFs): settings shared by all images on the measurement, per-image settings in one result per image. Many samples in one session: one measurement with one `PRGSampleResult` per sample; thumbnails on each sample (`add_sample_image`); sizing as `PRGAnalysis`.
