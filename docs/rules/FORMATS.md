# Standard data formats

> **Rule G4:** upload each measurement in the standard format NOMAD reads, **next to** the original file. Checked against central NOMAD 2.0.1 (2026-12-04); re-check when NOMAD is updated.

A standard file becomes its own NOMAD entry, plotted (H5Web for NeXus), searchable and readable by community tools without our code.

| Data | Standard | How to produce it | Status |
|---|---|---|---|
| Reduced SAXS, WAXS, USAXS, SANS, USANS | **NXcanSAS** | `tools/prg_eln/nxcansas.py`; workbook build | **in use** |
| UV-Vis, PL, fluorescence (cuvette or plate) | **NXoptical_spectroscopy** | `tools/prg_eln/nxoptical.py`; workbook build | **in use** |
| Raw 2D scattering images | NXsas | often written by the facility | available |
| FTIR, other optical spectra | NXoptical_spectroscopy (+ JCAMP-DX) | toolkit writer (wavenumber axis to add) | available |
| Raman | NXraman | NeXus data converter, raman reader | available |
| Ellipsometry | NXellipsometry | NeXus data converter, ellips reader | available |
| TEM, STEM, SEM, EDS, EELS | NXem | NeXus data converter, em reader | available |
| AFM, STM, STS | NXafm, NXstm, NXsts | NeXus data converter, spm reader | available |
| XPS | NXxps | `dataconverter`, xps reader | available |
| XRD | NXxrd | definition only; add to the toolkit when needed | available |
| XAS, XRF, tomography | NXxas, NXfluo, NXtomo | often written by the facility | available |
| Simulations | the code's native files | upload as produced | available |
| Electrochemistry, DLS, TGA/DSC, GPC, NMR, optical microscopy | none in NOMAD | [fallback](#fallback-when-no-standard-exists) | no standard |

*In use* = our tools produce it and it was tested on NOMAD. *Available* = NOMAD reads it; test before relying on it, then mark it in use.

**Converting:** in NOMAD, create an entry from the *NeXus data converter* schema, add the instrument files, choose reader and definition. Locally: `pip install pynxtools pynxtools-em` (or `-spm`, `-raman`, `-ellips`, `-xps`), then `dataconverter <files> --reader em --nxdl NXem --output sample.nxs`.

**NeXus files we write** use UTF-8 strings and the exact enumeration values of their definition.

## Large files

Image series, tomography, 4D-STEM and other multi-GB data stay on group storage; the measurement records path or URI and checksum, and the reduced standard file goes into NOMAD (D4).

## Fallback when no standard exists

1. Keep the **original file**.
2. Add a **CSV** with units in each header (`potential_V_vs_AgAgCl`, `current_mA`) and the settings not in the file.
3. Make it **visible**: arrays in the entry, an overview figure on the measurement, and each sample's curve or image on its own entry (G5).
4. Name the community format you would use (e.g. echemdb unitpackage), so data can be converted later.
