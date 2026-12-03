# Research data with NOMAD: a guide for PRG students

> **Who this is for:** new graduate and undergraduate researchers in the Pozzo Research Group.
> **What you will learn:**
> 1. what you (and others) gain when data are organized and shared;
> 2. the practices that make that possible, and why each one matters;
> 3. how to put your data into NOMAD;
> 4. how to use NOMAD as a materials database: finding, analyzing and combining your data with data from other people.
>
> **Worked example:** the P3HT/SIS heat-pressed film series (Scheiwiller, Mata & Pozzo, *Soft Matter* 2024), organized in NOMAD with the group's schema. Files and tools: [`examples/p3ht-sis-preview/`](../examples/p3ht-sis-preview/README.md).
> **Companion documents:** [DATA_RULES.md](DATA_RULES.md) (the 12 rules) · [ONTOLOGY.md](ONTOLOGY.md) (the data model) · [PLAN.md](PLAN.md) (the bigger picture).
> Numbers quoted from public NOMAD data were retrieved in December 2026 and will grow over time.

---

## 1. What organized, shared data does for you

Think of NOMAD as a **lab notebook that is also a searchable materials database**. Organizing data well during your PhD pays off in four ways.

### For you, now
- **Find anything in seconds.** "Which films did I press at 150 °C with more than 5 wt % P3HT, and where are their SAXS curves?" becomes a search, not an afternoon of opening folders.
- **Never lose the context.** Each curve stays connected to the sample, its recipe, the chemicals and lots, the instrument settings and the date.
- **Write papers faster.** Figures trace back to their data, and the "Data availability" statement is a DOI.

### For the group
- **Your data outlive your degree.** The next student can start from your 30 films and 20 scattering curves instead of re-making them.
- **Projects can be compared.** When every project uses the same structure (samples, runs, measurements, lab IDs), data from different students can be combined in one analysis. Examples: all SAXS of polymer blends in the group, or every film pressed above 200 °C.
- **Robots and people produce the same records**, so automated and manual campaigns can be analyzed together.

### For the community, and back to you
- **Others can build on your work, and cite it.** Published NOMAD datasets have DOIs. A modeler can fit your curves, and a machine-learning group can train on your composition–structure data.
- **You can build on others' work.** NOMAD already holds millions of public entries. Section 5 shows tested examples:
  - more than 40,000 perovskite solar cells;
  - thousands of calculations for a single oxide system;
  - databases for catalysis, metal-organic frameworks and polymerization reactions.

  You can analyze these in minutes and set your results in context.
- **Be first in your field.** At the time of writing there was **no public small-angle scattering (NXcanSAS) data** in NOMAD. Well-documented SAXS/SANS datasets from our group would be among the first, and the most reusable.

> **The key idea:** data are only reusable, by others and by future you, if they are **findable** (IDs, searchable fields), **understandable** (recipes, units, instrument settings), **connected** (sample → process → measurement) and in **standard formats**. These are the FAIR principles: Findable, Accessible, Interoperable, Reusable. The practices below are how we meet them with minimal extra effort.

---

## 2. Best practices, and why they matter

Each practice below lists what to do, why it matters, and how the tools make it easy. They correspond to the rules in [DATA_RULES.md](DATA_RULES.md).

