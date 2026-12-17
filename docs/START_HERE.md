# Start here: research data in the Pozzo group

> **For:** new students. Five minutes. Then: [SPREADSHEET.md](SPREADSHEET.md) (recording and uploading) · [data rules](rules/README.md) · [GLOSSARY.md](GLOSSARY.md).

We keep every sample, recipe and measurement in **NOMAD** (FAIRmat's materials database), so anyone can find a sample, its recipe and its data, your data outlive your degree, and a paper's data become one citable DOI.

## How it is organized

| Thing | In NOMAD | Example |
|---|---|---|
| A chemical | **substance**, down to the lot, named by its label in `schema/substances.yaml` (same in every project) | `PRG_SUB_TEOS_Aldrich_WXBC2231V` |
| Anything you make (stock, intermediate, final) | **sample**; its page shows all its data | `PRG_P3HT_RRa-05wt-150C_20230816` |
| Making it | **run**, with protocol and steps | casting, pressing, robot synthesis |
| Characterizing it | **measurement**, with files in a standard format | a SAXS curve, a plate read |
| Deriving numbers | **analysis**, with software and code | peak fits, size distributions |
| The whole study | **campaign**, with a workflow graph | open its entry to see the graph |
| What the project is about | **project README** | [example](../examples/silica-solgel/project/README.md) |

Every project uses the same structure; a project adds only its own design variables.

## Every batch

- [ ] **Plan** in your campaign workbook: one row per sample, units in headers, blanks for unknown (SYN-1, G3).
- [ ] **IDs before synthesis**, typed into each instrument (G1, G2).
- [ ] **Chemicals down to the lot**; stocks as samples; amounts as actually delivered (SYN-2, SYN-3).
- [ ] **What happened**: protocol, date, steps, deviations, robot files and logs (SYN-4, SYN-6, G7).
- [ ] **Original files plus the standard format** ([FORMATS](rules/FORMATS.md)); the tools convert the common ones (G4).
- [ ] **Add the batch to the campaign's upload** and check every entry is green (G8).
- [ ] **Notebook** written as you work, with lab IDs in it and the page number in NOMAD.

Before submitting a paper: every figure traces back to samples, recipe and raw data in NOMAD; the README and issues are current; the upload is published with a DOI (with Lilo).

## Your first week

1. Make a NOMAD account at [nomad-lab.eu](https://nomad-lab.eu/) and ask Lilo for access to the group's uploads.
2. Open an example: the campaign entry (`PRG_<PROJECT>_CAMP_…`) shows the workflow graph; follow one sample from its chemicals to its data. Read the project READMEs ([P3HT](../examples/p3ht-sis-preview/project/README.md), [SILICA](../examples/silica-solgel/project/README.md), [CDSE](../examples/cdse-sonochem/project/README.md), [AUPEP](../examples/aupep-peptide-au/project/README.md)).
3. Get your project code from Lilo and write your project README from the [template](templates/PROJECT_README.md).
4. Start your campaign workbook with your mentor ([SPREADSHEET.md](SPREADSHEET.md), [NEW_PROJECT.md](NEW_PROJECT.md)).

**One campaign = one living upload**, created once and added to after every batch, never deleted and rebuilt. Uploads stay private until you and Lilo publish them; there are no trial uploads (central NOMAD allows 10 unpublished uploads per person), so the build checks everything locally first. Claude Code can run every step for you.
