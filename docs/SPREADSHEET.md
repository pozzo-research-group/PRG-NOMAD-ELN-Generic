# From your spreadsheet to NOMAD

> **For:** students recording their own work. No coding: you fill in a workbook and run one command (or ask Claude Code to run it).
> **Examples:** [P3HT workbook](../examples/p3ht-sis-preview/workbook/P3HT_campaign.xlsx) (manual film series) and [SILICA workbook](../examples/silica-solgel/workbook/SILICA_campaign.xlsx) (robot campaign, 71 samples, 135 measurements). Open one next to this page.

## The idea

Keep **one workbook per campaign** and **add rows** as you work: a new run, its samples, their measurements. After each batch:

1. `build` checks the workbook and turns it into NOMAD entries, with IDs, links and the workflow graph.
2. Only what is new or changed is put in an **outgoing** folder.
3. `add` sends that folder to the campaign's upload in NOMAD (its "living upload").

Keep your instrument files and robot files in a `files/` folder next to the workbook, and your project README next to it as `README.md`.

```
my-campaign/
├── SILICA_campaign.xlsx      ← the workbook you keep adding to
├── README.md                 ← your project README (template: docs/templates/PROJECT_README.md)
└── files/                    ← instrument exports, robot notebooks and tables, as produced
```

## Start a workbook

```bash
python tools/prg_batch.py template SILICA my-campaign/SILICA_campaign.xlsx
```

This makes every sheet with the right column headers, including your project's design columns. Your mentor usually fills the `chemicals`, `instruments`, `protocols` and `steps` sheets once; you then mostly add `runs`, `samples` and `measurements`.

## The sheets

Empty cells are fine: leave a cell empty when a value is unknown or does not apply (never "n/a", "-" or 0). Rows starting with `#` are ignored.

| Sheet | One row per | Columns you need | Useful extras |
|---|---|---|---|
| **campaign** | setting | `project`, `campaign` (short descriptor), `title` | `goal`, `readme`, `files_folder`, `publication_doi` |
| **chemicals** | bottle or batch | `key` (your short name), `substance`, `supplier` | `product`, `lot`, `grade`, `date_received`, `storage`, `pubchem_name`, `density_g_per_mL`; `id` to reuse a registered `PRG_SUB_…` |
| **instruments** | instrument or robot | `key`, `name` | `time_zone` (e.g. `America/Los_Angeles`; needed to read file times), `robot` = yes, `facility` |
| **protocols** | procedure | `key`, `name`, `descriptor`, `version` | `description`, `reference` (DOI) |
| **steps** | step of a protocol | `protocol`, `step`, `action` | `duration_min`, `temperature_C`, `tool`, `comment` |
| **runs** | batch or session | `key`, `descriptor`, `date` | `protocol`, `mode` (manual/robotic/hybrid), `operator`, `instruments`, `materials` (e.g. the solvent), `files` (robot notebook, tables), `deviation`, `group`, `issue` |
| **samples** | sample, stock or intermediate | `run`, and `sample_label` unless your project makes it from the design columns | design columns, `kind`, `derived_from`, `holder`, `position`, amounts, aliases, `amount_source`, `issue`, `notes` |
| **measurements** | data file | `technique`, `instrument`, `file`, and `sample` (one sample) or `container` (a plate read) | `date` (if the file has none), `holder_position`, `sample_preparation`, `dilution_factor`, `excitation_wavelength_nm`, `extra_files` (raw data), `background`, `data_reduction`, `group`, `issue` |

**Samples, in more detail:**
- **Design columns** are your project's variables, with units in the header (e.g. `press_temperature_C`, `ctab_concentration_mg_per_mL`). The template has them all.
- **Amounts:** one column per ingredient, named `amount <chemical key or stock label> [unit]`, e.g. `amount TEOS [uL]`, `amount CTAB-aq-15mgmL [uL]`, `amount RRa-P3HT [mg]`. Units: `uL`, `mL`, `mg`, `g`, `mg/mL`, `M`, `mM`, `wt%`, `vol%`, `fraction`, `volume fraction`. Write `balance` for a solvent that makes up the rest.
- **`amount_source`:** `weighed`, `dispensed` (robot log), `measured`, `planned` (target, not measured) or `translated` (from old records).
- **Stocks** are samples with `kind` = `stock`, made in their own run; other samples use them by label in their amount columns.
- **Old names** go in columns named `alias <type>`, e.g. `alias robot uuid`, `alias lab label`, `alias plate and well`.
- **`derived_from`** names the sample this one was made from (e.g. a pressed film from its cast film).

**IDs** are made for you from the run date and the sample label (rules: [data rules](rules/README.md#identifiers)). For SILICA the label comes from the composition columns (`T0.83-N1.8-E37-C5-F6.9`). Never change a label once it has been uploaded.

**Groups:** runs and measurements with the same `group` (e.g. `Pressed 150 °C`) appear together in the workflow graph; measurements without a group are grouped by technique and instrument.

## Build and send

```bash
python tools/prg_batch.py build my-campaign/SILICA_campaign.xlsx
```

- If something is wrong, nothing is written and you get a list such as `samples row 12: "amount TEOZ [uL]": "TEOZ" is neither a chemical key nor a sample label`. Fix the rows and run it again.
- **The first time**, create the campaign's upload from the whole folder (the command prints the exact line):
  `python3 .claude/skills/nomad-upload/scripts/nomad_client.py upload my-campaign/upload --name "SILICA: <title>"`
  Write the upload ID it prints into your README.
- **After every later batch**, send only what changed (the command prints the folder):
  `python3 .claude/skills/nomad-upload/scripts/nomad_client.py add <upload_id> my-campaign/outgoing/<date-time>`
- Or ask Claude Code: *"Build my SILICA workbook and add the new batch to my upload."*

Then open the project in NOMAD (`nomad-lab.eu/projects/<upload ID>`), check that every entry is green, and open the campaign entry to see the graph.

## Good to know

- **UV-Vis and PL plate reads**: one row per read. Put the plate in `container` and give your samples `holder` (the same plate name) and `position` (well); the file's columns can then be the wells (A1, A2, …) or your sample labels. BioTek Gen5 exports are read with their date and plate type. Each read becomes one entry with a plot of all spectra and a standard NXoptical_spectroscopy file, and each sample's page also shows its own spectra, labelled with the read and its preparation.
- **SAXS/SANS files** are converted to the standard NXcanSAS format automatically, and each sample's page plots its curves.
- **Images** (TIFF, PNG) in a measurement row appear as thumbnails on the sample's page; the full files stay with the measurement. For several samples imaged in one session, use one row per sample for now. Xenocs XSACT `.dat` files are read with their header (date, wavelength, sample name); plain three-column files (q in 1/Å, I, error) need a `date`.
- **Deleting a row** does not delete the entry in NOMAD (the build tells you). Ask your mentor before removing anything from an upload.
- **Something the workbook cannot express?** Write it in `notes` or `issue`, and tell your mentor; the workbook grows with what students need.
