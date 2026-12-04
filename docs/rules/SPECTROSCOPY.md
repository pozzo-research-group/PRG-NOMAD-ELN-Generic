# Data rules: optical spectroscopy (UV-Vis, photoluminescence, fluorescence, IR, Raman)

> **For:** cuvette and plate-reader measurements (UV-Vis absorbance, photoluminescence/fluorescence) and vibrational spectroscopy (FTIR, Raman).
> **Builds on:** the [rules for all data](README.md) (G1–G9) and the [ID conventions](README.md#identifiers). Standard format: **NeXus NXoptical_spectroscopy** (FAIRmat), which NOMAD reads and plots; NXraman for Raman. Vendor exports are kept as produced; JCAMP-DX remains the exchange format for IR and Raman.
> **Other techniques:** [synthesis](SYNTHESIS.md) · [scattering](SCATTERING.md) · [microscopy](MICROSCOPY.md) · [other measurements](OTHER_TECHNIQUES.md).

## Rules

These add to the [rules for all data](README.md): G2 (sample ID in the file), G4 (files as produced + standard format), G5 (preparation on the measurement), G6 (derived values as analyses) and the others apply as written. For plate reads, the plate map (well → sample ID) is part of the data.

| # | Rule | Why |
|---|---|---|
| **SPEC-1** | **Keep the instrument's own export** (with its header: date, reader, settings, plate type), not only a reassembled table. If you combine reads, keep the originals too. | The header holds the settings and the real measurement time; combined tables lose both, and sometimes the wavelength axis. |
| **SPEC-2** | **Record the measurement preparation**: solvent, dilution factor, concentration, cuvette path length or plate type and fill volume, temperature, time since synthesis. | Absorbance and emission scale with concentration and path length; without them spectra cannot be compared. |
| **SPEC-3** | **Record the blank or reference**: solvent, empty well or cuvette, and whether it was subtracted by the instrument or later. | Baselines dominate weak signals; readers must know whether a spectrum is raw or corrected. |
| **SPEC-4** | **Record acquisition settings**: wavelength range and step, bandwidth or slit, integration time or read speed, detector gain; for emission also the excitation wavelength and bandwidth, emission range and filters. | Emission intensities depend on gain, slits and integration; without them spectra from different sessions cannot be compared. |
| **SPEC-5** | **Stay in the linear range, or say you did not**: absorbance roughly below 1 to 1.5, and inner-filter conditions for photoluminescence (dilute samples or correct for absorbance). | Saturated or inner-filter-affected spectra distort peak shapes and intensities. |
| **SPEC-6** | **Quantum yields need their reference**: reference dye, its literature yield, solvent and refractive-index correction. | A relative quantum yield is meaningless without its reference. |
| **SPEC-7** | **IR and Raman: record excitation and calibration**: laser wavelength and power, objective, accumulations and exposure; ATR crystal or transmission geometry; wavenumber calibration standard (e.g. silicon at 520.7 cm⁻¹). | Peak positions and intensities depend on these settings and on calibration. |
| **SPEC-8** | **For derived values (G6), record**: peak-finding or fitting method and range, sizing curve and its literature reference, baseline correction, software and version. | Peak positions and sizes depend on these choices; recording them lets others repeat or improve the analysis. |
| **SPEC-9** | **Empty, saturated or failed wells are recorded, not dropped**: leave values empty and note why. | Missing data that are explained can be trusted; silently missing data raise doubts about everything else. |

## What to record

| Level | Each read (one sample or one plate) |
|---|---|
| **Required** | sample ID(s) and positions, instrument, date and time, technique and mode (absorbance, emission, excitation, IR, Raman), wavelength or wavenumber range, data file as produced, preparation (solvent, dilution, path length or plate type) |
| **Recommended** | blank/reference and whether subtracted, step and bandwidth, integration and gain, excitation wavelength and bandwidth (emission), temperature, time since synthesis, quantum-yield reference, IR/Raman laser and calibration |

## Files and formats

Formats for all techniques: [Standard formats](FORMATS.md). For optical spectroscopy:

- **Instrument export as produced** (e.g. BioTek Gen5 `.xlsx`/`.csv`, spectrometer `.txt`, OPUS, WiRE), with its header.
- **Standard format: NeXus NXoptical_spectroscopy** (`.nxs`), written by the tools next to the export: one file per read; for a plate, the spectra form a 2D array (one row per well) with the sample IDs and positions; missing points stay empty. Experiment type `transmission spectroscopy` (UV-Vis absorbance) or `photoluminescence`; excitation wavelength in the incident beam. NOMAD shows it as an "Optical_spectroscopy Experiment" with the H5Web viewer.
- **Open table** for input: one column per sample or well, first column the wavelength (nm), units in the header. The toolkit reads it and BioTek Gen5 exports (`tools/prg_eln/spectra.py`), and writes the NeXus file (`tools/prg_eln/nxoptical.py`).
- **Raman and FTIR**: standards as listed in [Standard formats](FORMATS.md) (NXraman; NXoptical_spectroscopy with JCAMP-DX alongside for IR).

## In NOMAD (schema)

| Concept | Section | Status |
|---|---|---|
| A read of one sample or a whole plate, **with an overview plot of all spectra on the entry** | `SpectroscopyMeasurement` (container, preparation, dilution factor, plate type, excitation wavelength, wavelength range and step, data file, `nexus_file` → NXoptical_spectroscopy entry, `figures`) | available |
| One spectrum of one sample | `SpectrumResult` (sample, position, wavelength, signal, signal label and unit, peak values) | available |
| **A sample's own spectra on the sample's entry** | figures on `PRGSample`, one per technique, one trace per read labelled with the read ID and preparation (dilution, solvent, instrument); added automatically by the tools | available |
| From the campaign workbook | a measurements row with `container` (plate) and a file whose columns are wells or sample labels; or `sample` and a one-spectrum file | available |
| Peak finding, sizing, fits, machine learning | `PRGAnalysis` + per-sample fields in the project schema | available |
| Wavenumber axis (cm⁻¹) for IR/Raman | `SpectrumResult` field | planned (use parameters meanwhile) |
| Instrument parsers matching files by sample ID | plugin | planned |

**Where to see the spectra in NOMAD:** the **sample's entry** shows that sample's spectra from every read, next to its composition; the **measurement entry** shows all spectra of the read together; its **NXoptical_spectroscopy entry** opens them in H5Web (2D map or single rows).

## Why it matters

Spectra are the most frequent measurements in high-throughput work and the first data used to train models that link synthesis to properties. They are only comparable across plates, sessions and projects when concentration, path length, settings and baselines are known for every spectrum.
