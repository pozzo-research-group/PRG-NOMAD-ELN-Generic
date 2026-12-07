# Finding, plotting and analyzing our data in NOMAD

> **For:** students who want to look at, reuse or analyze data, in the browser or from Python. Read [START_HERE.md](START_HERE.md) first.
> Every plot on this page was made from data read back from NOMAD: from our three reference uploads, with the code shown. All code was tested against central NOMAD on 2026-12-07.

## How the data are connected

Every record is an **entry**. Entries point to each other, so from any sample you can reach its recipe, its chemicals, its measurements and their data files.

```mermaid
flowchart LR
  SUB[Substance<br/>PRG_SUB_…] --> RUN[Run<br/>PRG_…_RUN_…]
  RUN --> S[Sample<br/>PRG_CDSE_Cd0.1-Se0.1-…]
  S --> M[Measurement<br/>PRG_CDSE_UVVIS_r2-plate3_…]
  M --> NX[NeXus entry<br/>NXoptical_spectroscopy / NXcanSAS]
  M --> A[Analysis<br/>PRG_…_ANALYSIS_…]
  A -. derived values .-> S
  C[Campaign<br/>PRG_…_CAMP_…] -. workflow graph .-> RUN & M & A
```

| Entry | In the browser you see | From Python you get |
|---|---|---|
| Sample | its fields (composition, design values, derived results), components, aliases, and a **Plots** card with all data measured on it | its fields from a search; its plots from `data.figures` |
| Measurement | settings, linked samples, an overview plot (plate reads) | its fields, including `samples.N.lab_id` and `nexus_file` |
| NeXus entry | the data in the H5Web viewer | the `.nxs` file, read with `h5py` |
| Analysis | method, software, code reference, result files | its fields and files |
| Campaign | the workflow graph of the whole study | the list of its activities |

## In the browser

1. **Open the project:** `https://nomad-lab.eu/projects/<upload ID>`. You need access (ask Lilo). The project page lists every entry, with filters by entry type.
   <!-- screenshot: docs/images/using-nomad/nomad_project_entries.png — the CdSe project's entry list -->
