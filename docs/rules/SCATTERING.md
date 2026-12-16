# Rules: small-angle scattering (SAXS, WAXS, USAXS, SANS, USANS)

> Adds to the [rules for all data](README.md) (G1–G10). Follows canSAS (NXcanSAS) and the SAS reporting guidelines (Trewhella et al., *Acta Cryst.* D 2017).

| # | Rule |
|---|---|
| **SAS-1** | **Keep every level of data**: raw images (or a checksummed reference), reduced curves per configuration, merged curves, reduction settings. |
| **SAS-2** | **Measure and record backgrounds** (empty cell, solvent, dark) as their own measurements, named on each sample measurement. |
| **SAS-3** | **State the intensity scale**: absolute (cm⁻¹, with standard and thickness) or arbitrary; record transmission and thickness. |
| **SAS-4** | **Record geometry and beam**: wavelength or energy, distance per configuration, collimation, exposure, q range and calibration (e.g. AgBeh). |
| **SAS-5** | **Say how curves were merged and corrected**: configurations, q ranges, scale factors; USAXS/USANS slit-smeared or desmeared, slit length. |
| **SAS-6** | **Record environment and state**: cell, temperature, flow, concentration, dilution, solvent, time since synthesis. |
| **SAS-7** | **Neutrons: record contrast**: deuteration, D2O fraction, SLDs, incoherent background, wavelength spread. |
| **SAS-8** | **Facility data carry facility metadata**: facility, beamline, proposal number, facility DOI. |
| **SAS-9** | **Fits (G6)**: model, software and version, q range, fixed and fitted parameters with uncertainties, goodness of fit, fit file. |

**Required per measurement:** sample ID, instrument, date and time, configuration, wavelength, file as produced, background, intensity scale, preparation. **Recommended:** transmission, thickness, distance, exposure, temperature, calibration standard, reduction software, merge ranges, smearing state, contrast, proposal number.

**Files:** reduced curves as **NXcanSAS** next to the export (`tools/prg_eln/nxcansas.py` writes it from XSACT `.dat` or q–I–σ columns, q in 1/Å); raw images as NXsas or instrument format ([large files](FORMATS.md#large-files)); fit projects (SasView, McSAS) on the analysis entry.

**Schema:** `ScatteringCurveMeasurement` + `ScatteringCurveResult` → NXcanSAS entry (conditions of each curve, e.g. time in a time-resolved series, in its `values`); per-sample log-log plots on the sample (`add_sample_scattering`); fits as `PRGAnalysis`.
