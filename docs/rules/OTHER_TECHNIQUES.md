# Rules: other techniques (electrochemistry, DLS, thermal, GPC, NMR, XRD, XPS, new techniques)

> Adds to the [rules for all data](README.md) (G1–G10). File formats: [FORMATS](FORMATS.md).

## Electrochemistry

No NOMAD standard yet: use the [fallback](FORMATS.md#fallback-when-no-standard-exists).

| # | Rule |
|---|---|
| **EC-1** | **Record the cell**: configuration, working electrode material and geometric area (and how measured), counter electrode, separator, volume. |
| **EC-2** | **Record the reference and potential scale**, and any conversion (e.g. vs RHE with pH). |
| **EC-3** | **Record the electrolyte** (as chemicals and stocks), pH, degassing, temperature. |
| **EC-4** | **Record the protocol**: technique, limits, scan rate, steps, cycles, EIS frequencies and amplitude, iR compensation (method and value, or none). |
| **EC-5** | **Keep the potentiostat file** plus a CSV with units in headers (`time_s`, `E_V_vs_AgAgCl`, `I_mA`); state normalisations in column names. |

## Other techniques

| Technique | Record | Files |
|---|---|---|
| **DLS**, zeta | temperature, solvent viscosity and RI, angle, concentration, runs; analysis (cumulants or distribution; intensity/volume/number) | vendor file + correlation functions |
| **TGA** | mass, pan, atmosphere and flow, temperature program | vendor file + T, t, mass CSV |
| **DSC** | mass, pan, atmosphere, program with all cycles; which cycle results use | vendor file + heat-flow CSV |
| **GPC/SEC** | eluent, flow, temperature, columns, detectors, calibration standards | vendor file + chromatograms |
| **NMR** | nucleus, solvent, field, temperature, scans, reference | raw FID folder + processed spectrum (JCAMP-DX/nmrML) |
| **XRD** | radiation, geometry, 2θ range and step, holder, calibration | vendor file + NXxrd or 2θ/I CSV |
| **XPS** | source, pass energy, charge reference | vendor file + NXxps |
| **Ellipsometry** | angles, spectral range, model | vendor file + NXellipsometry |
| **Simulations** (rare) | code, version, force field or model, inputs (or their public record, e.g. PLUMED-NEST) | files NOMAD parses: uploaded as computational entries; otherwise outputs on an analysis entry (G6), large trajectories on group storage |

Fits, transitions, molar masses, assignments and models are analyses (G6).

## A technique new to the group

1. Record it as a `PRGMeasurement` with the technique name (or `other`), original files in `raw_files`, the NeXus standard if one exists ([FORMATS](FORMATS.md)) in `nexus_files` with `nexus_definition`, previews in `figures`, preparation and settings as parameters; many samples at once: one `PRGSampleResult` per sample; curves on each sample with `add_sample_curve`.
2. Look for the community standard (NeXus definition, NOMAD parser, open format) and add it to [FORMATS](FORMATS.md).
3. When routine, add a reader to the toolkit; propose a typed section for the next schema release (releases are rare: see [CLAUDE.md](../../CLAUDE.md#changing-shared-code-or-schema)).
