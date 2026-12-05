# Data rules: other measurements (electrochemistry, DLS, thermal analysis, GPC, NMR, XRD, XPS, and new techniques)

> **For:** electrochemistry, dynamic light scattering, thermal analysis (TGA, DSC), size-exclusion chromatography (GPC/SEC), NMR, X-ray diffraction, XPS, ellipsometry, and any technique without its own page yet. File formats for all of them: [Standard formats](FORMATS.md).
> **Builds on:** the [rules for all data](README.md) (G1–G9). Other pages: [synthesis](SYNTHESIS.md) · [scattering](SCATTERING.md) · [spectroscopy](SPECTROSCOPY.md) · [microscopy](MICROSCOPY.md).

## Rules

The [rules for all data](README.md) apply as written: sample ID in the instrument record (G2), original files plus an open export with units (G4), preparation and conditions on the measurement (G5), and the instrument's analysis settings recorded with derived values (G6). The notes below say what each technique needs on top.

## Electrochemistry

No NOMAD-readable standard exists yet, so use the [fallback](FORMATS.md#fallback-when-no-standard-exists) and record the context that electrochemical data cannot be interpreted without.

| # | Rule | Why |
|---|---|---|
| **EC-1** | **Record the cell**: configuration (2- or 3-electrode, flow cell, coin cell), working electrode material and **geometric area** (and how it was determined), counter electrode, separator, cell volume. | Currents are only comparable per area and for a known geometry. |
| **EC-2** | **Record the reference and potential scale**: reference electrode type and filling, and any conversion (e.g. vs RHE, with the pH used); calibrate against a standard when possible. | A potential without its reference cannot be compared or converted. |
| **EC-3** | **Record the electrolyte**: composition and concentration (as chemicals and stocks, like any sample), pH, degassing gas and time, temperature. | Electrolyte and dissolved oxygen change most electrochemical signals. |
| **EC-4** | **Record the protocol**: technique (CV, chronoamperometry, chronopotentiometry, EIS, galvanostatic cycling), potential or current limits, scan rate, steps, cycle numbers, frequency range and amplitude (EIS), and **iR compensation** (method and value, or none). | Shapes and rates depend on these settings; uncompensated resistance distorts every potential. |
| **EC-5** | **Keep the potentiostat file** (e.g. BioLogic `.mpr`, Gamry `.DTA`, CH Instruments `.bin`/`.txt`) and add a CSV with units in the headers (`time_s`, `E_V_vs_AgAgCl`, `I_mA`, `cycle`). Note normalisations (per area, per mass) in the column name. | Vendor formats change and need vendor software; open columns with units are readable by anyone. |

## Technique notes

| Technique | Record (required → recommended) | Files | Notes |
|---|---|---|---|
| **DLS** (and zeta potential) | temperature, solvent viscosity and refractive index, scattering angle, concentration, cuvette → equilibration time, number of runs and duration, attenuator, material refractive index (for number/volume distributions) | vendor file (e.g. Malvern `.zmes`/`.dts`) + exported correlation functions and distributions | Report the analysis (cumulants Z-average and PDI, or distribution fit) and whether intensity-, volume- or number-weighted. Keep correlation functions: they allow re-analysis. |
| **TGA** | sample mass, pan, atmosphere and flow, temperature program (ramp, holds) → calibration, instrument software version | vendor file + exported temperature, time, mass | Mass-loss steps and onsets are analyses (method stated). |
| **DSC** | sample mass, pan type (hermetic or not), atmosphere, temperature program with all cycles → calibration (indium), reference pan | vendor file + exported heat flow | State which cycle results come from (e.g. second heating) and how transitions were determined. |
| **GPC / SEC** | eluent, flow rate, temperature, columns, detectors, calibration standards and fit → concentration, injection volume | vendor file + exported chromatograms | Molar masses are relative to the calibration standards; record which. Supplier GPC certificates go on the substance entry. |
| **NMR** | nucleus, solvent, field (MHz), temperature, number of scans, reference → pulse program, relaxation delay | raw FID folder as produced (e.g. Bruker) + processed spectrum; open formats JCAMP-DX or nmrML | Keep the FID: processing (phasing, baseline, referencing) can then be redone. Integrals and assignments are analyses. |
| **X-ray diffraction** | instrument, radiation and wavelength, geometry, 2θ range and step, sample holder and preparation → slits, detector, calibration standard (e.g. Si, LaB6) | vendor file + **NeXus NXxrd** when converted; CSV of 2θ/intensity | Phase identification and Rietveld or peak fits are analyses (software, structure models used). |
| **XPS** | instrument, source, pass energy, charge reference → analyser settings, sputtering | vendor file + **NeXus NXxps** (pynxtools-xps) | Peak fits (background, line shapes, constraints) are analyses. |
| **Ellipsometry** | instrument, angles, spectral range, model → substrate and layer stack | vendor file + **NeXus NXellipsometry** (pynxtools-ellips) | The optical model is an analysis. |
| **Simulations** (rare) | code and version, inputs, the related lab entries | the code's native input and output files | Upload them so NOMAD's computational parsers document them as computational entries; reference them from the related sample, measurement or campaign with a one-line note. A simulation is not a sample, measurement or analysis. |

## A technique that is new to the group

1. Store it now as a `PRGMeasurement` with the technique name (or `other`), the original files in `raw_files`, the preparation and the key settings in parameters or the description.
2. Find the community standard: is there a NeXus application definition (FAIRmat lists them), a NOMAD parser, or an open format used by the field?
3. When the technique becomes routine, propose a typed section for the core schema (one reviewed pull request) and a reader for the toolkit, and add a page here.

## In NOMAD (schema)

| Concept | Section | Status |
|---|---|---|
| Any measurement with files and settings | `PRGMeasurement` (technique list includes DLS, TGA, DSC, GPC, NMR, other) | available |
| Derived values | `PRGAnalysis` + per-sample fields in the project schema | available |
| Many samples measured at once (autosampler tray, multichannel potentiostat, plate) | one `PRGMeasurement` with one `PRGSampleResult` per sample | available |
| Each sample's curves (DLS distribution, thermogram, voltammogram, chromatogram) on its own entry | figures on `PRGSample` via the toolkit (`add_sample_curve`) | available in the toolkit; readers per technique planned |
| Typed sections for electrochemistry, DLS, thermal analysis, GPC, NMR (arrays + overview figure, like spectra) | core schema | planned, as these techniques are used in projects; until then record arrays as files and settings as parameters |