| # | Practice | Why it matters | How the tools help |
|---|---|---|---|
| 1 | **Get a unique ID for every sample (and container) before you make it**, in the form `PRG_<PROJECT>_<descriptor>_<YYYYMMDD>`, e.g. `PRG_P3HT_RRa-01wt-150C_20230816`. Never reuse or renumber. | Each part tells you something at a glance: the group, the project, what the sample is (the descriptor encodes its composition or processing, never a batch counter), and when it was made. Because the ID never changes, anyone (and any software) can connect the sample with every measurement and analysis of it, across years and projects. Your own labels are still welcome; NOMAD keeps them as **aliases**. | IDs are minted from the design table; labels can be printed. |
| 1b | **Name every source material and record where it came from**: `PRG_SUB_<substance>_<supplier>-<product>_<lot>` (e.g. `PRG_SUB_RRa-P3HT_RiekeMetals-4007`), plus supplier, product, lot, date received, storage and certificates. For materials made in the lab, link the run that made them. | A sample is only as well defined as its ingredients. Different lots of the same polymer can differ in molecular weight, dispersity or purity. Recording the exact source lets you, and others, explain differences between batches and reproduce your work. | Substance entries link to every sample made from them; PubChem fills chemical identifiers automatically. |
| 2 | **Plan in a design table**: one row per sample, one column per variable, units in the column name, blank when a value does not apply or is unknown. | The design table becomes the samples in NOMAD automatically. Units in headers make numbers unambiguous. Blanks (never 0 or "n/a") keep searches and statistics honest: a "0 °C" would show up in every temperature plot. | A per-project template; NOMAD creates one sample entry per row. |
| 3 | **Record the process as it happens**: protocol and version, operator, date, each step, and any deviation. | Recipes are what make results reproducible and comparable. Small deviations often explain surprising results months later. | Robots log steps automatically; forms timestamp manual steps; protocol templates pre-fill defaults. |
| 4 | **Record what you actually weighed and dispensed**, not only target fractions, and say whether a number is planned or measured. Prepared stock solutions are samples too, made from registered substances. | Real amounts allow error propagation and let NOMAD compute compositions and elements, which then become searchable. A planned volume and a dispensed volume are different facts. | Each ingredient of a sample records its mass or volume and where that number came from; robots log volumes. |
| 5 | **Make each processing stage its own sample, derived from the previous one** (e.g. cast film → pressed film). | Provenance becomes a clear chain that NOMAD can draw and that analyses can follow ("all films derived from this stock"). | `derived_from` links, filled by templates or scripts. |
| 6 | **Put the lab ID into the instrument** (sample-name field, header or file name). | The ID in the file is what lets the data link itself to the right sample, with no manual matching. | Instrument parsers read it and attach the file to the sample. |
| 7 | **Keep instrument files as produced, and add the community standard format.** For reduced SAXS/SANS this is **NeXus NXcanSAS**. | Raw files preserve everything. Standard formats can be opened by any tool (NOMAD, SasView, DAWN, Mantid) and by anyone, now and in ten years. | Converters ([`tools/prg_eln/nxcansas.py`](../tools/prg_eln/nxcansas.py)) run automatically. |
| 8 | **Link everything**: sample → substances, run → samples, measurement → sample, campaign → all of them. | Links turn files into a database: you can ask "what made this curve?" and "what was measured on this sample?" | The build tools write the links; NOMAD draws the workflow graph. |
| 9 | **Use the group's shared schema** (data model) and add only your project's design variables. | When everyone uses the same entry types and fields, data from all projects are searchable and comparable together. | One core schema and toolkit for all projects; [NEW_PROJECT.md](NEW_PROJECT.md) shows how a project plugs in. |
| 10 | **Upload as you go**: after each run, measurement session or beamtime. | Data are organized while you still remember the details, and coauthors see results immediately. | One command (section 4). |
| 11 | **Share early, publish with the paper.** | Collaborators work from the same records. Published data with a DOI earn citations and replace "available on request". | NOMAD sharing, datasets and DOIs. |
| 12 | **Write down open questions and conflicts** instead of silently choosing one value. | Transparency is part of data quality; a documented uncertainty is useful information. | Issue notes and step deviations in the ELN. |
| 13 | **Introduce your project in its README**: overview, goals, approach, design space and the legend of your sample names. Keep it current. | Someone opening your data in NOMAD (a new student, a reviewer, you in three years) needs the context before the numbers make sense. | A template ([PROJECT_README.md](templates/PROJECT_README.md)); the build puts it at the top of every upload and links it from the campaign. |

---

## 3. The worked example: a film series in NOMAD

The P3HT/SIS study varied the loading of regio-random P3HT (1–15 wt %) in an SIS elastomer and the press temperature (as cast, 110, 150, 250 °C), then measured nanostructure by SAXS and USAXS. In NOMAD the study is organized as:

