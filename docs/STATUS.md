# Project status and next steps

> **Last updated:** 2026-12-03. Start here when resuming.
> **Plan and decisions:** [PLAN.md](PLAN.md) (v0.5, decisions in §9) · [ONTOLOGY.md](ONTOLOGY.md) (v0.5) · [DATA_RULES.md](DATA_RULES.md) (v0.4) · adding a project: [NEW_PROJECT.md](NEW_PROJECT.md).

## Where things stand

| Item | State |
|---|---|
| Background papers | 11 papers organized in `Background Docs/` with PDFs, supplementary files and READMEs. Downloaded Zenodo/GitHub data (~6.5 GB) are on disk but git-ignored. |
| Student guide | `docs/STUDENT_GUIDE.md`: introductory guide for students, built on the P3HT/SIS example. Its Python search and NXcanSAS-download examples were tested on upload v0.5. |
| Shared core | `schema/prg_eln.archive.yaml` (core schema v0.2: issues, components with amounts, measurement backgrounds, run files), `schema/projects.yaml` (project codes P3HT, SILICA), `tools/prg_eln/` (IDs, builder, NXcanSAS), `tools/validate_upload.py` (lint + processing + parser check). Each project adds `schema/prg_<project>.archive.yaml` and a build script. |
| Plan, ontology, data rules | Agreed decisions D1–D6: IDs for every entry type (samples `PRG_<PROJECT>_<descriptor>_<YYYYMMDD>`, substances `PRG_SUB_<substance>_<supplier>-<product>_<lot>`, runs, measurements, sets, campaigns, instruments, protocols; DATA_RULES R1); every well is a Sample; stocks are `kind: stock`; storage split; one standard with blanks for unknown values; simulations follow NOMAD's computational model. Open questions Q7–Q12 remain (PLAN §9). |
| P3HT/SIS example (project P3HT) | `examples/p3ht-sis-preview/`: project schema, upload folder (65 ELN entries + 20 NXcanSAS), translator and preview page. Rebuilt on the shared core as v0.6; local validation 85/85; uploaded as v0.6. |
| Silica example (project SILICA) | `examples/silica-solgel/`: project schema, translator, upload folder (224 ELN entries + 135 NXcanSAS). Local validation 359/359, 0 errors. |
| `nomad-upload` skill | `.claude/skills/nomad-upload/` (SKILL.md + `scripts/nomad_client.py`). Tested against central NOMAD: login, upload, processing report, single-file replacement. |
| Central NOMAD, SILICA v0.2 (current) | **ID `H6NpLRbvRSyQS24qtzQWPw`**, private and unpublished: [open](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/H6NpLRbvRSyQS24qtzQWPw). **359/359 entries succeeded, 0 errors, 0 warnings** (224 ELN + 135 NXcanSAS). Stock references resolve on the server. Known gap: a sample's searchable elements (C, H, O, N) miss Si, because elements are derived only from components with masses and the TEOS reaches the sample through a stock with volumes only. |
| Central NOMAD, P3HT v0.6 (current) | **ID `rnmTjDs9QTyEGOgeOEffaQ`**, private and unpublished: [open](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/rnmTjDs9QTyEGOgeOEffaQ). **85/85 entries succeeded, 0 errors, 0 warnings.** Built on the shared core (project schema, entity IDs, issues, Seattle time zone). SILICA v0.1 (`h0yg8FlPSdaVPdiNyAdSDw`) was deleted on 2026-12-03. |
| Central NOMAD, P3HT v0.5 (superseded; delete on request) | **ID `Wfmj0XRAQ_eL8I6g087mnw`**, private and unpublished: [open](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/Wfmj0XRAQ_eL8I6g087mnw). 84/84 entries succeeded. Uses the naming convention: sample IDs and names `PRG_<PROJECT>_<descriptor>_<YYYYMMDD>` (e.g. `PRG_P3HT_RRa-01wt-150C_20230816`), and substance IDs `PRG_SUB_<substance>_<supplier>-<product>_<lot>` with provenance fields. The student guide's examples were tested against it. Campaign workflow split into sub-workflows As cast / Pressed 110 / 150 / 250 °C. Test uploads v0.1–v0.4 were deleted on 2026-12-03. Built with the pre-v0.6 tools (single schema file, old entity IDs). |
| GitHub | PR [#1](https://github.com/LiloUW/PRG-NOMAD-ELN-Generic/pull/1) (plan, ontology, rules, first preview) was merged into `main` on 2026-12-03. Follow-up PR [#2](https://github.com/LiloUW/PRG-NOMAD-ELN-Generic/pull/2), on branch `eln-plan-and-preview`, has the upload skill, NXcanSAS data, connected workflows and this file. It is open and awaiting merge. |

## Next steps (in order)

1. **Review SILICA v0.2 in the NOMAD interface** (user): 
   - [campaign graph (synthesis, USAXS, SAXS)](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/H6NpLRbvRSyQS24qtzQWPw/entry/id/FnlSP-C_vvEAFvls-EAlwkleBlMP)
   - [sample PRG_SILICA_SobolBatch-18_20250329](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/H6NpLRbvRSyQS24qtzQWPw/entry/id/ggi3j7ofcarBdgW8uGpmtqdB47Gw) (paper sample 1)
   - [USAXS record](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/H6NpLRbvRSyQS24qtzQWPw/entry/id/BN9vVZkcb_Tj8j4EkBiCkZt8pd4p) and [its NXcanSAS curve](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/H6NpLRbvRSyQS24qtzQWPw/entry/id/prqDJ0JcUyu5ZAFGdzu7cVdY_BoL)
   - [SAXS record](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/H6NpLRbvRSyQS24qtzQWPw/entry/id/CoToz9URjwNU1Go1DSMAQDlOXrdO) and [its NXcanSAS curve](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/H6NpLRbvRSyQS24qtzQWPw/entry/id/W6DuNPv3DpwYOZKZ7wXJ9mOb4utW)

2. **Review P3HT v0.6 in the NOMAD interface** (user): [campaign graph](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/rnmTjDs9QTyEGOgeOEffaQ/entry/id/xYG4mhVv_72lUsrWrcbX3273NG2K), [sample PRG_P3HT_RRa-01wt-150C_20230816](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/rnmTjDs9QTyEGOgeOEffaQ/entry/id/c-5v0dAUKy_rXHExJJu5nsrnZYp-), [SAXS record](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/rnmTjDs9QTyEGOgeOEffaQ/entry/id/7SmY1oAX6-Q7Uc39FO0-X90zXxFG). Then decide whether to delete P3HT v0.5. Earlier v0.5 links:
   - [campaign graph split by temperature](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/Wfmj0XRAQ_eL8I6g087mnw/entry/id/kaxahEV-KENIVScKEem-_OaWAhSB)
   - [NXcanSAS curve (150 °C)](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/Wfmj0XRAQ_eL8I6g087mnw/entry/id/kEq9DWQUcZT3vBLHf7_3_OqP_AcZ)
   - [SAXS record](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/Wfmj0XRAQ_eL8I6g087mnw/entry/id/MyowRGnDmmnC-YeYdafgnvTs3G2P)
   - [sample PRG_P3HT_RRa-01wt-150C_20230816](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/Wfmj0XRAQ_eL8I6g087mnw/entry/id/mUhF5dYY52-hatfHms8VBe_AN6hZ)
   - naming: sample and substance entry names are the new IDs.
3. **Merge PR #2** (user), after reviewing.
4. **Test the design-table route** as a separate small upload of `examples/p3ht-sis-preview/design-table-upload/`. Expect 17 sample entries to be created from the CSV. Check that their `m_def` resolves to the schema.
5. **Local NOMAD Oasis (Docker)** for testing without touching central NOMAD (see Environment below).
6. **Decide open questions Q7–Q12** (PLAN §9) with the group.
7. **Later (Phase 1–2):**
   - translate a campaign with iterations and decisions: silver nanoplates (Chiang 2024) or CdSe (Politi 2023);
   - SILICA: add the SasView fits (ESI S2) as Analysis entries, and DLS/TEM if the files are found;
   - one shared schema across uploads (Python plugin) so custom fields are searchable across projects;
   - report the two tabular-parser issues to FAIRmat (scalar unit conversion; Enum values serialized as numpy objects in table-created entries);
   - start the Python plugin (Xeuss header parser, ID minting, validation);
   - optionally trial FAIRmat's `nomad-llm-extraction` on one paper's methods section.

## Environment for resuming

- **Credentials:** `.env` in the repository root (git-ignored) holds `NOMAD_URL` and a personal access token. Never print or commit it. Check it with `python3 .claude/skills/nomad-upload/scripts/nomad_client.py whoami`.
- **Local NOMAD for offline validation and builds:** the earlier virtualenv was in a temporary session folder and may be gone. Recreate it (it also has the packages the build scripts need: PyYAML, numpy, h5py):
  ```bash
  python3.12 -m venv ~/.venvs/nomad && ~/.venvs/nomad/bin/pip install nomad-lab pynxtools==0.16.0   # 2.0.1 tested
  # libmagic: either `brew install libmagic`, or an isolated conda env:
  conda create -y -p ~/.venvs/magic -c conda-forge libmagic
  DYLD_FALLBACK_LIBRARY_PATH=~/.venvs/magic/lib ~/.venvs/nomad/bin/python \
      tools/validate_upload.py examples/silica-solgel/upload /tmp/processed
  ```
- **Docker:** Docker Desktop is installed but has not been launched yet; there is no socket and no `docker` on the PATH. Before setting up a local Oasis:
  1. Open Docker Desktop and complete the first run.
  2. Set memory to about 8 GB (Settings → Resources).
  3. Enable the CLI tools on the system PATH (Settings → Advanced).

  Until then the CLI is at `/Applications/Docker.app/Contents/Resources/bin/docker`.
- **Rebuilding the examples:** see each example's README ([P3HT](../examples/p3ht-sis-preview/README.md) → Reproduce, [SILICA](../examples/silica-solgel/README.md) → Rebuild and check). Builds are reproducible: a rebuild with no source change writes no files.

## Gotchas learned so far

- Custom-field search IDs include the schema's entry ID (`data.<field>#entry_id:<schema entry>.<Section>`), so a schema uploaded inside a project is per-upload. Cross-upload search needs one shared schema (a shared schema upload or a plugin).

- **The repository is in iCloud-synced `~/Documents`.** Deleting and recreating many files quickly makes iCloud add `name 2.ext` copies; uploaded, they become extra entries (SILICA v0.1). The builder stages and syncs in place; the validator and the upload client refuse such copies.
- One folder per measurement for NeXus files: dozens of parsed files in one folder trigger "many aux files in its directory" warnings.
- Project schemas extend the core across files (`base_sections: ['../upload/raw/schema/prg_eln.archive.yaml#PRGSample']`); verified locally and on central NOMAD.
- Offline validation cannot resolve references two levels deep (sample → stock → substance) or create entries from a design table; the validator reports these as "offline-only". Python `SyntaxWarning: … not derived from its definition` during local validation is harmless.
- Large uploads (300+ entries) take more than 10 minutes to process on central NOMAD; run the upload in the background.
- Scattering curves go in **NeXus NXcanSAS** (`tools/prg_eln/nxcansas.py`), parsed by NOMAD's NeXus parser. For local validation, install `pynxtools==0.16.0` next to `nomad-lab`.
- The `Experiment`-based campaign gave unconnected graph boxes, so the campaign is now an `Entity` with an explicit `workflow2`.
- All references between entries use the archive form (`../upload/archive/mainfile/<path>#data`); the raw form is not resolvable in the interface.
- Never name an upload folder `raw/` (the NeXus viewer strips it). NeXus strings must be UTF-8 (h5py `string_dtype`), and enumeration values must match exactly.
- A sample that is processed again (cast → pressed) is recorded as a new sample `derived_from` the intermediate, so workflows form a chain rather than a loop.

- Campaign (`Experiment`) steps must reference activities as `../upload/archive/mainfile/<path>#data`. Raw references leave the campaign's workflow tasks empty.
- The local `nomad parse` resolves `../upload/raw/` from the mainfile's folder; use `tools/validate_upload.py`, which pins it to the upload root and maps `archive/mainfile` references back to raw ones.
- Central NOMAD sometimes drops connections on archive reads (the client retries). `POST /uploads` needs `Accept: application/json`.
- Tabular parser (2.0.1): store values in template units; use `str` rather than `Enum` for table-filled fields.
- An empty `datetime` is stamped with upload time, so translated entries note unknown dates in their description.
