# Example: peptide-directed Au nanoparticles (project AUPEP)

OT-2 plate campaign with UV-Vis and synchrotron USAXS, translated into the group's standard. Source: Lachowski et al., *Multivariate analysis of peptide-driven nucleation and growth of Au nanoparticles*, Digital Discovery 2022, 1, 427 ([10.1039/d2dd00017b](https://doi.org/10.1039/d2dd00017b)); dataset [Zenodo 10.5281/zenodo.6588769](https://doi.org/10.5281/zenodo.6588769).

Contents of the upload: [project/README.md](project/README.md). It is the first project on the **shared PRG schema upload** ([`schema/shared_upload.yaml`](../../schema/shared_upload.yaml)): its entries point at the schema there instead of carrying a copy, so its fields share search keys with other projects. Samples are plain core samples; composition, processing and results are parameters named from the group's terms ([rule G10](../../docs/rules/README.md), [`schema/parameters.yaml`](../../schema/parameters.yaml)), so they search together with every other project.

## Contents

| Path | What it is |
|---|---|
| [`project/README.md`](project/README.md) | Project introduction; copied into the upload |
| [`tools/build_upload.py`](tools/build_upload.py) | Translator from the Zenodo dataset |
| `upload/` (generated, not in git) | 1227 entries (973 ELN entries, 254 NeXus files); live upload [`16CgxmDVSsCFqUTAlCRpAQ`](https://nomad-lab.eu/projects/16CgxmDVSsCFqUTAlCRpAQ) |

## How the records were mapped

- **Samples.** Each OT-2 well is a sample named by peptide and concentrations in µM (`PRG_AUPEP_Z2-P40-Au68-H100_20210713`); the OT-2 UID is an alias. Wells without peptide are controls of their batch and keep its peptide name. The UV-Vis series (448) and the USAXS series (240) are different syntheses.
- **Ingredients.** Planned molar concentrations of peptide, HAuCl4 and HEPES (as ingredients and as design parameters, e.g. *molar concentration of peptide-PZ2*); water is the balance. Peptides are chemical entries with sequence and lipid tail.
- **Plate reads.** One entry per synthesis plate (48-well slot 4, 16 wells on slot 5) with a plot of all wells, one result per well and an NXoptical_spectroscopy file. The per-well text files are kept; the water-subtracted absorbance is the signal. Each sample plots its own spectrum.
- **USAXS.** One entry per curve: the desmeared NXcanSAS file from Igor Pro is converted to the group's `.nxs` and kept with the smeared and background-subtracted files; each sample plots its curve.
- **Analysis.** The AUTORG table becomes one analysis entry; Rg and its uncertainty are written to each sample (parameter *radius of gyration*, source: derived), with AUTORG's quality and "Aggregated" values as parameters.

## What could not be recovered (recorded as issues)

| Issue | Where |
|---|---|
| Reaction volume per well and the stock used per well | Samples, runs |
| UV-Vis read times (24 h after synthesis, per the paper) | Plate reads |
| MZ2R sequence: KMKRMRM (paper) vs KMKMRMR (dataset README) | Chemical MZ2R, campaign |
| Rg unit (inferred: angstrom); meaning of "Aggregated"; 62 samples without an AUTORG result; one AUTORG row with no sample | Samples, analysis |
| USAXS blank not in the dataset | USAXS entries |
| Kinetics, fluorescence, SAXS fit, electron microscopy not yet translated | Campaign |

## Rebuild and check

```bash
DATA="../../Background Docs/2022_DigitalDiscovery_Lachowski_Peptide-Driven-AuNP-Nucleation/data/zenodo-6588769_AuNP-peptides_UVVis-Fluor-USAXS-EM/Data_Share"
python tools/build_upload.py "$DATA" upload
python ../../tools/validate_upload.py upload /tmp/aupep-processed   # checks a local copy with the shared schema
```
