# Status

> **Last updated:** 2026-12-06. Read first when resuming; update when uploads or findings change. Plan: [PLAN.md](PLAN.md) · model: [ONTOLOGY.md](ONTOLOGY.md) · agent instructions: [CLAUDE.md](../../CLAUDE.md).

## Where things stand

- All work is on `main`; no open PR. Start new work on a branch.
- Three projects (P3HT, SILICA, CDSE) are translated and live on central NOMAD as private living uploads, with workflow graphs, NeXus entries and per-sample plots confirmed in the interface. They are the reference for future projects.
- Students: [START_HERE](../START_HERE.md), [SPREADSHEET](../SPREADSHEET.md), [rules](../rules/README.md). Setup: [NEW_PROJECT](../NEW_PROJECT.md).

## Uploads on central NOMAD (private, unpublished)

| Upload | ID | Entries | Links |
|---|---|---|---|
| P3HT v0.7 | `SCae7mfrS02QjOTpa7FbWQ` | 85 | [campaign](https://nomad-lab.eu/projects/SCae7mfrS02QjOTpa7FbWQ/entries/kThOH73DjNXoGwoDHVEPh5sw6NAW), [sample](https://nomad-lab.eu/projects/SCae7mfrS02QjOTpa7FbWQ/entries/JLpqWCwgMWxVmc5DsKLxGCogCtoA) |
| SILICA v0.3 | `ulsP0I3gQvutNuHFzPZasA` | 359 | [campaign](https://nomad-lab.eu/projects/ulsP0I3gQvutNuHFzPZasA/entries/NfU5dHoPNAk6QzRcxD7tFo0iYuFi), [sample](https://nomad-lab.eu/projects/ulsP0I3gQvutNuHFzPZasA/entries/rqCYHbh7Q_Qwb2eJCm6yvwI25X4D) |
| CDSE v0.2 | `1xHgeAkORv2n8KqLaOWyVg` | 2795 | [campaign](https://nomad-lab.eu/projects/1xHgeAkORv2n8KqLaOWyVg/entries/JNiyzk92d6BxXErzOcpBDpcyJ278), [sample](https://nomad-lab.eu/projects/1xHgeAkORv2n8KqLaOWyVg/entries/jGjMi6FSF4PBaYrXOCAf2OPJ7xby), [plate read](https://nomad-lab.eu/projects/1xHgeAkORv2n8KqLaOWyVg/entries/S-3_OFHFIRmFHlPzPGjrGJR8s-cq) |

All entries processed without warnings (2026-12-04). To update one: rebuild, validate, `nomad_client.py add <upload_id> <folder>` (entry IDs kept). Delete uploads only on request.

## Validation (2026-12-06)

`tools/reproduce_paper_figures.py` redraws 7 published figures from NOMAD data only (search index + NeXus files): all match ([report](https://claude.ai/artifact/SvmwWGmhbBLt6RcR9Ks27Z)). It found one CdSe error, now fixed: `abs_peak_absorbance` held the mean absorbance at 300/320/340 nm and was empty for replicates 2 and 3 (source column renamed). The field is now `abs_mean_300_340nm` for all replicates; plate reads state that no blank was subtracted.

## Open items

1. **Cross-project search:** project fields are searchable only within one upload. Fix: schema as a plugin on a group Oasis.
2. **Data ownership:** uploads belong to personal accounts (PLAN Q13).
3. **Elements from volumes:** samples defined by volumes or molar concentrations get no elements.
4. **Workbook route:** deleted rows stay in NOMAD; per-container arrays only for spectroscopy; no pilot with a real student yet.
5. **Not yet exercised:** NXem, NXafm/NXstm, NXraman, NXellipsometry, NXxps, NXxrd; typed sections for microscopy, DLS, thermal, GPC, NMR, electrochemistry; the design-table route (`examples/p3ht-sis-preview/design-table-upload/`).
6. **Iterations and decisions** (autonomous loops) not implemented.
7. **Git history** holds ~42 MB of formerly committed upload folders; rewriting needs agreement.

## Next steps

1. Review with the group; settle PLAN Q7–Q13.
2. Pilot one active project with a campaign workbook and living upload; measure the effort.
3. Local Oasis (Docker), then the schema as a plugin.

## Environment

- **Credentials:** `.env` (git-ignored) with `NOMAD_URL` and a personal access token. Check with `python3 .claude/skills/nomad-upload/scripts/nomad_client.py whoami`.
- **Validation and builds** need a virtualenv (not currently installed):
  ```bash
  python3.12 -m venv ~/.venvs/nomad && ~/.venvs/nomad/bin/pip install nomad-lab pynxtools==0.16.0   # NOMAD 2.0.1
  conda create -y -p ~/.venvs/magic -c conda-forge libmagic                                         # or: brew install libmagic
  DYLD_FALLBACK_LIBRARY_PATH=~/.venvs/magic/lib ~/.venvs/nomad/bin/python tools/validate_upload.py <upload> /tmp/processed
  ```
- **Rebuilding examples:** each example README ("Rebuild and check"); a rebuild without source changes writes no files.
- **Repository in iCloud** (`~/Documents`): the builder syncs in place; validator and client refuse `name 2.ext` copies.
- **GitHub:** `gh pr edit` fails (Projects-classic deprecation); use `gh api -X PATCH repos/LiloUW/PRG-NOMAD-ELN-Generic/pulls/<n> -F body=@file`.
- **Docker** Desktop installed, first run not yet done.

NOMAD behaviour and workarounds: [ONTOLOGY](ONTOLOGY.md#nomad-201-implementation-notes) and the [upload skill](../../.claude/skills/nomad-upload/SKILL.md).
