# Using NOMAD as a materials database

> **For:** students who want to find, analyze and reuse data, theirs and other people's. Read [START_HERE.md](START_HERE.md) first.
> The Python examples were tested on central NOMAD in December 2026; counts will grow. Public data need no login.

NOMAD is not only where our records live; it is a searchable database of millions of public entries. Every filter and plot below exists because someone recorded that field consistently, which is what our rules do for our own samples.

## Our own data first

In NOMAD, an upload is shown as a **project**: `https://nomad-lab.eu/projects/<upload ID>`. Ask Lilo to add you to the group's projects, then:
- open the project and find the **campaign entry** in its list of entries (its name starts with `PRG_<PROJECT>_CAMP_`). The **workflow graph is shown on that entry's page**, at `…/projects/<upload ID>/entries/<entry ID>`; it is not on the project's own page. It shows the study: chemicals → runs → samples → measurements → curves; click a box to open that entry. Example: the [silica campaign](https://nomad-lab.eu/projects/ulsP0I3gQvutNuHFzPZasA/entries/NfU5dHoPNAk6QzRcxD7tFo0iYuFi) (needs access);
- open a sample (e.g. `PRG_P3HT_RRa-01wt-150C_20230816`) to see its composition, what it was made from, the run that made it and its measurements; for spectroscopy, the sample's page also plots its own spectra from every read, labelled with how it was prepared;
- open a measurement entry: scattering and spectroscopy entries show a plot on their page, and their NeXus entry (NXcanSAS curve, NXoptical_spectroscopy spectra) opens in the H5Web viewer;
- the upload's `README.md` explains the project and the sample names.

## Finding data: the apps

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
                         "pagination": {"page_size": 100}}, token)["data"]       # every SAXS record you can see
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
4. **Scale up.** Because every project uses the same schema and lab-ID conventions, the same three steps work across all group projects. Examples: every blend film pressed above 200 °C, or every SAXS curve of a given matrix polymer. (Today, fields defined in a project schema are searchable within one upload; group-wide search on them needs the planned shared schema on a group Oasis.) You can then fit them together, map structure against composition, or train a model.

### Example E: machine learning and notebooks on NOMAD
- **AI Toolkit Notebooks** (Explore menu) are ready-made Jupyter tutorials that run analyses and machine learning directly on NOMAD data.
- **NORTH** (left menu) starts Jupyter and other tools next to your uploads, so you can analyze without downloading anything.
- Our NXcanSAS files and structured sample records are designed to be fed into such notebooks, for example composition → scattering-feature models across many campaigns.

---

## Sharing and publishing your own data
- **While working:** share your private upload with coauthors and reviewers so everyone works from the same records.
- **At publication:** with the PI, publish the upload and create a **dataset with a DOI**. An embargo is possible if needed. Cite the DOI in the paper's "Data availability" statement.
- **After publication:** your data appear in NOMAD's searches and apps for everyone. They can be found, downloaded, reanalyzed and cited.
