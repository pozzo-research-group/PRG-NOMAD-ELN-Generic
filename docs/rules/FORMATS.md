# Standard data formats

> **Rule G4:** upload each measurement in the standard format NOMAD reads, **next to** the original file. Checked against central NOMAD 2.0.2 (2026-12-10); re-check when NOMAD is updated.

A standard file becomes its own NOMAD entry, plotted (H5Web for NeXus), searchable and readable by community tools without our code.

| Data | Standard (`nexus_definition`) | How to produce it | Status |
|---|---|---|---|
| Reduced SAXS, WAXS, USAXS, SANS, USANS | **NXcanSAS** | `tools/prg_eln/nxcansas.py`; workbook build | **in use** |
| UV-Vis, PL, fluorescence (cuvette or plate) | **NXoptical_spectroscopy** | `tools/prg_eln/nxoptical.py`; workbook build | **in use** |
| SEM, TEM, STEM, EDS, EELS, electron diffraction | **NXem** | `nexus.convert(..., 'em', 'NXem')`; reads Thermo Fisher/FEI TIFF, Gatan, Velox, ... (not JPEG exports) | **in use** (SEM) |
| AFM; STM, STS | NXafm; NXstm, NXsts (NXspm) | `nexus.convert`, reader `spm` (with an ELN file `experiment_technique: AFM`; reads Bruker NanoScope) | **in use** (AFM) |
| XPS; ARPES, photoemission | NXxps; NXarpes, NXmpes, NXmpes_arpes | reader `xps`; plugin pynxtools-mpes | available |
| Raman | NXraman | reader `raman` | available |
| Ellipsometry | NXellipsometry | reader `ellips` | available |
| FTIR, other optical spectra; transmission | NXoptical_spectroscopy; NXtransmission | toolkit writer (wavenumber axis to add) | available |
| XRD (powder, thin film) | NXxrd, NXxrd_pan | plugin pynxtools-xrd | available |
| Raw 2D scattering images; azimuthal integration | NXsas; NXazint1d, NXazint2d | often written by the facility | available |
| XAS (all modes), XRF; XPCS; STXM | NXxas, NXxas_*; NXfluo; NXxpcs; NXstxm | facility | available |
| Tomography, ptychography | NXtomo, NXtomoproc; NXcxi_ptycho | facility | available |
| Reflectometry; crystallography; neutron spectroscopy | NXrefscan, NXreftof; NXmx; NXtas, NXspe, NXsqom, ... | facility | available |
| Atom probe; I-V vs temperature | NXapm; NXiv_temp | plugin pynxtools-apm; facility | available |
| Simulations | the code's files, if NOMAD parses them (computational entries); otherwise outputs on an analysis entry (G6) | upload as produced | available |
| Electrochemistry, DLS, TGA/DSC, GPC, NMR, optical microscopy | none in NOMAD | [fallback](#fallback-when-no-standard-exists) | no standard |

*In use* = our tools produce it and it was tested on NOMAD. *Available* = NOMAD reads it; test before relying on it, then mark it in use. `nexus_definition` lists every application definition NOMAD 2.0.2 reads.

**Linking:** typed measurements use `nexus_file`; any other measurement lists its files in `nexus_files` with `nexus_definition` (the validator checks they match), shows its images or curves in its own `figures` (`image_figures`), and records settings as `parameters`.

**Converting:** `tools/prg_eln/nexus.py` runs pynxtools' `dataconverter` from its own environment (its readers need a newer pynxtools than nomad-lab): `python -m venv ~/.venvs/pynxtools; ~/.venvs/pynxtools/bin/pip install pynxtools-em pynxtools-spm pynxtools-xps pynxtools-raman pynxtools-ellips`, then `export PRG_DATACONVERTER=~/.venvs/pynxtools/bin/dataconverter`. In NOMAD's GUI the *NeXus data converter* schema does the same.

**NeXus files we write** use UTF-8 strings and the exact enumeration values of their definition.

## Large files

Image series, tomography, 4D-STEM and other multi-GB data stay on group storage; the measurement records path or URI and checksum, and the reduced standard file goes into NOMAD (D4). **Central NOMAD currently refuses any file over about 0.9 MB** (request limit, 2026-12-10; it was several MB before): such files (e.g. SEM TIFFs) also stay on group storage, listed with SHA-256 in an `external_files.csv` and named in an issue on their entry, while previews keep them visible (`image_figures` on the measurement, thumbnails on the sample); their NeXus files go with them. An Oasis has no such limit. **Before publishing**, every group-storage file needs a public copy (usually the Zenodo or GitHub record it came from), cited in the README; otherwise deposit it first.

## Fallback when no standard exists

1. Keep the **original file**.
2. Add a **CSV** with units in each header (`potential_V_vs_AgAgCl`, `current_mA`) and the settings not in the file.
3. Make it **visible**: arrays in the entry, an overview figure on the measurement, and each sample's curve or image on its own entry (G5).
4. Name the community format you would use (e.g. echemdb unitpackage), so data can be converted later.
