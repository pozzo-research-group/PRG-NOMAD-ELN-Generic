# Project status and next steps

> **Last updated:** 2026-12-03. Start here when resuming.
> **Plan and decisions:** [PLAN.md](PLAN.md) (v0.4, decisions in §9) · [ONTOLOGY.md](ONTOLOGY.md) (v0.4) · [DATA_RULES.md](DATA_RULES.md) (v0.3).

## Where things stand

| Item | State |
|---|---|
| Background papers | 11 papers organized in `Background Docs/` with PDFs, supplementary files and READMEs. Downloaded Zenodo/GitHub data (~6.5 GB) are on disk but git-ignored. |
| Student guide | `docs/STUDENT_GUIDE.md`: introductory guide for students, built on the P3HT/SIS example. Its Python search and NXcanSAS-download examples were tested on upload v0.5. |
| Plan, ontology, data rules | Agreed decisions D1–D6: sample IDs `PRG_<PROJECT>_<descriptor>_<YYYYMMDD>` and substance IDs `PRG_SUB_<substance>_<supplier>-<product>_<lot>`; every well is a Sample; stocks are `kind: stock`; storage split; one standard with blanks for unknown values; simulations follow NOMAD's computational model. Open questions Q7–Q12 remain (PLAN §9). |
| P3HT/SIS preview | `examples/p3ht-sis-preview/`: YAML schema, upload folder (64 ELN entries + 20 NXcanSAS files), tools and preview page. Local validation passes 84/84 (nomad-lab 2.0.1). |
| `nomad-upload` skill | `.claude/skills/nomad-upload/` (SKILL.md + `scripts/nomad_client.py`). Tested against central NOMAD: login, upload, processing report, single-file replacement. |
| Central NOMAD test upload v0.5 (current; the only one) | **ID `Wfmj0XRAQ_eL8I6g087mnw`**, private and unpublished: [open](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/Wfmj0XRAQ_eL8I6g087mnw). 84/84 entries succeeded. Uses the naming convention: sample IDs and names `PRG_<PROJECT>_<descriptor>_<YYYYMMDD>` (e.g. `PRG_P3HT_RRa-01wt-150C_20230816`), and substance IDs `PRG_SUB_<substance>_<supplier>-<product>_<lot>` with provenance fields. The student guide's examples were tested against it. Campaign workflow split into sub-workflows As cast / Pressed 110 / 150 / 250 °C. Test uploads v0.1–v0.4 were deleted on 2026-12-03. |
| GitHub | PR [#1](https://github.com/LiloUW/PRG-NOMAD-ELN-Generic/pull/1) (plan, ontology, rules, first preview) was merged into `main` on 2026-12-03. Follow-up PR [#2](https://github.com/LiloUW/PRG-NOMAD-ELN-Generic/pull/2), on branch `eln-plan-and-preview`, has the upload skill, NXcanSAS data, connected workflows and this file. It is open and awaiting merge. |

## Next steps (in order)

1. **Review v0.5 in the NOMAD interface** (user):
   - [campaign graph split by temperature](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/Wfmj0XRAQ_eL8I6g087mnw/entry/id/kaxahEV-KENIVScKEem-_OaWAhSB)
   - [NXcanSAS curve (150 °C)](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/Wfmj0XRAQ_eL8I6g087mnw/entry/id/kEq9DWQUcZT3vBLHf7_3_OqP_AcZ)
   - [SAXS record](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/Wfmj0XRAQ_eL8I6g087mnw/entry/id/MyowRGnDmmnC-YeYdafgnvTs3G2P)
   - [sample PRG_P3HT_RRa-01wt-150C_20230816](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/Wfmj0XRAQ_eL8I6g087mnw/entry/id/mUhF5dYY52-hatfHms8VBe_AN6hZ)
   - naming: sample and substance entry names are the new IDs.
2. **Merge PR #2** (user), after reviewing v0.5.
3. **Test the design-table route** as a separate small upload of `examples/p3ht-sis-preview/design-table-upload/`. Expect 17 sample entries to be created from the CSV. Check that their `m_def` resolves to the schema.
4. **Bring the preview to ontology v0.4:** Issue subsection (rest-time conflict, "Align" column), `translated from existing records` value source, description notes for unknown synthesis dates, Campaign reference field for related simulations. Then rebuild, validate and upload as a new test upload. Delete the old one only if the user asks.
5. **Local NOMAD Oasis (Docker)** for testing without touching central NOMAD (see Environment below).
6. **Decide open questions Q7–Q12** (PLAN §9) with the group.
7. **Later (Phase 1–2):**
   - translate CdSe (Politi 2023) and silver nanoplates (Chiang 2024);
   - report the two tabular-parser issues to FAIRmat (scalar unit conversion; Enum values serialized as numpy objects in table-created entries);
   - start the Python plugin (Xeuss header parser, ID minting, validation);
   - optionally trial FAIRmat's `nomad-llm-extraction` on one paper's methods section.

## Environment for resuming

- **Credentials:** `.env` in the repository root (git-ignored) holds `NOMAD_URL` and a personal access token. Never print or commit it. Check it with `python3 .claude/skills/nomad-upload/scripts/nomad_client.py whoami`.
- **Local NOMAD for offline validation:** the earlier virtualenv was in a temporary session folder and may be gone. Recreate it:
  ```bash
  python3.12 -m venv ~/.venvs/nomad && ~/.venvs/nomad/bin/pip install nomad-lab   # 2.0.1 tested
  # libmagic: either `brew install libmagic`, or an isolated conda env:
  conda create -y -p ~/.venvs/magic -c conda-forge libmagic
  DYLD_FALLBACK_LIBRARY_PATH=~/.venvs/magic/lib ~/.venvs/nomad/bin/python \
      examples/p3ht-sis-preview/tools/validate_upload.py examples/p3ht-sis-preview/upload /tmp/processed
  ```
- **Docker:** Docker Desktop is installed but has not been launched yet; there is no socket and no `docker` on the PATH. Before setting up a local Oasis:
  1. Open Docker Desktop and complete the first run.
  2. Set memory to about 8 GB (Settings → Resources).
  3. Enable the CLI tools on the system PATH (Settings → Advanced).

  Until then the CLI is at `/Applications/Docker.app/Contents/Resources/bin/docker`.
- **Rebuilding the preview:** see [examples/p3ht-sis-preview/README.md](../examples/p3ht-sis-preview/README.md) → Reproduce.

## Gotchas learned so far

- Custom-field search IDs include the schema's entry ID (`data.<field>#entry_id:<schema entry>.<Section>`), so a schema uploaded inside a project is per-upload. Cross-upload search needs one shared schema (a shared schema upload or a plugin).

- Scattering curves go in **NeXus NXcanSAS** (`tools/dat_to_nxcansas.py`), parsed by NOMAD's NeXus parser. For local validation, install `pynxtools==0.16.0` next to `nomad-lab`.
- The `Experiment`-based campaign gave unconnected graph boxes, so the campaign is now an `Entity` with an explicit `workflow2`.
- All references between entries use the archive form (`../upload/archive/mainfile/<path>#data`); the raw form is not resolvable in the interface.
- Never name an upload folder `raw/` (the NeXus viewer strips it). NeXus strings must be UTF-8 (h5py `string_dtype`), and enumeration values must match exactly.
- A sample that is processed again (cast → pressed) is recorded as a new sample `derived_from` the intermediate, so workflows form a chain rather than a loop.

- Campaign (`Experiment`) steps must reference activities as `../upload/archive/mainfile/<path>#data`. Raw references leave the campaign's workflow tasks empty.
- The local `nomad parse` resolves `../upload/raw/` from the mainfile's folder; use `tools/validate_upload.py`, which pins it to the upload root and maps `archive/mainfile` references back to raw ones.
- Central NOMAD sometimes drops connections on archive reads (the client retries). `POST /uploads` needs `Accept: application/json`.
- Tabular parser (2.0.1): store values in template units; use `str` rather than `Enum` for table-filled fields.
- An empty `datetime` is stamped with upload time, so translated entries note unknown dates in their description.
