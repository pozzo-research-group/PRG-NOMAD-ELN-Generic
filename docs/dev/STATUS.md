# Status

> **Last updated:** 2026-12-15. Read first when resuming; update when uploads or findings change. History is in git; this page holds the current state only. Plan: [PLAN.md](PLAN.md) · model: [ONTOLOGY.md](ONTOLOGY.md) · agents: [CLAUDE.md](../../CLAUDE.md).

## Current state

- **Core 1.0.0** (2026-12-15) is the version for publication, live on the shared schema upload; its SHA-256 is recorded in `schema/shared_upload.yaml`, and the tools refuse a changed core under a released version. Every upload is on it: 4 reference projects (P3HT, SILICA, CDSE, AUPEP) and 4 generality tests (AGPLATE, AUPHASE, AUTIME, MEMDIFF; the JCIS paper was skipped, no public data). Each upload carries the translator, toolkit and registries that built it (`code/translator/`).
- 1.0.0 added, over 0.9.0: `values` on `SpectrumResult` and `ScatteringCurveResult` (time series in one measurement), 14 techniques, the alias scheme `lab ID in another upload`, the source `literature`, cleaner descriptions. Terms added beside it: `count`, `power-law exponent`, `free energy`, `absorptivity`, `scattering length density`. Review: [below](#review-for-version-10).
- Each upload is versioned (`versions.yaml`, G8); its campaign entry names the core version and checksum.
- 9 of the 10 unpublished uploads allowed on central NOMAD are in use (8 projects and the schema upload): publish before starting more.

## Uploads on central NOMAD (private, unpublished)

| Upload | ID | Entries | Links |
|---|---|---|---|
| P3HT | `SCae7mfrS02QjOTpa7FbWQ` | 83 | [campaign](https://nomad-lab.eu/projects/SCae7mfrS02QjOTpa7FbWQ/entries/kThOH73DjNXoGwoDHVEPh5sw6NAW), [sample](https://nomad-lab.eu/projects/SCae7mfrS02QjOTpa7FbWQ/entries/JLpqWCwgMWxVmc5DsKLxGCogCtoA) |
| SILICA | `ulsP0I3gQvutNuHFzPZasA` | 357 | [campaign](https://nomad-lab.eu/projects/ulsP0I3gQvutNuHFzPZasA/entries/NfU5dHoPNAk6QzRcxD7tFo0iYuFi), [sample](https://nomad-lab.eu/projects/ulsP0I3gQvutNuHFzPZasA/entries/rqCYHbh7Q_Qwb2eJCm6yvwI25X4D) |
| CDSE | `1xHgeAkORv2n8KqLaOWyVg` | 2793 | [campaign](https://nomad-lab.eu/projects/1xHgeAkORv2n8KqLaOWyVg/entries/JNiyzk92d6BxXErzOcpBDpcyJ278), [sample](https://nomad-lab.eu/projects/1xHgeAkORv2n8KqLaOWyVg/entries/jGjMi6FSF4PBaYrXOCAf2OPJ7xby), [plate read](https://nomad-lab.eu/projects/1xHgeAkORv2n8KqLaOWyVg/entries/S-3_OFHFIRmFHlPzPGjrGJR8s-cq) |
| AUPEP | `16CgxmDVSsCFqUTAlCRpAQ` | 1227 | [project](https://nomad-lab.eu/projects/16CgxmDVSsCFqUTAlCRpAQ) |
| AGPLATE | `bUq2_BXsRY2KCip9n2EbDA` | 631 | generality test (below) |
| AUPHASE | `s_ekv-DCRn-54qNc0-ebVg` | 237 | generality test (below) |
| AUTIME | `0TJxcoV7TtOC-1FCmGfAlw` | 817 | generality test (below) |
| MEMDIFF | `OnL75FP4TB-zruUsOF9zXg` | 335 | generality test (below) |
| PRG schema | `oEI2c9aTTye-CJxeR-EBkQ` | 1 | shared schema upload, core 1.0.0 ([`schema/shared_upload.yaml`](../../schema/shared_upload.yaml)) |

All are shared with the NOMAD group *Pozzo Research Group* (`X2hT6WMbRva0v-AZqKAulQ`, reviewers) and processed with 0 errors and 0 warnings. Update: rebuild, validate, `nomad_client.py add` (entry IDs kept). `nomad_reports/` (local) holds the latest report per upload with all entry IDs, for checking that IDs do not change.


## Validation against the papers

`tools/reproduce_paper_figures.py` redraws key published figures from NOMAD data only; all match, also after the G10 conversion ([report](https://claude.ai/artifact/SvmwWGmhbBLt6RcR9Ks27Z)). Run it as a baseline before changing an upload (about 5 minutes).

- CdSe peak positions agree with the spectra only as loosely as in the source files (UV-Vis 59 %, PL 45 % within 3 nm): that is the paper's peak picking.
- P3HT has no SAXS of pure PS-PI-PS (paper Fig. 10a shows it). The check reads search fields and NeXus files, not sample-page figures.

## Publication

| Project | Source data (licence) | Group-storage files | Ready |
|---|---|---|---|
| P3HT | RSC ESI (PI to confirm CC BY 4.0) | none | yes (dataset `XX_n6E12RZ23rNFHk1A6uw`; NOMAD DOI after publishing) |
| SILICA | Zenodo 10.5281/zenodo.16994907 (CC BY 4.0) | none | yes (dataset `S-me0Ch_TUq3L2uly3AZMQ`) |
| CDSE | Zenodo 10.5281/zenodo.7709445 (CC BY 4.0; 5 SHAP files GPL-3.0) | none | yes (dataset `MApa068gQDapadP6XG1Tvw`) |
| AUPEP | Zenodo 10.5281/zenodo.6588769 (CC BY 4.0) | none | yes (dataset `9m0fOfwdSjOD3XuaothkfQ`) |
| AGPLATE | GitHub pozzo-research-group/papers (no licence file; PI to confirm) | 145 (SEM TIFFs and NXem, TEM JPEGs) | yes (dataset `pQAZ3X23SbSgJhzP1yaDpQ`) |
| AUPHASE | GitHub pozzo-research-group/papers (no licence file; PI to confirm) | 2 | yes (dataset `f2jhZ3olQ4a8x6HxNEYVgw`) |
| AUTIME | Zenodo 10.5281/zenodo.8303993 (CC BY 4.0) | 38 (incl. 2.6 GB MD trajectories) | yes (dataset `R_ElaADLRueLV-SayCEgHA`) |
| MEMDIFF | Zenodo 10.5281/zenodo.17238337 (CC BY 4.0) | 65 (SAXS EDF images) | yes (dataset `8MtR7WdcSNWciZDFq3vqPw`) |

Order (the PI publishes in the GUI; publishing cannot be undone):
1. Done 2026-12-15: core 1.0.0 released; every upload rebuilt, added and reprocessed (now version 3: translator in `code/translator/`, READMEs name the public copies of group-storage files), entry IDs unchanged, 0 errors; final names, descriptions, references and one dataset each; all shared with the group; published figures redrawn from NOMAD data match.
2. Confirm licences (P3HT ESI, CDSE SHAP files, the `papers` repository) and read the READMEs (frozen at publication).
3. Publish the schema upload first (published entries probably need it published; untested). Later core versions go into a new schema upload.
4. Publish each project (no embargo), then `nomad_client.py doi "<dataset name>"` where no DOI exists elsewhere. Later data go into new uploads.

## Generality tests

Projects beyond the four references test whether schema, rules and tools fit the group's work; their translators stay in the git-ignored `trials/<code>/`. What each taught:

| Project | Upload | What it changed or showed |
|---|---|---|
| AGPLATE (closed-loop OT-2, UV-Vis, SAXS, TEM, SEM) | `bUq2_BXsRY2KCip9n2EbDA` | core 0.7 (NeXus of any definition, figures on any measurement), measurement-setting terms; request limit of ~1 MB (group storage); analyses needed links to the sets they chose (0.8 `decisions`) |
| AUPHASE (active-learning phase mapping) | `s_ekv-DCRn-54qNc0-ebVg` | core 0.8 (analysis figures), term `prediction error`; rule for undated data made precise |
| AUTIME (timed intervention; in situ SAXS and UV-Vis, AFM, DLS, MD) | `0TJxcoV7TtOC-1FCmGfAlw` | first test on the frozen core: no change. Simulations NOMAD cannot parse are analyses; a sample in two projects is recorded twice with an alias; spectra time series need one measurement per time point (no per-spectrum values) |
| MEMDIFF (H-cell diffusion tests, plate reader, SAXS) | `OnL75FP4TB-zruUsOF9zXg` | frozen core, no change: a new technique fits `PRGMeasurement` (`other`) with typed per-aliquot results |

## Review for version 1.0

Findings of the review of 2026-12-15 (ontology, schema, documents; the remaining papers):

1. **Schema (released as 1.0.0):** `SpectrumResult` and `ScatteringCurveResult` lacked `values`, unlike `PRGSampleResult`, so time series needed one measurement per time point (AUTIME kinetics; TR-SANS in the JCIS paper); enumerations lacked values the tests needed. Existing uploads keep their structure (AUTIME's series stay one entry per time point).
2. **Across schema versions:** published projects stay on 1.0 and are never converted; a later version goes into a new schema upload, additive only (no field renamed or removed), so 1.0 entries are valid later data. Lab IDs, entry types, text, elements, the API and `tools/nomad_data.py` (queries by field path and parameter name) work across versions; only the GUI's custom-field filters are bound to one schema upload and split (expected, untested). Hence a broad 1.0 and few releases; the fix for GUI filters is the schema as a plugin on an Oasis.
3. **Provenance:** the translators of AGPLATE, AUPHASE, AUTIME and MEMDIFF stay in the git-ignored `trials/`, but every upload now carries its translator, the toolkit and the registries (`code/translator/`), and its campaign the version history.
4. **Group-storage files** (SEM TIFFs, EDF images, MD trajectories): all have a public copy (Zenodo or GitHub); before publishing, each upload names it (FORMATS, large files; `UploadBuilder.keep(public_copy=…)`).
5. **Remaining papers:** Chiang 2025 (silica-lipid-DNA) brings HOOMD-blue simulations (analysis entries), DNA with cholesterol (`sequence_modifications`), multi-step assemblies (`derived_from`), Phenom SEM-STEM (no NXem reader: issue); Vaddi 2023 (metric phase maps) reanalyses external data (analysis inputs named by DOI); JCIS 2025 (TR-SANS of lipid nanoparticles) needs its data first, then time-resolved results and SLDs (term added).
6. **Documents:** stale statements on TEST uploads, simulations and versions removed; rules for translated data in one place; PLAN decisions point to the rules.

## Open items

1. **Search:** a parameter's name and value are filtered separately; name+value conditions use `search(params=…)` in `tools/nomad_data.py`. Full fix: schema as a plugin on a group Oasis.
2. **Data ownership:** uploads belong to personal accounts (PLAN Q13).
3. **Elements:** samples defined by volumes or molar concentrations get no elements.
4. **Workbook route:** deleted rows stay in NOMAD; per-container arrays only for spectroscopy; not yet piloted with a student.
5. **Not yet exercised:** NXstm, NXraman, NXellipsometry, NXxps, NXxrd; viewing by a second group member.
6. **Shared entries:** substances, instruments and protocols are copied into each upload under the same lab ID (no references between uploads).
7. **Git history** holds ~42 MB of old upload folders and ~140 MB of papers; rewriting it needs agreement.

## Next steps

1. Publication: the schema upload first, then the projects (steps above).
3. Review with the group; pilot one active project with a workbook; local Oasis, then the schema as a plugin ([central NOMAD vs Oasis](https://claude.ai/artifact/TYyzmU2gB8sFCdZja5Qnr6)).

## Environment

- **Credentials:** `.env` (git-ignored): `NOMAD_URL`, a personal access token, optionally `NOMAD_GROUP` (new uploads are shared with it). Check: `python3 .claude/skills/nomad-upload/scripts/nomad_client.py whoami`.
- **Builds and validation:** `~/.venvs/nomad` (nomad-lab 2.0.2 = central NOMAD, pynxtools, RDKit) and `~/.venvs/magic` (libmagic):
  ```bash
  python3.12 -m venv ~/.venvs/nomad && ~/.venvs/nomad/bin/pip install nomad-lab==2.0.2 pynxtools==0.16.0 rdkit
  conda create -y -p ~/.venvs/magic -c conda-forge libmagic        # or: brew install libmagic
  DYLD_FALLBACK_LIBRARY_PATH=~/.venvs/magic/lib ~/.venvs/nomad/bin/python tools/validate_upload.py <upload> /tmp/processed
  ```
- **NeXus conversion** (NXem, NXafm, NXxps ...): `~/.venvs/pynxtools` (pynxtools 0.17 with the em, spm, xps, raman, ellips readers) and `PRG_DATACONVERTER=~/.venvs/pynxtools/bin/dataconverter` (FORMATS).
- **Rebuilding examples:** each example README; a rebuild without source changes writes no files.
- **iCloud** (`~/Documents`): the builder syncs in place; validator and client refuse `name 2.ext` copies.
- **GitHub:** `gh pr edit` fails (Projects classic); use `gh api -X PATCH repos/pozzo-research-group/PRG-NOMAD-ELN-Generic/pulls/<n> -F body=@file`.

NOMAD behaviour and workarounds: [ONTOLOGY](ONTOLOGY.md#nomad-implementation-notes) and the [upload skill](../../.claude/skills/nomad-upload/SKILL.md).
