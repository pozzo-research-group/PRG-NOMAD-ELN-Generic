# Project status and next steps

> **Last updated:** 2026-12-03. Start here when resuming.
> **Plan and decisions:** [PLAN.md](PLAN.md) (v0.4, decisions in §9) · [ONTOLOGY.md](ONTOLOGY.md) (v0.4) · [DATA_RULES.md](DATA_RULES.md) (v0.3).

## Where things stand

| Item | State |
|---|---|
| Background papers | 11 papers organized in `Background Docs/` with PDFs, supplementary files and READMEs. Downloaded Zenodo/GitHub data (~6.5 GB) are on disk but git-ignored. |
| Plan, ontology, data rules | Agreed decisions D1–D6: ID scheme `PRG-<PROJECT>-<NNNN>`; every well is a Sample; stocks are `kind: stock`; storage split; one standard with blanks for unknown values; simulations follow NOMAD's computational model. Open questions Q7–Q12 remain (PLAN §9). |
| P3HT/SIS preview | `examples/p3ht-sis-preview/`: YAML schema, 51-entry upload, tools and preview page. Local validation passes 51/51 (nomad-lab 2.0.1). |
| `nomad-upload` skill | `.claude/skills/nomad-upload/` (SKILL.md + `scripts/nomad_client.py`). Tested against central NOMAD: login, upload, processing report, single-file replacement. |
| Central NOMAD test upload v0.4 (current) | **ID `UjJLxTTiTsircaeoB1T39Q`**, private and unpublished: [open](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/UjJLxTTiTsircaeoB1T39Q). 84/84 entries succeeded. The campaign workflow is split into sub-workflows: As cast / Pressed 110 / 150 / 250 °C ([campaign](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/UjJLxTTiTsircaeoB1T39Q/entry/id/wue4tMrLXYNXuVNdG5uH0xK8ocW8)). Waiting for the user's review. |
| GitHub | PR [#1](https://github.com/LiloUW/PRG-NOMAD-ELN-Generic/pull/1) (plan, ontology, rules, first preview) was merged into `main` on 2026-12-03. Follow-up PR [#2](https://github.com/LiloUW/PRG-NOMAD-ELN-Generic/pull/2), on branch `eln-plan-and-preview`, has the upload skill, NXcanSAS data, connected workflows and this file. It is open and awaiting merge. |

## Next steps (in order)

1. **Review v0.4 in the NOMAD interface** (user): the [campaign graph split by temperature](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/UjJLxTTiTsircaeoB1T39Q/entry/id/wue4tMrLXYNXuVNdG5uH0xK8ocW8). Superseded test uploads v0.1–v0.3 were deleted on 2026-12-03. Earlier v0.3 review links:
   - [campaign graph](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/UOinpi6BRTWZ-34X4XpyFg/entry/id/eLgyTgkuSHQXeUN7yty6NxXyBrbJ)
   - [NXcanSAS curve](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/UOinpi6BRTWZ-34X4XpyFg/entry/id/ZFhoUS3dWBbhCO3hALwos14hfr7P)
   - [SAXS record](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/UOinpi6BRTWZ-34X4XpyFg/entry/id/FKTopkqkyKpWtLd6fzvZhwAH5HiB)
   - [sample 0009](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/UOinpi6BRTWZ-34X4XpyFg/entry/id/17wJXt6ABEj-IMRDD_tE-pfbzNhp)

   If they look right, ask whether to delete v0.1 and v0.2. (Earlier v0.2 review links, kept for reference:
   - the campaign graph: [campaign](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/qWIwOmBfSISYGdNPSip_bw/entry/id/3WD1Gr2ARu9FFkPC2KWgd2o4oQV-);
   - the NXcanSAS curve view: [NeXus entry](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/qWIwOmBfSISYGdNPSip_bw/entry/id/iDj20rEmx_4jLYehgll2q2zK_lzV);
   - the SAXS ELN record linking to it: [measurement](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/qWIwOmBfSISYGdNPSip_bw/entry/id/oT3Jox4YphXOibUIek2L_p1NH89Z).

   If OK, ask whether to delete v0.1. (Earlier v0.1 note, kept for reference: **Check the campaign workflow graph in the NOMAD interface** (user).) Campaign entry: [link](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/7Rd1JOr0Qc2pfVoaq3GKzQ/entry/id/1Rb7fiTnpUdWZ02r00nmS8EyxcGM) → Overview (workflow graph card), or Data → `workflow2` → `tasks`. Also look at the 150 °C run ([link](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/7Rd1JOr0Qc2pfVoaq3GKzQ/entry/id/qViIuofUxW1c6EDtQO0_58lj57iY)) and sample PRG-P3HT-0009 ([link](https://nomad-lab.eu/prod/v1/gui/user/uploads/upload/id/7Rd1JOr0Qc2pfVoaq3GKzQ/entry/id/IjwTyQVerRMmgwHd3EZU7CJ8iezf)). If the campaign graph shows empty boxes, write task names and inputs/outputs explicitly into the campaign's `workflow2`.
2. **Merge PR #2** (user), after reviewing v0.4.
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
