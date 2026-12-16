# Rules: optical spectroscopy (UV-Vis, PL, fluorescence, IR, Raman)

> Adds to the [rules for all data](README.md) (G1–G10). Standard: NeXus **NXoptical_spectroscopy** (NXraman for Raman). For plate reads, the plate map (well → sample ID) is part of the data.

| # | Rule |
|---|---|
| **SPEC-1** | **Keep the instrument's own export** with its header (date, reader, settings, plate type); keep originals when combining reads. |
| **SPEC-2** | **Record preparation**: solvent, dilution, concentration, path length or plate type and fill volume, temperature, time since synthesis. |
| **SPEC-3** | **Record the blank** and whether it was subtracted (by the instrument or later). |
| **SPEC-4** | **Record acquisition settings**: range and step, bandwidth, integration or read speed, gain; for emission also excitation wavelength, emission range, filters. |
| **SPEC-5** | **Stay in the linear range or say you did not** (absorbance below ~1–1.5; inner filter for PL). |
| **SPEC-6** | **Quantum yields need their reference** dye, its yield, solvent and refractive-index correction. |
| **SPEC-7** | **IR/Raman: record excitation and calibration** (laser, power, objective, accumulations; ATR or transmission; wavenumber standard). |
| **SPEC-8** | **Derived values (G6)**: peak method and range, sizing curve and reference, baseline, software and version. |
| **SPEC-9** | **Empty, saturated or failed wells are recorded, not dropped**: values blank, reason noted. |

**Required per read:** sample IDs and positions, instrument, date and time, mode, wavelength range, file as produced, preparation. **Recommended:** blank, step, bandwidth, gain, excitation, temperature, time since synthesis.

**Files:** the export as produced (e.g. BioTek Gen5) plus **NXoptical_spectroscopy**, one file per read; for a plate, a 2D array (one row per well) with sample IDs and positions. The toolkit reads column-per-well tables and BioTek exports (`spectra.py`) and writes the NeXus file (`nxoptical.py`). Experiment type `transmission spectroscopy` or `photoluminescence`.

**Schema:** `SpectroscopyMeasurement` (overview plot of all spectra, `nexus_file`) with one `SpectrumResult` per sample, or per spectrum of a time series (time since start and other conditions in its `values`); each sample's spectra on its own entry (`add_sample_spectrum`); peaks and sizes as `PRGAnalysis` plus per-sample fields. In the workbook: one measurements row per read with `container` (plate).
