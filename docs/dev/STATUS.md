# Status

> **Last updated:** 2026-12-09. Read first when resuming; update when uploads or findings change. Plan: [PLAN.md](PLAN.md) · model: [ONTOLOGY.md](ONTOLOGY.md) · agent instructions: [CLAUDE.md](../../CLAUDE.md).

## Resume here

- Last session (2026-12-10): **substance structures** (core v0.6, additive, uncommitted on branch `g10-conversion`): `PRGSubstance` is a plot section and has `bigsmiles` (polymers), `sequence`, `sequence_type`, `sequence_modifications`; `tools/prg_eln/chemistry.py` pins PubChem names to a CID (cache `pubchem_cache.yaml`, 16 names reviewed), computes peptide/DNA/RNA structures from sequences (RDKit) and draws every structure into the substance's `figures`. AUPEP peptides: sequence, formula, SMILES, mass (free termini inferred from the OT-2 script's weights, issue recorded). Polymers in BigSMILES: RRa-P3HT, PS-PI-PS (isoprene microstructure not recorded: 1,4/3,4/1,2 as alternatives, issue), Pluronic F127. Workbook `chemicals` sheet: `smiles`, `bigsmiles`, `sequence`, `sequence_type`, `sequence_modifications`. Rebuilt and validated (lint 0, 0 errors). Live (2026-12-10): core v0.6 added to the PRG schema upload (its README updated), then the 32 changed files (`examples/*/outgoing/structures/`, incl. three project READMEs that had old field names) added to the four uploads: 0 errors, 0 warnings, 0 entry IDs changed; peptides now indexed by formula and elements. Then: structure drawings were mirrored and blurry in NOMAD (Plotly image trace, y axis reset by NOMAD); now drawn at 3× resolution with the y axis pinned (`autorange: reversed`) and square pixels; the 27 redrawn substance entries (`examples/*/outgoing/structures2d/`) added to the four uploads: 0 errors, 0 warnings, entry counts unchanged. **3D trial** (TEST upload `4LWQllc8SnmEjnSMlsTRXw`, HEPES and MZ2, 2 entries, 0 errors): one RDKit conformer (ETKDG + MMFF) per molecule, as `results.material.topology` atoms (kept by NOMAD and indexed) and as a `.cif` next to the entry (Files-tab 3D preview); the .cif viewer did not show the molecules properly, so **decided: 2D drawings only**, no 3D structures (CLAUDE.md, SYNTHESIS). The trial code was not added to the toolkit; TEST upload deleted.
- 2026-12-09 (latest): **all projects converted to rule G10** (core sections + parameters on the shared PRG schema upload). Live uploads updated in place with `add` and `remove --retire-schema`: 0 errors, no entry ID changed, only the schema copies gone (below). Figure check after conversion matches the baseline. TEST uploads deleted. Before that: fourth project **AUPEP** (Lachowski 2022, peptide-directed Au nanoparticles; UV-Vis and USAXS) built, validated (lint 0, 0 errors) and uploaded (1227 entries, 0 errors, 0 warnings; figure check matches the dataset's UV-Vis and USAXS grids) first on its own project schema, now converted too. Toolkit: `UploadBuilder(schema_upload=True)`, `tools/schema_upload.py`, validator checks shared-schema uploads on a local copy; client sends at most 1 MB per request (central NOMAD now returns HTTP 413 at 3.7 MB). Figure check extended to AUPEP (PR #7, merged).
- Earlier on 2026-12-09: shared-schema test on central NOMAD passed (below); options paper [central NOMAD vs Oasis](https://claude.ai/artifact/TYyzmU2gB8sFCdZja5Qnr6) recommends central NOMAD for the pilot, an Oasis when a trigger is reached; `upload` now shares with the group after processing (PR #6). Also: NOMAD group *Pozzo Research Group* is reviewer on all three uploads; `nomad_client.py share` and `upload --group` (or `NOMAD_GROUP`); cross-project field search `search()` in `tools/nomad_data.py`. PR #4 (publication preparation) merged after rebuild and validation of all three examples (0 files changed; 0 errors, 0 warnings).
- 2026-12-08: the three uploads prepared for publication (below): field descriptions and `issues` on every entry type added to the schema (core v0.4); ESI PDFs removed; READMEs state licence and citation; final names, descriptions and references set; datasets created. `Background Docs/` is git-ignored except its READMEs (papers, ESI and data stay local). All live uploads updated and processed without errors or warnings.
- 2026-12-07: [USING_NOMAD_DATA](../USING_NOMAD_DATA.md) rewritten (setup, `tools/nomad_data.py`, simple plots, statistics, an LLM-prompt example, NOMAD screenshots); project codes widened to 4–16 characters; consistency check of schema and docs (below). Live uploads unchanged.
- Before that (2026-12-06): docs condensed, `CLAUDE.md` added, uploads validated against the papers, CdSe field fixed in NOMAD, upload client hardened against 504s.
- Start with the next steps below. Before changing an upload, run `python tools/reproduce_paper_figures.py <out-dir>` once as a baseline (about 5 minutes; downloads cached).

## Where things stand

- G10 conversion on `main`, uncommitted (2026-12-09). Start other new work on a branch.
- Four projects are translated and live on central NOMAD as private living uploads, all on the shared PRG schema upload with core sections and parameters only (rule G10); AUPEP is the reference for new projects.
- Students: [START_HERE](../START_HERE.md), [SPREADSHEET](../SPREADSHEET.md), [rules](../rules/README.md). Setup: [NEW_PROJECT](../NEW_PROJECT.md).

## Uploads on central NOMAD (private, unpublished, ready to publish)

| Upload | ID | Entries | Links |
|---|---|---|---|
| P3HT | `SCae7mfrS02QjOTpa7FbWQ` | 83 | [campaign](https://nomad-lab.eu/projects/SCae7mfrS02QjOTpa7FbWQ/entries/kThOH73DjNXoGwoDHVEPh5sw6NAW), [sample](https://nomad-lab.eu/projects/SCae7mfrS02QjOTpa7FbWQ/entries/JLpqWCwgMWxVmc5DsKLxGCogCtoA) |
| SILICA | `ulsP0I3gQvutNuHFzPZasA` | 357 | [campaign](https://nomad-lab.eu/projects/ulsP0I3gQvutNuHFzPZasA/entries/NfU5dHoPNAk6QzRcxD7tFo0iYuFi), [sample](https://nomad-lab.eu/projects/ulsP0I3gQvutNuHFzPZasA/entries/rqCYHbh7Q_Qwb2eJCm6yvwI25X4D) |
| CDSE | `1xHgeAkORv2n8KqLaOWyVg` | 2793 | [campaign](https://nomad-lab.eu/projects/1xHgeAkORv2n8KqLaOWyVg/entries/JNiyzk92d6BxXErzOcpBDpcyJ278), [sample](https://nomad-lab.eu/projects/1xHgeAkORv2n8KqLaOWyVg/entries/jGjMi6FSF4PBaYrXOCAf2OPJ7xby), [plate read](https://nomad-lab.eu/projects/1xHgeAkORv2n8KqLaOWyVg/entries/S-3_OFHFIRmFHlPzPGjrGJR8s-cq) |
| AUPEP | `16CgxmDVSsCFqUTAlCRpAQ` | 1227 | uploaded 2026-12-09 in 1 MB requests; [project](https://nomad-lab.eu/projects/16CgxmDVSsCFqUTAlCRpAQ) |
| PRG schema | `oEI2c9aTTye-CJxeR-EBkQ` | 1 | the shared schema upload: core v0.6 only; [`schema/shared_upload.yaml`](../../schema/shared_upload.yaml) |

All uploads are shared with the NOMAD group *Pozzo Research Group* (reviewers). All entries processed without errors or warnings (after the G10 conversion, 2026-12-09).
To update one: rebuild, validate, `nomad_client.py add <upload_id> <folder>` (entry IDs kept). Delete uploads only on request.

## Validation (2026-12-06)

`tools/reproduce_paper_figures.py` redraws 7 published figures from NOMAD data only (search index + NeXus files): all match ([report](https://claude.ai/artifact/SvmwWGmhbBLt6RcR9Ks27Z)).

- **Fixed:** CdSe `abs_peak_absorbance` held the mean absorbance at 300/320/340 nm and was empty for replicates 2 and 3 (source column renamed). Now `abs_mean_300_340nm` for all replicates (248/175/217, as in the source); plate reads state that no blank was subtracted; the translator stops on missing source columns.
- **Faithful:** CdSe peak positions vs spectra agree exactly as loosely in NOMAD as in the source files (UV-Vis 59 %, PL 45 % within 3 nm), so that is the paper's peak picking.
- **Known gaps:** P3HT has no SAXS of pure PS-PI-PS (paper Fig. 10a shows it); the check reads search fields and NeXus files, not sample-page figures.
- **Upload client:** a 504 once dropped an `add` silently. `add` now confirms that processing started, re-sends otherwise, and fails if the upload is unchanged. Earlier updates with 504s (P3HT, 2026-12-04) were confirmed on the server.

## Consistency check (2026-12-07)

Schema references resolve; registry sections and descriptor columns exist; example lab IDs in the docs exist in NOMAD; names in the docs exist in schema or code. Every schema field now has a description, and every entry type can carry issues (2026-12-08).

## Publication (prepared 2026-12-08)

Done: schema complete; validated (lint 0, errors 0, NOMAD 2.0.2); journal PDFs removed (NOMAD publishes under CC BY 4.0; ESI cited by DOI); project READMEs without draft notes, with licence and citation; upload names and descriptions final; references on every entry (paper DOI; Zenodo DOIs and code for SILICA and CDSE).

| Project | DOI for the data | Sources and licences |
|---|---|---|
| P3HT | none elsewhere: NOMAD DOI after publishing | raw data from the RSC ESI zip (paper under RSC terms) |
| SILICA | Zenodo 10.5281/zenodo.16994907 | Zenodo, CC BY 4.0 |
| CDSE | Zenodo 10.5281/zenodo.7709445 | Zenodo, CC BY 4.0; 5 SHAP files from GitHub `papers` (GPL-3.0) |

Before publishing (the PI):
1. **Decide on two licence points:** P3HT data come from the paper's ESI, and NOMAD will republish them under CC BY 4.0 (the group's own data; confirm); the 5 CDSE SHAP files are GPL-3.0 on GitHub (the group's own; confirm CC BY 4.0, or they are removed).
2. **Read the three project READMEs** (they freeze at publication); optionally add co-authors with NOMAD accounts (upload settings).
3. **Datasets** (done 2026-12-08; every entry is in its upload's dataset): P3HT `XX_n6E12RZ23rNFHk1A6uw` "PRG P3HT: RRa-P3HT / PS-PI-PS blend films (Soft Matter 2024)"; SILICA `S-me0Ch_TUq3L2uly3AZMQ` "PRG SILICA: automated sol-gel mesoporous silica (Digital Discovery 2025)"; CDSE `MApa068gQDapadP6XG1Tvw` "PRG CDSE: sonochemical CdSe nanocrystals (Digital Discovery 2023)".
4. **Publish** each upload in the GUI (Publish; no embargo). This cannot be undone.
5. **After publishing:** `nomad_client.py doi "<P3HT dataset name>"` for P3HT (SILICA and CDSE are cited by their Zenodo DOIs; a NOMAD DOI can be added too). Then update this table and the READMEs in the repository.

After publication the uploads are frozen: new data for these projects goes into a new upload.

## Shared-schema test (2026-12-09)

Entries can use a schema stored in another upload (`m_def: ../uploads/<schema upload ID>/raw/schema/<file>#<Section>`). Then a field has the same search key in every upload, so NOMAD's own filters work across projects.

- **Test:** TEST uploads on central NOMAD, shared with the group: schema `cZl3bGFRTMO4X2-2VnBM8g` (core + SILICA schema), projects A `bGbv-PqvQK26er4Qc9bW1Q` and B `Bpac9F98ReaU-1FXlKwYpQ` (a substance, a stock and a silica sample each); deleted 2026-12-09 after the test.
- **Results:** all entries processed; keys for `kind`, `lab_id`, `ctab_concentration` identical in A and B; one key filter (`kind = stock`; `ctab_concentration > 0`) found the entry in each upload; after replacing the schema file and reprocessing, keys were unchanged.
- **Rule found:** in the schema upload, project schemas must point at the core with `../uploads/<schema upload ID>/raw/schema/prg_eln.archive.yaml#…`, not `../upload/…` (that resolves in the entry's upload: "Archive contains definitions that have validation errors").
- **Caveats:** a key includes the entry's own type (hence G10: core sections only); a schema change needs every dependent upload reprocessed; not yet tested: viewing by a second group member, publishing (a published upload probably needs its schema upload published, which freezes a schema version), entry pages and plots in the browser.

## Universal-core test (2026-12-09)

Question: can every project use only core sections (plain `PRGSample`, project variables as `parameters`, ingredients as `components`) and still be searched across projects?

- **Test:** TEST uploads on central NOMAD: core-only schema `Xb1rxQ7zSMmI_qx1hj3uRQ`; project A `ZOGMHptsQ4G2oX1R6tmo-g` (silica-like: pH 5 and 8, temperature 25 °C) and B `4CfxRht7Ty-9d6Vot90sTQ` (gold-like: pH 9 and 6.5, peptide 89 and 40 µmol/L). All entries processed, 0 errors.
- **Works across projects:** one key per field for both uploads (e.g. `data.parameters.name`); search by parameter name ("pH" finds all four samples); NOMAD fills `results.material.elements` from components (search "Au" finds B's samples and HAuCl4; "Si" finds A's samples and TEOS); `results.eln.lab_ids` and `sections`.
- **Does not work in NOMAD's search:** a parameter's name and value are separate search items, so "pH > 7" also returns A1 (temperature 25) and B2 (peptide 40). The same holds for component name + concentration. In Python the pairing can be done on the returned entries (correct result A2, B1).
- **Decided and built (step 2):** rule G10: core sections only; every variable, condition and result is a structured `PRGParameter` (core v0.5, additive: `quantity`, `subject`, `condition`, `statistic`, `uncertainty`, `method`, `term_iri`; `name` built from them). 72 general quantity terms in [`schema/parameters.yaml`](../../schema/parameters.yaml), each mapped from the project fields of P3HT, SILICA, CDSE and AUPEP (`was:`); typed core field `PRGSample.total_volume`. Builder `param(quantity=…)`, validator check on shared-schema uploads (`tools/prg_eln/vocabulary.py`), `search(params=…)` with unit conversion. On central (TEST sample A3): all new fields stored; radius > 100 Å finds 12.5 nm; `total_volume` filters server-side.
- **Step 3, done (2026-12-09, uncommitted on `main`):** all four translators, the workbook route (`prg_batch.py`: parameter columns `<name> [unit]`, `total_volume_mL`) and both example workbooks write core `PRGSample` + parameters on the shared schema upload; project schemas and the P3HT tabular demo removed; `nomad_client.py remove --retire-schema`; `reproduce_paper_figures.py` reads old fields or parameters (`LEGACY` map); `nomad_data.with_parameters`. Live conversion: PRG schema upload got core v0.5, `prg_aupep` retired; AUPEP 1227, SILICA 357, P3HT 83, CDSE 2793 entries (`add` of the changed files in 1 MB batches, CDSE 2698 files ≈ 16 MB compressed; then `remove` of the schema copies): 0 errors, 0 entry IDs changed. Figure check before and after: identical numbers for all four projects.
- **Next:** commit and open a PR (user's go-ahead); the `examples/*/outgoing/g10-conversion/` folders can then be deleted.

## Open items

1. **Cross-project search:** members of the NOMAD group *Pozzo Research Group* (group ID `X2hT6WMbRva0v-AZqKAulQ`, reviewer on all uploads) see all group uploads in their searches. All uploads share the PRG schema upload, so NOMAD's filters work across projects; a parameter's name and value are filtered separately, so name+value conditions use `search(params=…)` in `tools/nomad_data.py`. Full fix: schema as a plugin on a group Oasis.
2. **Data ownership:** uploads belong to personal accounts (PLAN Q13).
3. **Elements from volumes:** samples defined by volumes or molar concentrations get no elements.
4. **Workbook route:** deleted rows stay in NOMAD; per-container arrays only for spectroscopy; no pilot with a real student yet.
5. **Not yet exercised:** NXem, NXafm/NXstm, NXraman, NXellipsometry, NXxps, NXxrd; typed sections for microscopy, DLS, thermal, GPC, NMR, electrochemistry.
6. **Iterations and decisions** (autonomous loops) not implemented.
7. **Git history** holds ~42 MB of formerly committed upload folders and ~140 MB of paper and ESI files (untracked 2026-12-08); rewriting needs agreement.

## Next steps

1. Publication steps above.
2. Check the token step in USING_NOMAD_DATA against NOMAD's user menu.
3. Review with the group (START_HERE, rules, one example upload, the validation report); settle PLAN Q7–Q13.
4. Pilot one active project with a campaign workbook and living upload; measure the effort; add its key figure to `reproduce_paper_figures.py`.
5. Local Oasis (Docker), then the schema as a plugin.
6. Optional: SAXS of pure PS-PI-PS for P3HT, if the ESI or lab records hold it; blank-subtracted CdSe spectra as an analysis entry if needed.

## Environment

- **RDKit** (`pip install rdkit` in `~/.venvs/nomad`) for substance structures.
- **Credentials:** `.env` (git-ignored) with `NOMAD_URL`, a personal access token and optionally `NOMAD_GROUP` (new uploads are shared with that group as reviewers). Check with `python3 .claude/skills/nomad-upload/scripts/nomad_client.py whoami`.
- **Validation and builds** use `~/.venvs/nomad` (installed 2026-12-08, nomad-lab 2.0.2 = central NOMAD) and `~/.venvs/magic` (libmagic):
  ```bash
  python3.12 -m venv ~/.venvs/nomad && ~/.venvs/nomad/bin/pip install nomad-lab==2.0.2 pynxtools==0.16.0   # match the server (nomad_client.py info)
  conda create -y -p ~/.venvs/magic -c conda-forge libmagic                                         # or: brew install libmagic
  DYLD_FALLBACK_LIBRARY_PATH=~/.venvs/magic/lib ~/.venvs/nomad/bin/python tools/validate_upload.py <upload> /tmp/processed
  ```
- **Rebuilding examples:** each example README ("Rebuild and check"); a rebuild without source changes writes no files.
- **Repository in iCloud** (`~/Documents`): the builder syncs in place; validator and client refuse `name 2.ext` copies.
- **GitHub:** `gh pr edit` fails (Projects-classic deprecation); use `gh api -X PATCH repos/LiloUW/PRG-NOMAD-ELN-Generic/pulls/<n> -F body=@file`.
- **Docker** Desktop installed, first run not yet done.

NOMAD behaviour and workarounds: [ONTOLOGY](ONTOLOGY.md#nomad-201-implementation-notes) and the [upload skill](../../.claude/skills/nomad-upload/SKILL.md).
