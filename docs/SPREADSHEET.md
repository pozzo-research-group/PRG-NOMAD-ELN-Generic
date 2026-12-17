# From your spreadsheet to NOMAD

> **For:** students. No coding: fill in a workbook, run one command (or ask Claude Code). Examples: [P3HT](../examples/p3ht-sis-preview/workbook/P3HT_campaign.xlsx) (manual), [SILICA](../examples/silica-solgel/workbook/SILICA_campaign.xlsx) (robotic).

Keep **one workbook per campaign** and add rows as you work. After each batch, `build` checks it and writes the new and changed entries to an outgoing folder; `add` sends that to the campaign's living upload.

```
my-campaign/
├── <CODE>_campaign.xlsx    ← the workbook
├── README.md               ← project README
└── files/                  ← instrument exports and robot files, as produced
```

Start one with `python tools/prg_batch.py template <CODE> my-campaign/<CODE>_campaign.xlsx`. Your mentor fills `chemicals`, `instruments`, `protocols` and `steps` once; you add `runs`, `samples` and `measurements`.

## The sheets

Leave unknown or not-applicable cells empty (never "n/a", "-" or 0). Rows starting with `#` are ignored.

| Sheet | One row per | Required columns | Useful extras |
|---|---|---|---|
| **campaign** | setting | `project`, `campaign`, `title` | `goal`, `readme`, `files_folder`, `publication_doi` |
| **chemicals** | bottle or batch | `key`, `substance`, `supplier` | `product`, `lot`, `grade`, `date_received`, `storage`, `pubchem_name`, `smiles`, `bigsmiles`, `sequence`, `sequence_type`, `sequence_modifications`, `density_g_per_mL`, `id` (reuse a `PRG_SUB_…`) |
| **instruments** | instrument or robot | `key`, `name` | `time_zone`, `robot`, `facility` |
| **protocols** | procedure | `key`, `name`, `descriptor`, `version` | `description`, `reference` |
| **steps** | protocol step | `protocol`, `step`, `action` | `duration_min`, `temperature_C`, `tool`, `comment` |
| **runs** | batch or session | `key`, `descriptor`, `date` | `protocol`, `mode`, `operator`, `instruments`, `materials`, `files`, `deviation`, `group`, `issue` |
| **samples** | sample, stock or intermediate | `run`, `sample_label` (unless the project makes it from design columns) | design columns, `kind`, `derived_from`, `holder`, `position`, amounts, aliases, `amount_source`, `issue`, `notes` |
| **measurements** | data file | `technique`, `instrument`, `file`, and `sample` or `container` (plate) | `date`, `holder_position`, `sample_preparation`, `dilution_factor`, `excitation_wavelength_nm`, `extra_files`, `background`, `data_reduction`, `group`, `issue` |

- **Amounts:** one column per ingredient, `amount <chemical key or stock label> [unit]`, e.g. `amount TEOS [uL]`. Units: `uL`, `mL`, `mg`, `g`, `mg/mL`, `M`, `mM`, `wt%`, `vol%`, `fraction`, `volume fraction`; `balance` for the solvent that makes up the rest. Say where amounts come from in `amount_source`.
- **Chemicals:** `substance` is the chemical's label in [`schema/substances.yaml`](../schema/substances.yaml) (`HAuCl4`, `CTAB`); a chemical new to the projects is added there (`tools/build_substance_registry.py`; the lab inventories are in the private repository `PRG-chemical-inventory`). The build warns about a synonym (`HAuCl4-trihydrate`) and refuses one in a design column.
- **Stocks** are samples with `kind` = `stock`, made in their own run, used by label in amount columns.
- **Old names** go in `alias <type>` columns (`alias robot uuid`, `alias plate and well`).
- **IDs** are made from run date and sample label. Never change a label once uploaded.
- **`group`** puts runs and measurements together in the workflow graph.
- **Design columns** are the project's variables. Head each with a parameter name from the group's terms ([`schema/parameters.yaml`](../schema/parameters.yaml)) and its unit: `mass concentration of CTAB [mg/mL]`, `volume fraction of TEOS`, `temperature (press) [degC]`, `treatment (sonication)` (yes/no). The build checks names and units. `total_volume_mL` is the sample's total volume. Any other unrecognized column is reported and ignored.

**By technique:**
- **Plate reads (UV-Vis, PL):** one row per read with the plate in `container`; samples carry `holder` (the plate) and `position` (well); file columns are wells or sample labels. BioTek Gen5 exports are read directly.
- **SAXS/SANS:** XSACT `.dat` files are read with their header; plain q, I, σ columns (q in 1/Å) need a `date`.
- **Images** (TIFF, PNG): one row per sample for now; thumbnails appear on the sample's page.

Standard files and per-sample plots are made automatically.

## Build and send

```bash
python tools/prg_batch.py build my-campaign/<CODE>_campaign.xlsx
```

- Problems are listed by sheet and row, and nothing is written until they are fixed.
- **First time:** `python3 .claude/skills/nomad-upload/scripts/nomad_client.py upload my-campaign/upload --name "<CODE>: <title>"`. Write the upload ID into your README.
- **Every later batch:** build with `--changes "what this batch adds or fixes"` (a new version of the upload, kept in `versions.yaml` next to the workbook), then `python3 .claude/skills/nomad-upload/scripts/nomad_client.py add <upload_id> my-campaign/outgoing/<date-time>` (the build prints the exact line).
- Then open `nomad-lab.eu/projects/<upload ID>`, check that every entry is green, and open the campaign entry for the graph.

Deleting a row does not delete its NOMAD entry; ask your mentor before removing anything. If the workbook cannot express something, write it in `notes` or `issue` and tell your mentor.
