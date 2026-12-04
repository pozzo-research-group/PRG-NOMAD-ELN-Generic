# Start here: research data in the Pozzo group

> **For:** new students. About 10 minutes to read. No coding needed to get started.
> **Then:** [SPREADSHEET.md](SPREADSHEET.md) (recording your work and sending it to NOMAD) · [data rules](rules/README.md) (rules for all data, IDs, and a page per technique) · [USING_NOMAD_DATA.md](USING_NOMAD_DATA.md) (finding and reusing data) · [GLOSSARY.md](GLOSSARY.md).

## Why bother

We keep every sample, recipe and measurement in **NOMAD**, a materials-science database run by FAIRmat. Think of it as a lab notebook that is also searchable.

- **For you:** find any sample, its recipe and its data in seconds; write the "data availability" section of a paper as one DOI.
- **For the group:** your data stay usable after you graduate, and projects can be compared and combined.
- **For everyone:** published data get a DOI and are cited. You can also analyze millions of public entries from other groups ([USING_NOMAD_DATA.md](USING_NOMAD_DATA.md)).

## How it is organized

| Thing | In NOMAD | Example |
|---|---|---|
| A chemical you bought or made | **substance**, with supplier and lot | `PRG_SUB_TEOS_Aldrich_WXBC2231V` |
| Anything you make (stock, intermediate, final) | **sample**, with an ID that says what it is; its page shows all data measured on it (spectra, curves, image thumbnails) | `PRG_P3HT_RRa-05wt-150C_20230816` |
| Making it (by hand or by robot) | **run**, with protocol and steps | casting, pressing, robot synthesis |
| Characterizing it | **measurement**, with the instrument files | SAXS curve of that sample |
| The whole study | **campaign**, with a graph linking all of the above | |
| What the project is about | **project README**: overview, goals, sample-name legend | [an example](../examples/silica-solgel/project/README.md) |

Every project uses the same structure, so data from different students can be searched and analyzed together. Each project adds only its own design variables (e.g. press temperature, CTAB concentration).

## Your notebook still matters

NOMAD does not replace your laboratory notebook. Keep writing observations, surprises, failed attempts and ideas in it as you work. Write the lab IDs in the notebook and the notebook page in NOMAD, so each record leads to the other; anything that changes how a result should be read also goes into NOMAD as a note or an issue. Details: [Keep your laboratory notebook](rules/README.md#keep-your-laboratory-notebook).

## Every batch, in short

The [data rules](rules/README.md) give each rule with its reason and point you to the page for each of your techniques. In practice, for every batch:

- [ ] **Plan** in the design table of your workbook: one row per sample, units in the headers, blanks for unknown or not applicable (rules SYN-1, G3).
- [ ] **IDs before synthesis**, and the ID typed into each instrument (G1, G2).
- [ ] **Chemicals down to the lot**, stocks recorded as samples, amounts as actually weighed or dispensed (SYN-2, SYN-3).
- [ ] **What happened**: protocol and version, date, steps, anything that went differently, and robot files and logs (SYN-4, SYN-6, G7).
- [ ] **Files as produced, plus the standard format NOMAD reads** ([Standard formats](rules/FORMATS.md); the tools convert the common ones) (G4).
- [ ] **Uploaded to the campaign's upload** after the batch or measurement session, all entries green (G8).

**Before submitting a paper:** every figure traces back in NOMAD to samples, recipe and raw data; the project README and open issues are up to date; the upload is published with a dataset DOI cited in the paper.

## Your first week

1. **NOMAD account:** sign up at [nomad-lab.eu](https://nomad-lab.eu/) (or the group Oasis, once it exists). Ask Lilo to add you to the group's uploads, so you can see the examples.
2. **Look at an example** in NOMAD: open the project, then its campaign entry (named `PRG_<PROJECT>_CAMP_…`); the workflow graph is on that entry's page. Follow one sample from its chemicals to its scattering curve. Read the project READMEs ([P3HT](../examples/p3ht-sis-preview/project/README.md), [SILICA](../examples/silica-solgel/project/README.md), [CDSE](../examples/cdse-sonochem/project/README.md)).
3. **Get your project code** (e.g. `P3HT`, `SILICA`) from Lilo. It goes into every ID.
4. **Write your project README** from the [template](templates/PROJECT_README.md): what, why, how, and what your sample names mean.
5. **Start your campaign workbook** with your mentor: one spreadsheet you keep adding rows to ([SPREADSHEET.md](SPREADSHEET.md)); [NEW_PROJECT.md](NEW_PROJECT.md) describes the one-time project setup.

## Putting data into NOMAD

**One campaign = one living upload.** It is created once and grows after every batch; it is never deleted and rebuilt, so links stay valid. You add rows to your campaign workbook, run one command that checks it and prepares what is new, and send that to the upload (or ask Claude Code to do it). How: [SPREADSHEET.md](SPREADSHEET.md). Uploads stay private until you and Lilo publish them at paper time; add coauthors in NOMAD to share earlier. For trials, make a separate upload with **TEST** in its name.

**Still planned** (ask before relying on it): label printing, automatic step logging from robots, and instrument parsers that attach files to samples by ID.

Questions, or ideas to make this easier? Tell Lilo. The system exists to save you time and make your work last.
