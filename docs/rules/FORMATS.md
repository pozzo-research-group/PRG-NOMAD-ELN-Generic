# Standard data formats (what to upload so NOMAD can read it)

> **For:** everyone uploading measurement data. This page is the single reference for formats; the technique pages add what to record.
> **Rule G4:** upload every measurement in the standard format that NOMAD reads directly, **next to** the original file. Where no such standard exists, follow the fallback at the end of this page.
> Checked against central NOMAD (version 2.0.1, plugins listed by the server) on 2026-12-04. Re-check when NOMAD is updated.

## Why standard formats

A standard format is read by NOMAD without any project-specific code: the data become an entry of their own, are plotted in the browser (H5Web viewer for NeXus), are indexed for search, and can be opened by the community's tools. The original file stays as the complete record (rule G4), and the standard file is what people and programs can use directly.

## By data type

**Status:** *in use* = our tools produce it and it has been tested on NOMAD; *available* = NOMAD reads it, not yet used in our workflow; *no standard* = use the fallback.

| Data | Standard format | NOMAD reads it with | How we produce it | Status |
|---|---|---|---|---|
| Reduced SAXS, WAXS, USAXS, SANS, USANS curves | NeXus **NXcanSAS** | NeXus parser (pynxtools) | `tools/prg_eln/nxcansas.py` (Xeuss XSACT, plain q-I-σ columns); workbook build | **in use** |
| Raw 2D small-angle scattering images | NeXus **NXsas** (or NXcanSAS with 2D data) | NeXus parser | facility files are often already NeXus; otherwise keep on group storage with checksum | available |
| UV-Vis absorbance, photoluminescence, fluorescence (cuvette or plate reader) | NeXus **NXoptical_spectroscopy** | NeXus parser | `tools/prg_eln/nxoptical.py` (plate tables, BioTek Gen5 exports); workbook build | **in use** |
| FTIR, other transmission/reflection optical spectra | NeXus **NXoptical_spectroscopy** (transmission or reflection); JCAMP-DX alongside | NeXus parser | toolkit writer (wavenumber axis to be added) | available |
| Raman | NeXus **NXraman** | NeXus parser; pynxtools-raman converts vendor files | NOMAD "NeXus data converter" or `dataconverter` with the raman reader | available |
| Ellipsometry | NeXus **NXellipsometry** | pynxtools-ellips | NOMAD "NeXus data converter" or `dataconverter` | available |
| Electron microscopy: TEM, STEM, SEM, EDS, EELS, diffraction | NeXus **NXem** | pynxtools-em converts many vendor formats | NOMAD "NeXus data converter" or `dataconverter` with the em reader | available |
| AFM, STM, STS | NeXus **NXafm**, **NXstm**, **NXsts** | pynxtools-spm | NOMAD "NeXus data converter" or `dataconverter` with the spm reader | available |
| XPS | NeXus **NXxps** | pynxtools-xps | `dataconverter` with the xps reader | available |
| X-ray diffraction | NeXus **NXxrd** / NXxrd_pan | NeXus parser (definition present; no vendor reader on central NOMAD) | to be added to the toolkit when XRD is used | available (definition only) |
| X-ray absorption, X-ray fluorescence, tomography | NeXus **NXxas**, **NXfluo**, **NXtomo** | NeXus parser | facility files are often already NeXus | available |
| Simulations | the code's native input and output files | NOMAD's computational parsers | upload as produced | available |
| Electrochemistry (CV, chronoamperometry, EIS, battery cycling) | none in NOMAD yet; community practice: vendor file + CSV with units and a metadata file (echemdb "unitpackage" / Frictionless data package) | fallback (below) | toolkit section planned | no standard |
| DLS, zeta potential | none in NOMAD; keep correlation functions as CSV | fallback | — | no standard |
| TGA, DSC | none in NOMAD; exported CSV with units | fallback | — | no standard |
| GPC / SEC | none in NOMAD; exported chromatograms as CSV | fallback | — | no standard |
| NMR | none in NOMAD; JCAMP-DX or nmrML, plus the raw FID folder | fallback | — | no standard |
| Optical microscopy images | OME-TIFF (calibrated); no NeXus definition | fallback; NOMAD's NORTH tools include Fiji for analysis | — | no standard |

**Converting in NOMAD:** create an entry from the *NeXus data converter* schema (pynxtools) in your upload, add the instrument files, choose the reader (em, spm, raman, ellips, xps …) and the definition; NOMAD writes the NeXus file and parses it. **Converting on your computer:** `pip install pynxtools pynxtools-em` (or `pynxtools-spm`, `pynxtools-raman`, `pynxtools-ellips`, `pynxtools-xps`), then `dataconverter <files> --reader em --nxdl NXem --output sample.nxs`. Check the reader's documentation for your instrument's file types before relying on it.

## Large files

Detector image series, tomography, 4D-STEM, movies and other multi-gigabyte data stay on group storage; the measurement entry records the path or URI and a checksum, and the standard-format file for the reduced data goes into NOMAD (decision D4).

## Fallback when no standard exists

1. Keep the **original file** as produced.
2. Add an **open export**: CSV with one header line naming each column with its unit (e.g. `potential_V_vs_AgAgCl`, `current_mA`), plus the settings that are not in the file (in the measurement entry or a small JSON/YAML next to it).
3. Record the measurement with the group schema so NOMAD **shows** it: the numbers as arrays in the entry, an overview **figure** on the measurement, and each sample's own curve or image on the **sample's entry** (rule G5), so the data are visible without downloading.
4. Write down which community format you would use (e.g. echemdb unitpackage for electrochemistry) so the data can be converted when NOMAD gains a reader.

## For whoever maintains the tools

- New technique in routine use → add a writer or reader to `tools/prg_eln/`, the measurement type to the core schema, and a row here; mark it *in use* only after a test upload.
- The validator flags scattering and spectroscopy measurements that lack their standard file (`nexus_file`).
- NeXus files must use UTF-8 strings and the exact enumeration values of their definition; NOMAD shows them as "<Definition> Experiment" entries (e.g. "CanSAS Experiment", "Optical_spectroscopy Experiment").
