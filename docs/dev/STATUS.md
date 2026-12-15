# Status

> **Last updated:** 2026-12-15. Read first when resuming; update when uploads or findings change. History is in git; this page holds the current state only. Plan: [PLAN.md](PLAN.md) · model: [ONTOLOGY.md](ONTOLOGY.md) · agents: [CLAUDE.md](../../CLAUDE.md).

## Current state

- Four reference projects (P3HT, SILICA, CDSE, AUPEP) and two generality tests (AGPLATE, AUPHASE) are live on central NOMAD as private living uploads, all on the shared PRG schema upload with core sections and parameters only (rule G10). Code on `main` (PR #9 merged). Start new work on a branch.
- Substances carry their chemistry (since core v0.6): formula, molar mass, SMILES (PubChem, CID pinned in `tools/prg_eln/pubchem_cache.yaml`), BigSMILES for polymers, sequences for peptides, peptoids, DNA and RNA, and a 2D drawing. 3D structures were tried on NOMAD and dropped (its viewers do not show molecules well).
- Core v0.7 (2026-12-10, live on the schema upload): any measurement can hold NeXus files of any definition NOMAD reads (`nexus_files`, `nexus_definition`), figures and settings as parameters; SEM converts to NXem (`tools/prg_eln/nexus.py`). The four live uploads were reprocessed on v0.7 (2026-12-10): all four 0 errors, 0 warnings, entry IDs unchanged.
- **Core v0.8 (2026-12-14, live on the schema upload):** `PRGAnalysis.decisions` (`PRGDecision`) links an analysis to the sample set it proposed or selected (closed loops); `PRGAnalysis` shows `figures` (model predictions, phase maps); term `prediction error`. The four examples rebuilt without a changed file and were reprocessed on v0.8; AGPLATE updated, AUPHASE created. Goal (the user, 2026-12-14): consolidate the core so it can be fixed before the projects are published.
- **Versions (core 0.9.0, 2026-12-14, live on the schema upload):** the core has a version, MAJOR.MINOR.PATCH, in `schema/shared_upload.yaml` with the SHA-256 of each released file (0.8.0 matches the live schema upload); `tools/schema_upload.py` records a release and refuses a changed core under a released version. Each project upload has versions (`versions.yaml` next to its README, `tools/new_version.py`, or `prg_batch.py build --changes`); the campaign entry records `upload_version`, `schema_version`, its SHA-256, the schema upload ID and the version history (`PRGUploadVersion`). The validator checks the campaign against the core; the client warns when a batch carries no new version. All six projects are at version 1 on NOMAD (only their campaign entries changed; entry IDs unchanged).
- PR #10 (merged 2026-12-10): PS-PI-PS molecular weights (Mn 150.204 kg/mol; Mw 217 kg/mol as a parameter; live P3HT updated); validator reports fields NOMAD ignores; AUPEP ready to publish; docs shortened.

## Uploads on central NOMAD (private, unpublished)

| Upload | ID | Entries | Links |
|---|---|---|---|
| P3HT | `SCae7mfrS02QjOTpa7FbWQ` | 83 | [campaign](https://nomad-lab.eu/projects/SCae7mfrS02QjOTpa7FbWQ/entries/kThOH73DjNXoGwoDHVEPh5sw6NAW), [sample](https://nomad-lab.eu/projects/SCae7mfrS02QjOTpa7FbWQ/entries/JLpqWCwgMWxVmc5DsKLxGCogCtoA) |
| SILICA | `ulsP0I3gQvutNuHFzPZasA` | 357 | [campaign](https://nomad-lab.eu/projects/ulsP0I3gQvutNuHFzPZasA/entries/NfU5dHoPNAk6QzRcxD7tFo0iYuFi), [sample](https://nomad-lab.eu/projects/ulsP0I3gQvutNuHFzPZasA/entries/rqCYHbh7Q_Qwb2eJCm6yvwI25X4D) |
| CDSE | `1xHgeAkORv2n8KqLaOWyVg` | 2793 | [campaign](https://nomad-lab.eu/projects/1xHgeAkORv2n8KqLaOWyVg/entries/JNiyzk92d6BxXErzOcpBDpcyJ278), [sample](https://nomad-lab.eu/projects/1xHgeAkORv2n8KqLaOWyVg/entries/jGjMi6FSF4PBaYrXOCAf2OPJ7xby), [plate read](https://nomad-lab.eu/projects/1xHgeAkORv2n8KqLaOWyVg/entries/S-3_OFHFIRmFHlPzPGjrGJR8s-cq) |
| AUPEP | `16CgxmDVSsCFqUTAlCRpAQ` | 1227 | [project](https://nomad-lab.eu/projects/16CgxmDVSsCFqUTAlCRpAQ) |
| AGPLATE | `bUq2_BXsRY2KCip9n2EbDA` | 631 | generality test (below) |
| AUPHASE | `s_ekv-DCRn-54qNc0-ebVg` | 237 | generality test (below) |
| AUTIME | `0TJxcoV7TtOC-1FCmGfAlw` | 817 | generality test on the frozen core (below) |
| MEMDIFF | `OnL75FP4TB-zruUsOF9zXg` | 335 | generality test on the frozen core (below) |
| PRG schema | `oEI2c9aTTye-CJxeR-EBkQ` | 1 | shared schema upload, core 0.9.0 ([`schema/shared_upload.yaml`](../../schema/shared_upload.yaml)) |

All are shared with the NOMAD group *Pozzo Research Group* (`X2hT6WMbRva0v-AZqKAulQ`, reviewers) and processed with 0 errors and 0 warnings. Update: rebuild, validate, `nomad_client.py add` (entry IDs kept). `nomad_reports/` (local) holds the latest report per upload with all entry IDs, for checking that IDs do not change.

## Validation against the papers

`tools/reproduce_paper_figures.py` redraws key published figures from NOMAD data only; all match, also after the G10 conversion ([report](https://claude.ai/artifact/SvmwWGmhbBLt6RcR9Ks27Z)). Run it as a baseline before changing an upload (about 5 minutes).

- CdSe peak positions agree with the spectra only as loosely as in the source files (UV-Vis 59 %, PL 45 % within 3 nm): that is the paper's peak picking.
- P3HT has no SAXS of pure PS-PI-PS (paper Fig. 10a shows it). The check reads search fields and NeXus files, not sample-page figures.

## Publication

Ready for all four: validated, journal PDFs removed (ESI cited by DOI), READMEs with licence and citation, final names and descriptions, one dataset per upload.

| Project | Data DOI | Dataset in NOMAD |
|---|---|---|
| P3HT | NOMAD DOI after publishing (raw data from the RSC ESI) | `XX_n6E12RZ23rNFHk1A6uw` |
| SILICA | Zenodo 10.5281/zenodo.16994907 (CC BY 4.0) | `S-me0Ch_TUq3L2uly3AZMQ` |
| CDSE | Zenodo 10.5281/zenodo.7709445 (CC BY 4.0; 5 SHAP files from GitHub, GPL-3.0) | `MApa068gQDapadP6XG1Tvw` |
| AUPEP | Zenodo 10.5281/zenodo.6588769 (CC BY 4.0) | `9m0fOfwdSjOD3XuaothkfQ` |

Before publishing (the PI):
1. Confirm the licences: P3HT ESI data and the 5 CDSE SHAP files republished under CC BY 4.0 (else remove the SHAP files).
2. Read the project READMEs (frozen at publication); optionally add co-authors.
3. Publish the PRG schema upload as well: published entries probably need their schema upload published (untested). Check first that every project's campaign `schema_version` is the version on the schema upload; publishing freezes that version, and later versions go into a new schema upload (projects published later name it).
4. Publish each upload in the GUI (no embargo; cannot be undone), then `nomad_client.py doi "<dataset name>"` for P3HT. Later data go into new uploads.

## Generality tests

The four examples are enough as references. Further projects test whether schema, rules and tools fit the diversity of the group's work: each goes straight into its living upload on central NOMAD after local validation (no TEST uploads: central NOMAD allows 10 unpublished uploads per user, 2026-12-14), its translator stays in the git-ignored `trials/<code>/` (not an example), and only general fixes (schema terms, toolkit, rules) enter the repository. Record each here: project, upload ID, what did not fit and what changed.

| Project | Upload | Findings |
|---|---|---|
| AGPLATE (silver nanoplates, closed-loop OT-2 + UV-Vis, SAXS, TEM, SEM) | `bUq2_BXsRY2KCip9n2EbDA` (631 entries, 0 errors) | Terms `scale factor`, `classification` and measurement settings (`pixel size`, `working distance`, ...) added. Core v0.7 needed: generic measurements could not show figures or hold NeXus files other than NXcanSAS/NXoptical_spectroscopy. Central NOMAD refuses requests ≥ ~1 MB (2026-12-10): 68 SEM TIFFs, their 68 NXem files and 8 TEM JPEGs stay on group storage (`external_files.csv`, SHA-256); previews on the entries. TEM JPEG exports cannot become NXem. An analysis could not reference the sample set it proposed (`Analysis.outputs` has only a name): fixed by `decisions` in core v0.8 (not yet on the server). Fixes: 16-bit thumbnails were blank; `step()` and `param()` check enumerations; validator ignores empty fields and checks NeXus definitions; client retries DNS failures, broken reads and overloaded GETs (central NOMAD was unstable on 2026-12-10). |
| AUPHASE (seed-mediated AuNP, active-learning phase mapping with a differentiable model; OT-2 + UV-Vis) | `s_ekv-DCRn-54qNc0-ebVg` (237 entries, 0 errors) | Fits the model: 14 loop iterations as sample sets, one analysis per model iteration with a `propose next samples` decision, `stop` on the final model, retrosynthesis analyses proposing the validation wells. Core v0.8 additions: analyses had no `figures` (a model-driven campaign's results are predictions, maps and gradient fields, not measurements); term `prediction error` (model vs later measurement). Design in stock volumes plus derived in-well concentrations (paper axes) and the model's unrounded proposal, all parameters. Friction: only 2 of 15 reads dated (IDs use the last documented date as a lower bound; the rule's "earliest documented date" was ambiguous between two dates and is now precise in docs/rules/README.md); plate identity per well unrecorded; model weights per iteration not in the dataset; 4621 pre-training spectra kept in 10 zip parts to stay under the ~1 MB request limit, not traceable to AGPLATE samples; retrosynthesis target and measured spectrum are the same array in the source; 48 undocumented compositions on the final plate; 2 files over the request limit (a 1.5 MB grid, the paper-plots notebook) on group storage. |
| AUTIME (peptide-directed Au nanoplatelets, robot-timed intervention; UV-Vis, in situ SAXS and UV-Vis, SEM, TEM, AFM, DLS, metadynamics) | `0TJxcoV7TtOC-1FCmGfAlw` (817 entries; 0 errors locally, server processing pending) | **First test on the frozen core (0.9.0): no schema change, no reprocessing of other uploads.** Only addition: the project code in `schema/projects.yaml` (a registry, not the schema; docs now say so). Decisions by the user (2026-12-15): (1a) the metadynamics has no computational entry (only PLUMED outputs, 2.6 GB of COLVAR on group storage, no GROMACS files NOMAD parses), so the free-energy calculation is a `PRGAnalysis`; (3a) three peptide-variant samples already in AUPEP are recorded again with their AUPEP lab IDs as aliases (references stay within an upload). Friction, all handled with existing fields: a time series of spectra of one sample has no per-spectrum time (`SpectrumResult`), so each time point is its own measurement with `time since start` (250 in situ UV-Vis entries); no terms for binding free energy or Guinier-Porod s, d, Q1 (quantity `other` + issue); the robot table repeats well names and IDs across delays (wells from the index); paper and robot table disagree on stock concentrations; cuvette delays labelled two ways; TEM PNGs undated (rule: earliest documented date). Bruker AFM converts to NXafm with a one-line ELN file; Thermo Fisher SEM TIFFs to NXem. Toolkit gaps (worked around in the translator): NeXus writers do not create folders; `read_xsact` keeps only the first `Data` header line. |
| MEMDIFF (automated H-cell membrane diffusion tests, OT-2 + plate reader; PEGDA hydrogels; SAXS) | `OnL75FP4TB-zruUsOF9zXg` (335 entries, 0 errors, 0 warnings) | **Second test on the frozen core (0.9.0): no schema change, no reprocessing.** Only addition: the project code in `schema/projects.yaml`. A diffusion test fits a generic `PRGMeasurement` (technique `other`): one per membrane, every aliquot read a `PRGSampleResult` with time, absorbance and concentration as values, so the kinetic series stays typed (unlike spectra, see AUTIME). Labware CAD files on the instrument entries. Friction, all handled with existing fields: plate-reader exports not in the dataset (no NXoptical; read wavelength inferred from the dye lambda max); aliquots are results, not sample entries (about 2000); thickness column labelled um but in mm, and 12 of 88 records imply another thickness through D = P L; 2 records without aliquot reads; one run labels a receptor chamber C0-C8; one merged SAXS curve missing; fit labels without a space; no terms for absorptivity or Porod/Lorentz exponents (quantity `other`; Porod exponent now needed by two projects: a candidate term). 2D SAXS images (EDF) on group storage. |

## Open items

1. **Search:** NOMAD's filters work across projects, but a parameter's name and value are filtered separately; name+value conditions use `search(params=…)` in `tools/nomad_data.py`. Full fix: schema as a plugin on a group Oasis.
2. **Data ownership:** uploads belong to personal accounts (PLAN Q13).
3. **Elements:** samples defined by volumes or molar concentrations get no elements.
4. **Workbook route:** deleted rows stay in NOMAD; per-container arrays only for spectroscopy; not yet piloted with a student.
5. **Not yet exercised:** NXafm/NXstm, NXraman, NXellipsometry, NXxps, NXxrd; typed sections for microscopy, DLS, thermal, GPC, NMR, electrochemistry; viewing by a second group member.
6. **Git history** holds ~42 MB of old upload folders and ~140 MB of papers; rewriting it needs agreement.

## Next steps

1. Publication steps above; check the token step in USING_NOMAD_DATA against NOMAD's user menu.
2. Review with the group (START_HERE, rules, one example, the validation report); settle PLAN Q7–Q13.
3. Pilot one active project with a workbook and living upload; measure the effort; add its key figure to `reproduce_paper_figures.py`.
4. Local Oasis (Docker installed, not yet run), then the schema as a plugin; options: [central NOMAD vs Oasis](https://claude.ai/artifact/TYyzmU2gB8sFCdZja5Qnr6) (central for the pilot, an Oasis when a trigger is reached).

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
- **GitHub:** `gh pr edit` fails (Projects classic); use `gh api -X PATCH repos/LiloUW/PRG-NOMAD-ELN-Generic/pulls/<n> -F body=@file`.

NOMAD behaviour and workarounds: [ONTOLOGY](ONTOLOGY.md#nomad-implementation-notes) and the [upload skill](../../.claude/skills/nomad-upload/SKILL.md).