2. **Open the campaign entry** (`PRG_<PROJECT>_CAMP_…`). Its page shows the **workflow graph**: chemicals → runs → samples → measurements → analyses. Click any box to open that entry. Example: [silica campaign](https://nomad-lab.eu/projects/ulsP0I3gQvutNuHFzPZasA/entries/NfU5dHoPNAk6QzRcxD7tFo0iYuFi).
   <!-- screenshot: docs/images/using-nomad/nomad_campaign_graph.png — workflow graph on the silica campaign entry -->
3. **Open a sample.** The **Plots** card shows everything measured on it, labelled with the measurement and how the sample was prepared. For this CdSe sample, NOMAD shows its UV-Vis and PL spectra ([open it](https://nomad-lab.eu/projects/1xHgeAkORv2n8KqLaOWyVg/entries/jGjMi6FSF4PBaYrXOCAf2OPJ7xby)). Below, the same two plots are read from the entry through the API ([example 1](#1-one-sample-everything-about-it)):

   ![The plots on a CdSe sample's page, read through the API](images/using-nomad/sample_page_figures.png)
   <!-- screenshot: docs/images/using-nomad/nomad_sample_page.png — the same sample's Plots card in NOMAD -->
4. **Open a measurement**, then its NeXus entry, linked as `nexus_file`. Plate reads show all wells in one plot. The NeXus entry opens the data in **H5Web**: zoom, pick single spectra, or show the whole plate as a map. Example: [a PL plate read](https://nomad-lab.eu/projects/1xHgeAkORv2n8KqLaOWyVg/entries/S-3_OFHFIRmFHlPzPGjrGJR8s-cq) and [its NeXus entry](https://nomad-lab.eu/projects/1xHgeAkORv2n8KqLaOWyVg/entries/iGHsp20A0_8uvgKcj94FBA9N3c9d).
   <!-- screenshot: docs/images/using-nomad/nomad_h5web.png — H5Web view of the NXoptical_spectroscopy entry -->
5. **Search across uploads:** *Explore* → **ELN** finds entries by lab ID, type or text; *Explore* → **NeXus** finds standard-format data. The upload's `README.md` explains each project and its sample names.

## From Python

Python reaches the same entries through NOMAD's API. Use it for plots that combine many samples, for statistics and for machine learning. You need `numpy`, `matplotlib` and `h5py`, plus your NOMAD token in `.env` (see [SPREADSHEET.md](SPREADSHEET.md)), loaded into the environment.

**A helper used by all examples** (standard library apart from `h5py`):

```python
import http.client, io, json, os, time, urllib.request
import h5py, numpy as np
import matplotlib.pyplot as plt

API = "https://nomad-lab.eu/prod/v1/api/v1"
TOKEN = os.environ["NOMAD_TOKEN"]          # from your .env file; never type it into a notebook

def fetch(url, body=None):
    """GET (or POST a JSON body); retries, because the server sometimes drops connections."""
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None,
                                 headers={"Authorization": f"Bearer {TOKEN}",
                                          "Content-Type": "application/json", "Accept": "application/json"})
    for attempt in range(4):
        try:
            return urllib.request.urlopen(req, timeout=300).read()
        except (OSError, http.client.HTTPException):
            if attempt == 3:
                raise
            time.sleep(10 * (attempt + 1))

def call(path, body=None):
    return json.loads(fetch(API + path, body))

def find(upload_id, entry_type):
    """All entries of one type in an upload, each as {field: value} (fields as in the schema)."""
    out, after = [], None
    while True:
        page = {"page_size": 500, **({"page_after_value": after} if after else {})}
        d = call("/entries/query", {"owner": "visible", "pagination": page,
                                    "query": {"upload_id": upload_id, "entry_type": entry_type}})
        for e in d["data"]:
            f = {"entry_id": e["entry_id"]}
            for q in e["search_quantities"]:
                for k, v in q.items():
                    if k.endswith("_value"):
                        f[q["path_archive"].removeprefix("data.")] = v
            out.append(f)
        after = d["pagination"].get("next_page_after_value")
        if not after:
            return out

def nexus(upload_id, path):
    """Open a NeXus (HDF5) file of the upload, e.g. a measurement's nexus_file."""
    return h5py.File(io.BytesIO(fetch(f"{API}/uploads/{upload_id}/raw/{path}")), "r")

P3HT, SILICA, CDSE = "SCae7mfrS02QjOTpa7FbWQ", "ulsP0I3gQvutNuHFzPZasA", "1xHgeAkORv2n8KqLaOWyVg"
```

`find()` returns each entry's fields with their schema names. Repeated parts are numbered (`samples.0.lab_id`, `aliases.1.value`). A blank field is simply absent, so read it with `.get()`.

### 1. One sample, everything about it

Find a sample by its lab ID, read its fields, and redraw the plots of its page (the figure in [step 3](#in-the-browser) above):

```python
lab_id = "PRG_CDSE_Cd0.1-Se0.1-OA0-OAm0.25-r2_20220504"
hit = call("/entries/query", {"owner": "visible", "query": {"results.eln.lab_ids": lab_id}})["data"][0]
sample = call(f"/entries/{hit['entry_id']}/archive/query",
              {"required": {"data": "*"}})["data"]["archive"]["data"]
print({k: sample.get(k) for k in ("cd_acetate_concentration", "oleylamine_concentration",
                                  "abs_peak_wavelength", "pl_peak_wavelength")})
# {'cd_acetate_concentration': 0.1, 'oleylamine_concentration': 0.25, 'abs_peak_wavelength': None, 'pl_peak_wavelength': 444.0}

fig, axs = plt.subplots(1, len(sample["figures"]), figsize=(10, 3.6))
for ax, f in zip(axs, sample["figures"]):            # the "Plots" card of the sample page
    for trace in f["figure"]["data"]:
        ax.plot(trace["x"], trace["y"], label=trace["name"].replace(" (", "\n("))
    ax.set(title=f["label"], xlabel=f["figure"]["layout"]["xaxis"]["title"]["text"])
    ax.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.2))
fig.suptitle(lab_id, y=1.04)
```

### 2. Choose samples by their fields, follow them to their data (P3HT)

Pick the pressed films by composition and press temperature, follow each one to its SAXS measurement and read the standard NXcanSAS curve:

```python
samples = {s["lab_id"]: s for s in find(P3HT, "P3HTFilmSample")}
fig, ax = plt.subplots(figsize=(5, 6))
for m in find(P3HT, "ScatteringCurveMeasurement"):
    s = samples[m["samples.0.lab_id"]]
    if m["technique"] == "SAXS" and s.get("press_temperature"):
        d = nexus(P3HT, m["nexus_file"])["sasentry01/sasdata01"]
        offset = 100 ** [1, 5, 10, 15].index(s["cp_weight_percent"])
        color = {110: "firebrick", 150: "orange", 250: "darkviolet"}[s["press_temperature"]]
        ax.loglog(d["Q"][()], d["I"][()] * offset, color=color, lw=1)
ax.set(xlabel="Q (1/Å)", ylabel="I(Q), shifted by wt%")
```

<img src="images/using-nomad/P3HT_fig10a_SAXS_by_temperature.png" alt="SAXS of RRa-P3HT blends by wt% and press temperature" width="420">

*Twelve curves, reproducing Fig. 10a of Scheiwiller et al., Soft Matter 2024.*

### 3. Find samples by an old name (SILICA)

Names from a paper, a robot or a lab label are kept as aliases. Here, samples 1–4 of the paper:

```python
silica = find(SILICA, "SilicaSolGelSample")
paper = {v: s["lab_id"] for s in silica for k, v in s.items()
         if k.endswith(".value") and str(v).startswith("Sample ")}
usaxs = {m["samples.0.lab_id"]: m["nexus_file"] for m in find(SILICA, "ScatteringCurveMeasurement")
         if m["technique"] == "USAXS"}
fig, axs = plt.subplots(1, 4, figsize=(13, 3))
for ax, n in zip(axs, range(1, 5)):
    lab = next(l for v, l in paper.items() if v.startswith(f"Sample {n} "))
    d = nexus(SILICA, usaxs[lab])["sasentry01/sasdata01"]
    ax.loglog(d["Q"][()], d["I"][()], "k.", ms=2)
    ax.set_title(lab, fontsize=7)
```

![USAXS of the paper's samples 1–4](images/using-nomad/SILICA_fig4_USAXS_samples1-4.png)

The same curves, each drawn at its sample's stored composition (all 68 samples; code in [`tools/reproduce_paper_figures.py`](../tools/reproduce_paper_figures.py)):

![USAXS curves placed at each sample's composition](images/using-nomad/SILICA_fig5_composition_scattering.png)

*Reproducing Figs. 4 and 5 of Pelkie et al., Digital Discovery 2025.*

### 4. Spectra of many samples, grouped by composition (CdSe)

Each plate read has one NXoptical_spectroscopy file: one spectrum per well, with the well's sample ID. Join the spectra to the samples' compositions, then average the replicates:

```python
cdse = {s["lab_id"]: s for s in find(CDSE, "CdSeSample")}
wl = np.arange(300, 701)                 # common axis: replicates were exported on different axes
uv = {}
for m in find(CDSE, "SpectroscopyMeasurement"):
    if m["technique"] != "UV-Vis absorbance":
        continue
    d = nexus(CDSE, m["nexus_file"])["entry/data"]
    axis = d["wavelength"][()]
    for sid, row in zip(d["sample_id"].asstr()[()], d["absorbance"][()]):
        s = cdse.get(sid)
        if s and s.get("sonicated") and s["oleic_acid_concentration"] == 0 and s["oleylamine_concentration"] == 0.25:
            uv.setdefault((s["cd_acetate_concentration"], s["se_concentration"]), []).append(np.interp(wl, axis, row))
fig, axs = plt.subplots(1, 5, figsize=(13, 3), sharey=True)
for ax, cd in zip(axs, [0, 0.025, 0.05, 0.075, 0.1]):
    for se, col in zip([0, 0.025, 0.05, 0.075, 0.1], ["k", "purple", "b", "orange", "r"]):
        rows = np.array(uv.get((cd, se), []))
        if len(rows):
            ax.plot(wl, rows.mean(0), col)
            ax.fill_between(wl, rows.mean(0) - rows.std(0), rows.mean(0) + rows.std(0), color=col, alpha=.2)
    ax.set(xlim=(350, 500), title=f"Cd {cd} M")
```

![UV-Vis by Cd and Se concentration](images/using-nomad/CDSE_fig2_UVVis_precursors.png)

The same pattern with the PL reads: technique `"photoluminescence"`, dataset `d["intensity"]`, Cd = Se = 0.1 M, grouped by ligands:

![PL by oleylamine and oleic acid concentration](images/using-nomad/CDSE_fig5_PL_ligands.png)

*Reproducing Figs. 2 and 5 of Politi et al., Digital Discovery 2023. The uploaded spectra are as exported (no blank subtracted), so they sit about 0.045 above the paper's.*

### 5. Results without downloading anything (CdSe)

Derived values, such as peak positions and sizes, are fields of each sample, so a search alone gives you what you need:

```python
rng = np.random.default_rng(0)
levels = [0, 0.125, 0.25, 0.375, 0.5]
pts = [(levels.index(s["oleylamine_concentration"]) + rng.uniform(-.35, .35),
        levels.index(s["oleic_acid_concentration"]) + rng.uniform(-.35, .35),
        s["pl_peak_wavelength"], s["pl_peak_intensity"])
       for s in cdse.values() if s.get("sonicated") and s.get("pl_peak_wavelength")]
x, y, c, size = np.array(pts).T
fig, ax = plt.subplots(figsize=(5, 4.5))
sc = ax.scatter(x, y, c=c, s=5 + size / 250, cmap="viridis")
ax.set(xticks=range(5), xticklabels=levels, yticks=range(5), yticklabels=levels,
       xlabel="Oleylamine [M]", ylabel="Oleic acid [M]")
fig.colorbar(sc, label="PL peak [nm]")
```

<img src="images/using-nomad/CDSE_fig6_PL_peaks.png" alt="PL peak position on the ligand grid" width="460">

*Reproducing Fig. 6 of Politi et al. (with markers for samples without a peak; full code in [`tools/reproduce_paper_figures.py`](../tools/reproduce_paper_figures.py)).*

### Good to know

- **`owner: "visible"`** includes uploads shared with you; `"user"` gives only your own; `"public"` gives only published data, and needs no token.
- **Downloads:** central NOMAD limits request rates. Download files one at a time, or a few in parallel, and keep a local copy when you repeat an analysis (the full script caches them).
- **Units:** numbers come in the unit defined in the schema. Check a field's unit on the entry page before combining fields.
- **Cross-upload search:** project fields (such as `press_temperature`) can be searched within one upload. Searching them across uploads needs the shared schema on a group Oasis (planned); until then, search each upload as above.
- **Without downloading:** **NORTH** (left menu in NOMAD) runs Jupyter on NOMAD's servers, next to your uploads. *Explore* → **AI Toolkit Notebooks** has machine-learning tutorials on NOMAD data.

## Sharing and publishing

- **While working:** share your private upload with coauthors (as coauthor) or readers (as reviewer, read-only).
- **At publication:** with Lilo, publish the upload and create a dataset DOI (an embargo is possible). Cite it under "Data availability". Published data appear in NOMAD's searches and apps for everyone.
