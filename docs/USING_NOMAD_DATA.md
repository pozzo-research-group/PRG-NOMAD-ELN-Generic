# Finding and reusing data in NOMAD

> **For:** students who want to find, analyze and share data. Read [START_HERE.md](START_HERE.md) first.

## Our own data

An upload appears as a **project**: `https://nomad-lab.eu/projects/<upload ID>` (ask Lilo for access).

- **Campaign entry** (`PRG_<PROJECT>_CAMP_…`): its page shows the **workflow graph** (chemicals → runs → samples → measurements → analyses); click a box to open that entry. Example: [silica campaign](https://nomad-lab.eu/projects/ulsP0I3gQvutNuHFzPZasA/entries/NfU5dHoPNAk6QzRcxD7tFo0iYuFi).
- **Sample entry**: its composition, origin, measurements, and plots of its own curves, spectra and images.
- **Measurement entry**: an overview plot; its NeXus entry opens in the H5Web viewer.
- The upload's `README.md` explains the project and the sample names.

## Searching

*Explore* opens NOMAD's apps: **Entries**, **ELN**, **NeXus**, **Calculations**, and topic databases (solar cells, catalysis, MOFs, polymerization, and others). Each has filters and plots. Every filter works only because someone recorded that field consistently, which is why our rules exist.

From Python, query the API (public data need no login; for private data use your token from `.env`, never typed into a notebook):

```python
import json, urllib.request
API = "https://nomad-lab.eu/prod/v1/api/v1"

def nomad_query(body, token=None):
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(f"{API}/entries/query", data=json.dumps(body).encode(), headers=headers)
    return json.loads(urllib.request.urlopen(req, timeout=240).read())

# our samples and measurements
sample = nomad_query({"owner": "user", "query": {"results.eln.lab_ids": "PRG_P3HT_RRa-01wt-150C_20230816"}}, token)["data"][0]
saxs = nomad_query({"owner": "user", "query": {"results.eln.methods": "SAXS"}, "pagination": {"page_size": 100}}, token)["data"]

# filter on a project field (e.g. press_temperature = 150): read its search ID from one entry
field_id = next(f["id"] for f in sample["search_quantities"] if f["path_archive"] == "data.press_temperature")
films_150 = nomad_query({"owner": "user", "query": {"search_quantities": {"id": field_id, "float_value": 150}}}, token)["data"]
```

Download a file with `GET {API}/uploads/<upload_id>/raw/<path>` and read NeXus files with `h5py` (NXcanSAS: `sasentry01/sasdata01/Q` and `I`).

Fields from a project schema are searchable within one upload; group-wide search on them needs the shared schema on a group Oasis (planned). **NORTH** (left menu) runs Jupyter next to your uploads; **AI Toolkit Notebooks** (Explore) are tutorials for machine learning on NOMAD data.

## Sharing and publishing

- **While working:** share the private upload with coauthors.
- **At publication:** with Lilo, publish the upload and create a dataset DOI (embargo possible); cite it under "Data availability".
