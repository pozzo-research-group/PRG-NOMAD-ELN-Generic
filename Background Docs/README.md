# Background Docs: recent Pozzo group publications and their data

Notes on eleven recent group papers that served as requirements and test cases for the ELN: citation, a short summary, methods, where the data were deposited, and what each paper needs from an ELN. **Only these READMEs are in the repository:** papers and supplementary files are publishers' copyright and stay local, and data are downloaded from their public records. The source data of the eight projects now on NOMAD live with their translators, in `examples/<project>/source_data/` or `trials/<code>/source_data/` (git-ignored; each example README says where to download them).

## Folder layout (local copies)

```
<YEAR>_<Journal>_<FirstAuthor>_<Topic>/
  README.md        citation, summary, methods, data availability, inventory, ELN notes
  paper/           main article PDF
  supplementary/   publisher SI (where retrievable)
  data/            zenodo-<recid>_<label>/ (md5-verified, unzipped) or github-papers_<folder>/
  code/            Zenodo archives of the software and hardware used
```

Each `zenodo-*` folder contains `zenodo_record_metadata.json` (the full Zenodo API record). Each `github-papers_*` folder contains `SOURCE.txt` with the exact commit.

## Papers

| Folder | Paper | DOI | Public data | Size |
|---|---|---|---|---|
| [2022_DigitalDiscovery_Lachowski_Peptide-Driven-AuNP-Nucleation](2022_DigitalDiscovery_Lachowski_Peptide-Driven-AuNP-Nucleation/README.md) | Multivariate analysis of peptide-driven nucleation and growth of Au nanoparticles | [10.1039/d2dd00017b](https://doi.org/10.1039/d2dd00017b) | Zenodo 6588769 (data); Zenodo 5899659 (code) | 124.5 MB |
| [2023_DigitalDiscovery_Politi_Sonochemical-CdSe-Nanocrystals](2023_DigitalDiscovery_Politi_Sonochemical-CdSe-Nanocrystals/README.md) | A high-throughput workflow for the synthesis of CdSe nanocrystals using a sonochemical materials acceleration platform | [10.1039/d3dd00033h](https://doi.org/10.1039/d3dd00033h) | GitHub (data); Zenodo 7709445 (data); Zenodo 24486012 (code) | 110.8 MB |
| [2023_DigitalDiscovery_Vaddi_Metric-Geometry-Phase-Maps](2023_DigitalDiscovery_Vaddi_Metric-Geometry-Phase-Maps/README.md) | Metric geometry tools for automatic structure phase map generation | [10.1039/d3dd00105a](https://doi.org/10.1039/d3dd00105a) | GitHub (data); Zenodo 24484865 (code) | 134.5 MB |
| [2023_Langmuir_Lachowski_Anisotropic-Au-Peptide-Timed-Intervention](2023_Langmuir_Lachowski_Anisotropic-Au-Peptide-Timed-Intervention/README.md) | Anisotropic Gold Nanomaterial Synthesis Using Peptide Facet Specificity and Timed Intervention | [10.1021/acs.langmuir.3c01577](https://doi.org/10.1021/acs.langmuir.3c01577) | Zenodo 8303993 (data); Zenodo 24484809 (code) | 2.7 GB |
| [2024_DigitalDiscovery_Chiang_Silver-Nanoplate-Design-Space](2024_DigitalDiscovery_Chiang_Silver-Nanoplate-Design-Space/README.md) | Data-driven exploration of silver nanoplate formation in multidimensional chemical design spaces | [10.1039/d4dd00211c](https://doi.org/10.1039/d4dd00211c) | GitHub (data) | 318.6 MB |
| [2024_SoftMatter_Scheiwiller_P3HT-SIS-Elastomer-Blends](2024_SoftMatter_Scheiwiller_P3HT-SIS-Elastomer-Blends/README.md) | Morphology of poly-3-hexyl-thiophene blends with styrene–isoprene–styrene block-copolymer elastomers from X-ray and neutron scattering | [10.1039/d4sm00495g](https://doi.org/10.1039/d4sm00495g) | RSC ESI (data) | 21.4 MB |
| [2025_JCIS_Hilburg_TR-SANS-Lipid-Nanoparticles](2025_JCIS_Hilburg_TR-SANS-Lipid-Nanoparticles/README.md) | Time-resolved small-angle neutron scattering for characterization of molecular exchange in lipid nanoparticle therapeutics | [10.1016/j.jcis.2024.08.061](https://doi.org/10.1016/j.jcis.2024.08.061) | none public | 3.1 MB |
| [2025_npjCompMater_Vaddi_Autonomous-AuNP-Phase-Mapping](2025_npjCompMater_Vaddi_Autonomous-AuNP-Phase-Mapping/README.md) | Autonomous phase mapping of gold nanoparticles synthesis with differentiable models of spectral shape | [10.1038/s41524-025-01822-z](https://doi.org/10.1038/s41524-025-01822-z) | GitHub (data); Zenodo 24484800 (code) | 53.2 MB |
| [2025_DigitalDiscovery_Pelkie_Automated-Sol-Gel-Silica-SAXS](2025_DigitalDiscovery_Pelkie_Automated-Sol-Gel-Silica-SAXS/README.md) | Accelerated sol–gel synthesis of nanoporous silica via integrated small angle X-ray scattering with an open-source automation platform | [10.1039/d5dd00274e](https://doi.org/10.1039/d5dd00274e) | Zenodo 16994907 (data) | 40.7 MB |
| [2025_SoftMatter_Chiang_Silica-Lipid-DNA-Bonds](2025_SoftMatter_Chiang_Silica-Lipid-DNA-Bonds/README.md) | Assembly of small silica nanoparticles using lipid-tethered DNA 'bonds' | [10.1039/d5sm00924c](https://doi.org/10.1039/d5sm00924c) | Zenodo 24484807 (data) | 2.6 GB |
| [2026_DigitalDiscovery_Benstead_Automated-Membrane-Diffusion-Testing](2026_DigitalDiscovery_Benstead_Automated-Membrane-Diffusion-Testing/README.md) | An automated sampling workflow for parallel long-term membrane diffusion cell testing | [10.1039/d5dd00523j](https://doi.org/10.1039/d5dd00523j) | Zenodo 17238337 (data); Zenodo 17676404 (code) | 558.1 MB |

## Supplementary information status

All publisher supplementary files are in place. The Elsevier and Springer files and the ACS file (via Europe PMC) were downloaded automatically. The RSC ESI files were downloaded manually from the article pages because RSC blocks automated access.

- The Pelkie 2025 sol–gel ESI was supplied as file 2. If the article page also lists an ESI 1, it is not included.
- The Scheiwiller 2024 P3HT/SIS ESI zip is that paper's only data source; it is extracted under `data/`.

## Observations relevant to an ELN

- **Data are scattered across locations:** Zenodo records, GitHub repositories (including the shared `papers` repo), publisher SI files, and "available on request" (TR-SANS).
- **Archives are made at publication time,** often as one large zip of folders and notebooks. Sample, process and measurement metadata are encoded in file names and spreadsheets rather than in structured records.
- **The same patterns recur:** robot-prepared well-plate libraries (OT-2/Jubilee) → UV-Vis/PL screening → a SAXS/SANS/TEM subset → model fitting. A generic ELN schema for *sample → synthesis step → measurement → analysis* would cover most of these papers.
- **Code and hardware are archived separately from data** (OT2-DOE, OT2-ADT, otto, Automation-Hardware, activephasemap, autophasemap, MC-DFM). An ELN could reference the exact protocol version used for each sample.
