# Data rules: small-angle scattering (SAXS, WAXS, USAXS, SANS, USANS)

> **For:** laboratory X-ray scattering (e.g. Xenocs Xeuss) and facility X-ray and neutron beamlines.
> **Builds on:** the [rules for all data](README.md) (G1–G9) and the [ID conventions](README.md#identifiers). Community practice followed here: the canSAS data format (NeXus NXcanSAS) and the published guidelines for reporting small-angle scattering data and models (Trewhella et al., *Acta Cryst.* D 2017).
> **Other techniques:** [synthesis](SYNTHESIS.md) · [spectroscopy](SPECTROSCOPY.md) · [microscopy](MICROSCOPY.md) · [other measurements](OTHER_TECHNIQUES.md).

## Rules

These add to the [rules for all data](README.md): G2 (sample ID in the file), G4 (files as produced + standard format), G5 (preparation on the measurement), G6 (derived values as analyses) and the others apply as written.

| # | Rule | Why |
|---|---|---|
| **SAS-1** | **Keep every level of data**: raw detector images (or a checksummed reference to them), reduced 1D curves per configuration, merged curves, and the reduction settings. | Reduction choices (masks, centres, merging ranges, subtraction weights) can be revisited only if the inputs are kept. |
| **SAS-2** | **Measure and record the backgrounds**: empty cell or capillary, solvent or matrix, dark current where relevant. Record them as their own measurements and name them on each sample measurement. | Subtraction is the largest source of error in SAS; a curve without its background cannot be re-processed or judged. |
| **SAS-3** | **State the intensity scale**: absolute (cm⁻¹, with the calibration standard and sample thickness) or arbitrary. Record transmission and thickness or path length. | Absolute intensities can be compared across instruments and used for concentrations and contrast; arbitrary ones cannot, and readers must know which they have. |
| **SAS-4** | **Record the geometry and beam**: wavelength or energy, sample-detector distance per configuration, beam size or collimation, exposure time, q range and q calibration (e.g. silver behenate). | The resolution and q range limit what can be concluded from a curve. |
| **SAS-5** | **Say how curves were combined and corrected**: which configurations were merged and over which q ranges and scale factors; for USAXS and USANS, whether the data are slit-smeared or desmeared and the slit length. | Merged or desmeared curves look like raw data but carry processing that changes their shape. |
| **SAS-6** | **Record the sample environment and state**: cell type and material, temperature, flow or shear, concentration, dilution and solvent, time since synthesis. | Structure in solution depends on concentration, temperature and age; interparticle effects vanish only at high dilution. |
| **SAS-7** | **Neutrons: record contrast**: deuteration of each component, D2O/H2O fraction, calculated scattering length densities, incoherent background estimate, wavelength spread. | Contrast decides what a SANS curve shows; without it the data cannot be modelled. |
| **SAS-8** | **Facility data carry facility metadata**: facility, beamline or instrument, proposal or experiment number, local contact, and the facility's data DOI when one exists. | It allows the raw data to be retrieved from the facility archive and credits the facility. |
| **SAS-9** | **For model fits (G6), record**: model and form factor, software and version, fitted q range, fixed and fitted parameters with uncertainties, goodness of fit, and the fit file. | A fit is a claim about structure; it must be reproducible and comparable across samples. |

## What to record

| Level | Each measurement |
|---|---|
| **Required** | sample ID, instrument, date and time, configuration(s), wavelength or energy, data file as produced, background(s) used, intensity scale (absolute or arbitrary), sample preparation (cell, dilution, solvent) |
| **Recommended** | transmission, thickness/path length, exposure, sample-detector distance, temperature, q calibration standard, reduction software and version, merge ranges, smearing state (USAXS/USANS), contrast and SLDs (SANS), facility proposal number |

## Files and formats

Formats for all techniques: [Standard formats](FORMATS.md). For scattering:

- **Reduced curves: NeXus NXcanSAS** (`.nxs`) next to the export as produced. The toolkit writes it (`tools/prg_eln/nxcansas.py`: XSACT `.dat`, plain q–I–σ columns); NOMAD parses it and plots I(q). Columns: q in 1/Å (or 1/nm, stated), I, uncertainty.
- **Raw images**: NeXus **NXsas** where the instrument or facility writes it, otherwise the instrument format (EDF, TIFF). Large sets: see [large files](FORMATS.md#large-files).
- **Backgrounds and calibration standards**: uploaded like samples' data, named in the measurement's `background` field.
- **Fits**: the program's project or result files (SasView `.svs`, McSAS output) attached to an analysis entry.

## In NOMAD (schema)

| Concept | Section | Status |
|---|---|---|
| One curve of one sample | `ScatteringCurveMeasurement` (wavelength, distance, exposure, transmission, configuration, background, data reduction, sample environment, preparation, dilution) | available |
| The curve itself | `ScatteringCurveResult` → NXcanSAS entry (NOMAD NeXus parser, H5Web plot) | available |
| The sample's curves on the sample's entry (log-log I(q), one trace per measurement, labelled with preparation, e.g. as synthesized or diluted) | figures on `PRGSample`, added by the tools | available |
| Facility metadata | `PRGInstrument.facility`, measurement aliases (`facility id`, `instrument run number`) | available |
| Model fit | `PRGAnalysis` (software, inputs, parameters, result files) | available |
| Automatic parser for Xeuss files by sample ID | plugin | planned |
| Absolute-scale and contrast fields as typed quantities | core schema | planned (use parameters and description meanwhile) |

## Why it matters

Small-angle scattering data are reused far more than their authors expect: for new models, for comparison with simulations, and to train automated analysis. That reuse depends on knowing exactly how a curve was obtained, which backgrounds were removed, and on what scale it is. A curve with that context can be re-fitted ten years later; a curve without it is a picture.