| Entries | What they hold |
|---|---|
| **3 substances** | `PRG_SUB_RRa-P3HT_RiekeMetals-4007` (supplier, product, Mn, dispersity, supplier GPC/NMR, provenance note); `PRG_SUB_PS-PI-PS_Aldrich`; `PRG_SUB_chloroform_FisherChemical` (identifiers filled automatically from PubChem) |
| **3 instruments, 1 protocol** | Xeuss 3.0, heated press, hot plate; "Heat-pressed blend film, radial 3-press v1.0" |
| **30 samples** | 16 films and 1 SIS control, e.g. `PRG_P3HT_RRa-01wt-150C_20230816` (composition, design values, aliases), plus 13 intermediate cast films, e.g. `PRG_P3HT_RRa-01wt-150C-castfilm_20230816` |
| **4 synthesis runs** | Solution casting; radial 3-press at 110, 150 and 250 °C |
| **20 measurements + 20 NXcanSAS data entries** | Every SAXS/USAXS curve, linked to its sample and stored in the standard format |
| **1 campaign** | The study's goal, the paper's DOI (details filled automatically from CrossRef), and the workflow graph |

The campaign's **workflow graph** shows the whole study at a glance:
- **Top level:** substances feed the casting run.
- **One group per condition:** As cast, Pressed 110 °C, Pressed 150 °C and Pressed 250 °C. Each group contains its press run and measurements, takes the cast films in, and ends in the scattering curves.

Open any film, for example `PRG_P3HT_RRa-01wt-150C_20230816` (1 wt % RRa-P3HT, pressed at 150 °C), and NOMAD shows:
- its composition;
- the cast film it came from;
- the press run that made it;
- the SAXS and USAXS curves measured on it, each one click away from the I(q) plot.

---

## 4. Putting your data into NOMAD

