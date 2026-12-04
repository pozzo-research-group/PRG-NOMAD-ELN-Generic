# Start here: research data in the Pozzo group

> **For:** new students. About 10 minutes to read. No coding needed to get started.
> **Then:** [SPREADSHEET.md](SPREADSHEET.md) (recording your work and sending it to NOMAD) · [DATA_RULES.md](DATA_RULES.md) (the rules on one page) · [USING_NOMAD_DATA.md](USING_NOMAD_DATA.md) (finding and reusing data) · [GLOSSARY.md](GLOSSARY.md).

## Why bother

We keep every sample, recipe and measurement in **NOMAD**, a materials-science database run by FAIRmat. Think of it as a lab notebook that is also searchable.

- **For you:** find any sample, its recipe and its data in seconds; write the "data availability" section of a paper as one DOI.
- **For the group:** your data stay usable after you graduate, and projects can be compared and combined.
- **For everyone:** published data get a DOI and are cited. You can also analyze millions of public entries from other groups ([USING_NOMAD_DATA.md](USING_NOMAD_DATA.md)).

## How it is organized

| Thing | In NOMAD | Example |
|---|---|---|
| A chemical you bought or made | **substance**, with supplier and lot | `PRG_SUB_TEOS_Aldrich_WXBC2231V` |
| Anything you make (stock, intermediate, final) | **sample**, with an ID that says what it is | `PRG_P3HT_RRa-05wt-150C_20230816` |
| Making it (by hand or by robot) | **run**, with protocol and steps | casting, pressing, robot synthesis |
| Characterizing it | **measurement**, with the instrument files | SAXS curve of that sample |
| The whole study | **campaign**, with a graph linking all of the above | |
| What the project is about | **project README**: overview, goals, sample-name legend | [an example](../examples/silica-solgel/project/README.md) |

Every project uses the same structure, so data from different students can be searched and analyzed together. Each project adds only its own design variables (e.g. press temperature, CTAB concentration).

## Six habits

The full rules, with the reasons for each, are in [DATA_RULES.md](DATA_RULES.md). In practice:

1. **Plan in a design table** (spreadsheet): one row per sample, units in the column names, blank cells when a value is unknown or does not apply (never 0 or "n/a").
2. **Give every sample its ID before you make it**, and put that ID into the instrument's sample-name field when you measure it.
3. **Record your chemicals down to the lot**, and what you actually weighed or dispensed.
4. **Write down what happened**: the protocol and its version, the date, anything that went differently.
5. **Keep instrument files as produced** and upload them with the records.
6. **Upload after every batch or measurement session**, not at the end of the project. Write open questions down as issues instead of guessing.

## Your first week

1. **NOMAD account:** sign up at [nomad-lab.eu](https://nomad-lab.eu/) (or the group Oasis, once it exists). Ask Lilo to add you to the group's uploads, so you can see the examples.
2. **Look at an example** in NOMAD: open the project, then its campaign entry (named `PRG_<PROJECT>_CAMP_…`); the workflow graph is on that entry's page. Follow one sample from its chemicals to its scattering curve. Read the two project READMEs ([P3HT](../examples/p3ht-sis-preview/project/README.md), [SILICA](../examples/silica-solgel/project/README.md)).
3. **Get your project code** (e.g. `P3HT`, `SILICA`) from Lilo. It goes into every ID.
4. **Write your project README** from the [template](templates/PROJECT_README.md): what, why, how, and what your sample names mean.
5. **Start your campaign workbook** with your mentor: one spreadsheet you keep adding rows to ([SPREADSHEET.md](SPREADSHEET.md)); [NEW_PROJECT.md](NEW_PROJECT.md) describes the one-time project setup.

## Putting data into NOMAD

**One project = one living upload per campaign.** You create it once and add to it after every batch. You never delete it and rebuild it: entry links and bookmarks would break.

| Task | How (available now) |
|---|---|
| Record your work | Add rows to your campaign workbook: the run, its samples, their measurements ([SPREADSHEET.md](SPREADSHEET.md)). |
| Send it | `python tools/prg_batch.py build <workbook>` checks it and prepares only what is new; the first time `nomad_client.py upload …` creates the campaign's upload, afterwards `nomad_client.py add …` adds each batch (the build prints the exact command). Or ask Claude Code: *"Build my SILICA workbook and add the new batch."* |
| Check it | NOMAD shows each entry's processing status; fix anything red before the next batch. |
| Share it | Add coauthors to the upload in NOMAD. It stays private until publication. |
| Publish | With Lilo, at paper time: publish the upload and create a dataset DOI. |

Trying things out? Make a separate upload with **TEST** in its name; those can be deleted freely.

**Still planned** (ask before relying on it): label printing, automatic step logging from robots, and instrument parsers that attach files to samples by ID.

## Checklists

**Every batch**
- [ ] Chemicals registered (supplier, lot, date received); stocks recorded as samples.
- [ ] Design table filled (units in headers, blanks for unknown).
- [ ] IDs assigned before synthesis; IDs entered at the instrument.
- [ ] Steps, amounts and deviations written down.
- [ ] Files uploaded to the campaign's upload; processing all green.

**Before submitting a paper**
- [ ] Every figure traces back in NOMAD to samples, recipe and raw data.
- [ ] Project README and open issues up to date.
- [ ] Upload published and dataset DOI cited in the paper.

Questions, or ideas to make this easier? Tell Lilo. The system exists to save you time and make your work last.
