# Status

> **Last updated:** 2026-12-07. Read first when resuming; update when uploads or findings change. Plan: [PLAN.md](PLAN.md) · model: [ONTOLOGY.md](ONTOLOGY.md) · agent instructions: [CLAUDE.md](../../CLAUDE.md).

## Resume here

- Last session (2026-12-07): [USING_NOMAD_DATA](../USING_NOMAD_DATA.md) rewritten (setup, `tools/nomad_data.py`, simple plots, statistics, an LLM-prompt example, NOMAD screenshots); project codes widened to 4–16 characters; consistency check of schema and docs (below). Live uploads unchanged.
- Before that (2026-12-06): docs condensed, `CLAUDE.md` added, uploads validated against the papers, CdSe field fixed in NOMAD, upload client hardened against 504s.
- Start with the next steps below. Before changing an upload, run `python tools/reproduce_paper_figures.py <out-dir>` once as a baseline (about 5 minutes; downloads cached).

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

All entries processed without warnings (CDSE last updated 2026-12-06). To update one: rebuild, validate, `nomad_client.py add <upload_id> <folder>` (entry IDs kept). Delete uploads only on request.

## Validation (2026-12-06)

`tools/reproduce_paper_figures.py` redraws 7 published figures from NOMAD data only (search index + NeXus files): all match ([report](https://claude.ai/artifact/SvmwWGmhbBLt6RcR9Ks27Z)).

- **Fixed:** CdSe `abs_peak_absorbance` held the mean absorbance at 300/320/340 nm and was empty for replicates 2 and 3 (source column renamed). Now `abs_mean_300_340nm` for all replicates (248/175/217, as in the source); plate reads state that no blank was subtracted; the translator stops on missing source columns.
- **Faithful:** CdSe peak positions vs spectra agree exactly as loosely in NOMAD as in the source files (UV-Vis 59 %, PL 45 % within 3 nm), so that is the paper's peak picking.
- **Known gaps:** P3HT has no SAXS of pure PS-PI-PS (paper Fig. 10a shows it); the check reads search fields and NeXus files, not sample-page figures.
- **Upload client:** a 504 once dropped an `add` silently. `add` now confirms that processing started, re-sends otherwise, and fails if the upload is unchanged. Earlier updates with 504s (P3HT, 2026-12-04) were confirmed on the server.

## Consistency check (2026-12-07)

- Schema references across files resolve; registry (`projects.yaml`) sections and descriptor columns exist; every example lab ID in the docs exists in NOMAD; names in the docs exist in schema or code; rebuilding the three examples writes no changes.
- Fixed: ONTOLOGY wording (`issues` are not on sets, instruments and protocols; `PRGSampleSet`); stale schema copies in the P3HT design-table route.
- **To decide:** about 85 schema fields have no `description` (NOMAD shows it as help), mostly in the core; and sample sets, instruments and protocols have no `issues`. Both are additive fixes, but the schema then has to be re-sent to the three live uploads.

## Open items

1. **Cross-project search:** project fields are searchable only within one upload. Fix: schema as a plugin on a group Oasis.
2. **Data ownership:** uploads belong to personal accounts (PLAN Q13).
3. **Elements from volumes:** samples defined by volumes or molar concentrations get no elements.
4. **Workbook route:** deleted rows stay in NOMAD; per-container arrays only for spectroscopy; no pilot with a real student yet.
5. **Not yet exercised:** NXem, NXafm/NXstm, NXraman, NXellipsometry, NXxps, NXxrd; typed sections for microscopy, DLS, thermal, GPC, NMR, electrochemistry; the design-table route (`examples/p3ht-sis-preview/design-table-upload/`).
6. **Iterations and decisions** (autonomous loops) not implemented.
7. **Git history** holds ~42 MB of formerly committed upload folders; rewriting needs agreement.

## Next steps

1. Decide on the two schema additions above (field descriptions; `issues` on sets, instruments, protocols); if yes, add, rebuild, validate, update the live uploads.
2. Check the token step in USING_NOMAD_DATA against NOMAD's user menu.
3. Review with the group (START_HERE, rules, one example upload, the validation report); settle PLAN Q7–Q13.
4. Pilot one active project with a campaign workbook and living upload; measure the effort; add its key figure to `reproduce_paper_figures.py`.
5. Local Oasis (Docker), then the schema as a plugin.
6. Optional: SAXS of pure PS-PI-PS for P3HT, if the ESI or lab records hold it; blank-subtracted CdSe spectra as an analysis entry if needed.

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