### 4.1 One-time setup
1. Create an account at [nomad-lab.eu](https://nomad-lab.eu/) (or on the group's NOMAD Oasis once it is available; ask Lilo).
2. Create a **personal access token** with the scopes `uploads:read`, `uploads:write`, `entries:read` and `users:read`.
3. In your copy of this repository, copy `.env.example` to `.env` and paste the token after `NOMAD_TOKEN=`. **Keep the token private:** `.env` is never committed, and the token is never pasted into chats or notebooks.

### 4.2 How a project folder is organized

```
my-project/
├── README.md                            ← the project introduction: overview, goals, sample-name legend
├── schema/prg_eln.archive.yaml          ← the group's data model (shared core)
├── schema/prg_<project>.archive.yaml    ← your project's design variables
├── inventory/substances/PRG_SUB_… ← source materials with provenance
├── inventory/instruments/ …             ← instruments used
├── protocols/ …                         ← versioned procedures
├── samplesets/ …                        ← design table + sample set
├── samples/PRG_<PROJECT>_<descriptor>_<date>.archive.yaml ← one file per sample
├── runs/ …                              ← one file per synthesis run
├── measurements/ …                      ← one record per measurement
├── instrument_data/ …                   ← instrument files + standard formats (.nxs)
└── campaign/ …                          ← the study, its graph and DOI
```

You rarely write these files by hand: templates, robot logs and scripts generate them with the group toolkit ([`tools/prg_eln/`](../tools/prg_eln/)). Two complete examples: a manual project ([P3HT](../examples/p3ht-sis-preview/tools/build_upload.py)) and a robotic one ([SILICA](../examples/silica-solgel/tools/build_upload.py)). To set up your own project, follow [NEW_PROJECT.md](NEW_PROJECT.md).

### 4.3 Uploading

With **Claude Code** opened in this repository, ask, for example:

> "Upload `my-project/` to NOMAD and tell me if anything failed."

The `nomad-upload` skill:
1. checks the server;
2. confirms your login;
3. validates the files;
4. uploads them as a new **private** project;
5. reports every entry's processing status.

The same steps from a terminal:

```bash
python3 .claude/skills/nomad-upload/scripts/nomad_client.py whoami
python3 .claude/skills/nomad-upload/scripts/nomad_client.py upload my-project --name "My project – batch 3"
```

A good result reads like the example's: *84/84 entries processed successfully*. Uploads stay private until the PI decides to publish.

---

## 5. Using NOMAD as a materials database: step-by-step examples

NOMAD organizes its data into **apps**, which you reach from the *Explore* menu. On central NOMAD these include:
- **Entries** (everything), **Calculations** (simulations) and **ELN** (lab records);
- **NeXus** (standard-format experimental data);
- **Solar Cells**, the **Perovskite Solar Cell Database** and **Halide Perovskite Ions**;
- **Catalysis**, **Metal-Organic Frameworks**, **Polymerization Reactions** and **Alexandria** (computed materials);
- **AI Toolkit Notebooks** (Jupyter tutorials for machine learning on NOMAD data).

Every app has filters and plots in the browser. The same searches can also be run from Python through NOMAD's API, which is how you analyze large datasets. The Python examples below were tested on central NOMAD. Public data need no login.

**A small helper used in all examples** (standard library only):

```python
import json, urllib.request

API = "https://nomad-lab.eu/prod/v1/api/v1"

def nomad_query(body, token=None):
    """POST a query to NOMAD's /entries/query endpoint and return the JSON response."""
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(f"{API}/entries/query", data=json.dumps(body).encode(), headers=headers)
    return json.loads(urllib.request.urlopen(req, timeout=240).read())
```

### Example A: explore 40,000+ perovskite solar cells in the browser
1. Open NOMAD → *Explore* → **The Perovskite Solar Cell Database** (or **Solar Cells**).
2. Use the filters, for example absorber composition, hole-transport layer or deposition method.
3. Look at the built-in plots of efficiency against other properties. Click a point to open the device entry: its full layer stack, fabrication details and the publication it came from.
4. **Lesson for your own work:** every filter you use exists because someone recorded that field consistently. Our schema does the same for our samples.

### Example B: the same database, analyzed in Python
**Question:** how does the choice of hole-transport layer relate to reported efficiency?

**Step 1: ask the server for statistics** (no download needed).
```python
SC = "results.properties.optoelectronic.solar_cell"
r = nomad_query({
    "owner": "public",
    "query": {"sections": "nomad.datamodel.results.SolarCell"},
    "pagination": {"page_size": 0},
    "aggregations": {
        "htl": {"terms": {"quantity": f"{SC}.hole_transport_layer", "size": 5}},
        "eff": {"histogram": {"quantity": f"{SC}.efficiency", "interval": 5}},
    },
})
print(r["pagination"]["total"])  # 43108 solar-cell entries (Dec 2026)
print([(b["value"], b["count"]) for b in r["aggregations"]["htl"]["terms"]["data"]])
# [('Spiro-MeOTAD', 21736), ('PEDOT:PSS', 7270), ('none', 2626), ('PTAA', 2310), ('NiO-c', 1966)]
```

**Step 2: download only the fields you need, page by page.**
```python
rows, after = [], None
while len(rows) < 1000:                          # remove the limit to fetch all ~42,000
    body = {
        "owner": "public",
        "query": {"sections": "nomad.datamodel.results.SolarCell", f"{SC}.efficiency:gt": 0.1},
        "pagination": {"page_size": 500, **({"page_after_value": after} if after else {})},
        "required": {"include": ["entry_id", f"{SC}.efficiency", f"{SC}.open_circuit_voltage",
                                 f"{SC}.fill_factor", f"{SC}.hole_transport_layer",
                                 "results.material.chemical_formula_reduced"]},
    }
    r = nomad_query(body)
    rows += r["data"]
    after = r["pagination"].get("next_page_after_value")
    if not after:
        break
```

**Step 3: analyze** (with pandas, or plain Python as below).
```python
import statistics
by_htl = {}
for d in rows:
    sc = d["results"]["properties"]["optoelectronic"]["solar_cell"]
    for htl in sc.get("hole_transport_layer") or ["?"]:
        by_htl.setdefault(htl, []).append(sc["efficiency"])
for htl, effs in sorted(by_htl.items(), key=lambda kv: -len(kv[1]))[:4]:
    print(htl, len(effs), round(statistics.median(effs), 1))
# first 1000 devices: Spiro-MeOTAD 482 13.6 | PEDOT:PSS 183 10.7 | none 69 7.2 | PTAA 47 16.4
```

**Step 4: interpret with care.** These are reported values from many labs and years. Look at distributions, sample sizes and the linked publications before drawing conclusions. That is exactly the kind of context our own records preserve.

### Example C: thousands of calculations for one materials system
**Question:** what has been computed for titanium oxides, and what band gaps were obtained for TiO₂?

```python
r = nomad_query({
    "owner": "public",
    "query": {"results.material.elements:all": ["Ti", "O"], "results.material.n_elements": 2},
    "pagination": {"page_size": 0},
    "aggregations": {"formula": {"terms": {"quantity": "results.material.chemical_formula_reduced", "size": 6}}},
})
print(r["pagination"]["total"])   # 4525 Ti–O calculations
# formulas: O2Ti 1766, OTi 642, O11Ti6 218, OTi2 214, ...

r = nomad_query({
    "owner": "public",
    "query": {"results.material.chemical_formula_reduced": "O2Ti",
              "quantities:all": ["results.properties.electronic.band_structure_electronic.band_gap"]},
    "pagination": {"page_size": 20},
})
J_PER_EV = 1.602176634e-19                   # NOMAD stores energies in SI units (joules)
for d in r["data"]:
    res = d["results"]
    gaps = [g["value"] / J_PER_EV
            for b in res["properties"]["electronic"]["band_structure_electronic"]
            for g in b.get("band_gap", []) if g.get("value") is not None]
    print(res["material"]["symmetry"]["space_group_symbol"],
          res["method"]["simulation"]["program_name"], [round(x, 2) for x in gaps])
# P4_2/mnm FHI-aims [3.56] ... (rutile, 12 entries, 3.55–3.61 eV)
```

**How to use this:** compare your optical or structural measurements with computed values, choose structures for SAXS/WAXS modelling, or pick a model system before synthesizing anything.

### Example D: your group's own data, across samples and projects
**Question:** collect every SAXS curve of films pressed at 150 °C and compare them.

1. **Find samples** by lab ID, method or your own fields. For private data, include your token: `owner: "user"`.
   ```python
   token = "<from .env, never typed into a notebook>"   # e.g. via the repo's nomad_client.load_env()
   sample = nomad_query({"owner": "user", "query": {"results.eln.lab_ids": "PRG_P3HT_RRa-01wt-150C_20230816"}}, token)["data"][0]
   saxs   = nomad_query({"owner": "user", "query": {"results.eln.methods": "SAXS"},
                         "pagination": {"page_size": 100}}, token)["data"]       # 16 in the example
   ```
2. **Filter on a field from our schema**, here press temperature = 150 °C. Every entry lists its searchable fields, so read the field's ID from one sample, then search with it.
   ```python
   fields = sample["search_quantities"]
   field_id = next(f["id"] for f in fields if f["path_archive"] == "data.press_temperature")
   films_150 = nomad_query({"owner": "user", "query": {"search_quantities": {
       "id": field_id, "float_value": 150}}}, token)["data"]
   # -> the five films pressed at 150 °C (four RRa-P3HT loadings and the SIS control)
   ```
3. **Download the standard-format curves** and analyze them in Python or SasView.
   ```python
   import io, h5py
   path = "instrument_data/saxs/150C/Overnight_Run_0_vd_00312-00313_mergedselectrange.nxs"
   req = urllib.request.Request(f"{API}/uploads/{sample['upload_id']}/raw/{path}",
                                headers={"Authorization": f"Bearer {token}"})
   with h5py.File(io.BytesIO(urllib.request.urlopen(req).read())) as f:
       q, I = f["sasentry01/sasdata01/Q"][()], f["sasentry01/sasdata01/I"][()]   # 777 points, Q in 1/Å
   ```
4. **Scale up.** Because every project uses the same schema and lab-ID conventions, the same three steps work across all group projects. Examples: every blend film pressed above 200 °C, or every SAXS curve of a given matrix polymer. You can then fit them together, map structure against composition, or train a model.

### Example E: machine learning and notebooks on NOMAD
- **AI Toolkit Notebooks** (Explore menu) are ready-made Jupyter tutorials that run analyses and machine learning directly on NOMAD data.
- **NORTH** (left menu) starts Jupyter and other tools next to your uploads, so you can analyze without downloading anything.
- Our NXcanSAS files and structured sample records are designed to be fed into such notebooks, for example composition → scattering-feature models across many campaigns.

---

## 6. Sharing and publishing
- **While working:** share your private upload with coauthors and reviewers so everyone works from the same records.
- **At publication:** with the PI, publish the upload and create a **dataset with a DOI**. An embargo is possible if needed. Cite the DOI in the paper's "Data availability" statement.
- **After publication:** your data appear in NOMAD's searches and apps for everyone. They can be found, downloaded, reanalyzed and cited.

---

## 7. Checklists

**First week**
- [ ] NOMAD account and personal access token; `.env` set up (never committed).
- [ ] Read this guide and [DATA_RULES.md](DATA_RULES.md).
- [ ] Opened the worked example; followed one film from substances to its SAXS curve.
- [ ] Ran Examples B and C from section 5 to get a feel for the API.
- [ ] Got your project code for lab IDs (`PRG_<PROJECT>_…`) from Lilo.

**Every batch**
- [ ] Source materials registered (ID, supplier, lot, date received).
- [ ] Protocol (with version) chosen; design table filled: units in headers, blanks where not applicable or unknown.
- [ ] IDs issued and labels printed before synthesis.
- [ ] Steps and deviations recorded during the run; weighed amounts recorded.
- [ ] Lab ID in the instrument's sample-name field; files kept as produced; standard format created.
- [ ] Uploaded at the end of the session; processing report clean.

**Before submitting a paper**
- [ ] Every figure traces back in NOMAD to samples, recipe and raw data.
- [ ] Open questions documented.
- [ ] Upload published and dataset DOI created with the PI; DOI cited in the paper.

---

## 8. Glossary

| Term | Meaning |
|---|---|
| **NOMAD** | FAIRmat's open platform for materials-science data; our system of record. |
| **NOMAD Oasis** | A NOMAD server run by a group or institution. |
| **App** | A NOMAD search page specialized for a kind of data (e.g. Solar Cells, NeXus, ELN). |
| **Upload / project** | A container of files and entries; private until published. |
| **Entry** | One record (sample, run, measurement…) created from a file in an upload. |
| **Schema** | The definition of entry types and fields; the group's core is `schema/prg_eln.archive.yaml`, and each project adds a small `prg_<project>.archive.yaml`. |
| **Lab ID / alias** | The permanent ID of a sample (`PRG_P3HT_RRa-01wt-150C_20230816`) / any other name for it. |
| **Reference** | A link from one entry to another (measurement → sample). |
| **Workflow graph** | NOMAD's drawing of inputs → steps → outputs for a run or a whole study. |
| **NeXus / NXcanSAS** | Standard HDF5 formats; NXcanSAS is the one for reduced small-angle scattering. |
| **API** | The web interface used from Python to query and download NOMAD data. |
| **Aggregation** | Statistics computed by the server (counts, histograms) without downloading the data. |
| **FAIR** | Findable, Accessible, Interoperable, Reusable. |

---

## 9. Where to find things in this repository

| You want… | Look at |
|---|---|
| The rules on one page | [docs/DATA_RULES.md](DATA_RULES.md) |
| The full worked example | [examples/p3ht-sis-preview/](../examples/p3ht-sis-preview/README.md) |
| How to upload | [.claude/skills/nomad-upload/SKILL.md](../.claude/skills/nomad-upload/SKILL.md) |
| The data model | [docs/ONTOLOGY.md](ONTOLOGY.md) |
| The bigger picture and roadmap | [docs/PLAN.md](PLAN.md) |
| Current status | [docs/STATUS.md](STATUS.md) |

Questions, or ideas to make this easier? Tell Lilo. The system exists to save you time and to make your work last.
