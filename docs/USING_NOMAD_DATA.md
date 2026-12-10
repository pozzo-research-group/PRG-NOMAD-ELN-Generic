# Using NOMAD data: in the browser and from Python

> **For:** students who want to look at, search and analyze the group's data. Read [START_HERE.md](START_HERE.md) first.
> All examples use the group's three reference uploads (P3HT, SILICA, CDSE). The code and its outputs were tested against central NOMAD on 2026-12-07.

## 1. Set up (once)

| What | Why | How |
|---|---|---|
| **NOMAD account** | to sign in and to get a token | sign up at [nomad-lab.eu](https://nomad-lab.eu/) |
| **Access to the uploads** | they are private | ask Lilo to add you to the NOMAD group *Pozzo Research Group*: it can read every group upload |
| **Python 3.10 or newer** with five packages | to run the examples | `pip install numpy pandas matplotlib h5py jupyter` (or the same with `conda install`) |
| **This repository** | for the helper `tools/nomad_data.py` | `git clone https://github.com/LiloUW/PRG-NOMAD-ELN-Generic` (ask Lilo for access). Outside the repository, copy `tools/nomad_data.py` next to your notebook. |
| **A NOMAD access token** | so Python can read private uploads as you | in NOMAD, create a personal access token from your user menu (top right) with read scopes (`entries:read`, `uploads:read`) |
| **A `.env` file** | keeps the token out of your code | copy `.env.example` to `.env` in the repository root and fill in `NOMAD_TOKEN=…`. `.env` is git-ignored: never commit, share or paste the token. |

**Check that it works** (from the repository root):

```bash
python -c "import sys; sys.path.insert(0, 'tools'); from nomad_data import whoami; print(whoami())"
```

It should print your name.

| Problem | Cause |
|---|---|
| `No NOMAD_TOKEN` | `.env` is missing, or you are not in the repository |
| `HTTP Error 401` | token expired or mistyped: create a new one |
| empty results | you have no access to that upload yet |
| `HTTP Error 429`, dropped connections | the server limits request rates; the helper retries, so wait or download fewer files at once |

## 2. How the data are connected

Every record is an **entry**, and entries point to each other:

```mermaid
flowchart LR
  SUB[Chemical or stock] --> RUN[Run]
  RUN --> S[Sample]
  S --> M[Measurement]
  M --> NX[Data file in a standard format<br/>NXcanSAS, NXoptical_spectroscopy]
  M --> A[Analysis]
  A -. derived values .-> S
  C[Campaign] -. workflow graph .-> RUN & M & A
```

A sample's **fields** and **parameters** hold what is known about it: composition, processing, derived results such as peak positions. Parameters are named the same way in every project (e.g. *molar concentration of HAuCl4*, *peak wavelength of photoluminescence*; terms in [`schema/parameters.yaml`](../schema/parameters.yaml)). The **files** of its measurements hold the curves and spectra.

## 3. In the browser

1. **Open the project:** `https://nomad-lab.eu/projects/<upload ID>` shows every entry, with filters by entry type. Upload IDs are in [STATUS](dev/STATUS.md#uploads-on-central-nomad-private-unpublished).
   <img src="images/using-nomad/nomad_project_entries.png" width="700" alt="Entries tab of the CdSe project">
2. **Open the campaign entry** (`PRG_<PROJECT>_CAMP_…`). Its page shows the **workflow graph**; click a box to open that entry. Example: [silica campaign](https://nomad-lab.eu/projects/ulsP0I3gQvutNuHFzPZasA/entries/NfU5dHoPNAk6QzRcxD7tFo0iYuFi).
   <img src="images/using-nomad/nomad_campaign_graph.png" width="640" alt="Workflow graph on the silica campaign entry: chemicals into synthesis, then USAXS and SAXS curves">
3. **Open a sample:** its fields, its ingredients, and a **Plots** card with all data measured on it. Example: [a CdSe sample](https://nomad-lab.eu/projects/1xHgeAkORv2n8KqLaOWyVg/entries/jGjMi6FSF4PBaYrXOCAf2OPJ7xby).
   <img src="images/using-nomad/nomad_sample_fields.png" width="420" alt="Fields of a CdSe sample"> <img src="images/using-nomad/nomad_sample_page.png" width="420" alt="Plots card of the same sample: its UV-Vis spectrum">
4. **Open a measurement**, then its data file (`nexus_file`): NOMAD opens it in the **H5Web** viewer, where you can zoom, pick single spectra, or show a whole plate as a map. The Files tab opens it too (`instrument_data/plate_reads/…`). Example: [a plate read's data file](https://nomad-lab.eu/projects/1xHgeAkORv2n8KqLaOWyVg/entries/iGHsp20A0_8uvgKcj94FBA9N3c9d).
   <img src="images/using-nomad/nomad_h5web.png" width="700" alt="A PL plate read opened in H5Web from the Files tab: heatmap of all 96 spectra">
5. **Search:** *Explore* → **ELN** finds entries by lab ID, type or text across all uploads you can see. Fields of uploads on the shared schema upload filter across projects there; a parameter's name and value are filtered separately, so to ask for *pH above 7*, use `search(params=…)` (section 4). Older projects' own fields (such as `press_temperature`) filter only within one upload.

## 4. From Python

The helper [`tools/nomad_data.py`](../tools/nomad_data.py) gives six functions:

| Function | Returns |
|---|---|
| `find(upload_id, entry_type)` | every entry of one type as a dict of its fields, e.g. `find(UPLOADS["P3HT"], "P3HTFilmSample")` |
| `search(entry_type=…, field=value, …)` | the same, from all group uploads at once, e.g. `search(kind="stock")` (stock solutions of every project) |
| `search(params={name: condition})` | entries whose parameters match by name and value, e.g. `search(params={"pH": (">", 7)})`; names from [`schema/parameters.yaml`](../schema/parameters.yaml), units converted: `(">=", 50, "umol/L")` |
| `items(fields, "components", "name")` | the values of a repeated part, e.g. a sample's ingredients |
| `nexus(upload_id, path)` | a data file (e.g. a measurement's `nexus_file`), opened with `h5py` |
| `entry(entry_id)` | everything on one entry's page, including its plots |
| `call(path, body)` | any other API request |

Field names are those of the schema (`total_volume`, or `press_temperature` in an older project); `parameters(fields)` gives a result's parameters as `{name: (value, unit)}`. Repeated parts are numbered (`samples.0.lab_id`). A blank field is absent, so read it with `.get()`. Start every script or notebook from the repository root with:

```python
import sys; sys.path.insert(0, "tools")
from nomad_data import find, search, parameters, items, nexus, entry, call, UPLOADS
```

### 4.1 Plot scattering profiles of two samples

Find the two samples' scattering measurements and plot each curve from its standard file. Each silica sample was measured by USAXS at the APS and by lab SAXS on the Xeuss.

```python
import matplotlib.pyplot as plt

upload = UPLOADS["SILICA"]
wanted = ["PRG_SILICA_T0.83-N1.8-E37-C5-F6.9_20250329", "PRG_SILICA_T3.5-N5.5-E21-C7.5-F0.46_20250329"]

fig, axs = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
for m in find(upload, "ScatteringCurveMeasurement"):
    sample = m["samples.0.lab_id"]
    if sample in wanted:
        curve = nexus(upload, m["nexus_file"])["sasentry01/sasdata01"]
        color = {"USAXS": "tab:blue", "SAXS": "tab:orange"}[m["technique"]]
        axs[wanted.index(sample)].loglog(curve["Q"][()], curve["I"][()], ".", ms=2, color=color,
                                         label=f'{m["technique"]} ({m["instruments.0.lab_id"]})')
for ax, sample in zip(axs, wanted):
    ax.set(title=sample, xlabel="q (1/Å)", ylabel="I (arbitrary units)")
    ax.legend()
```

![USAXS and lab SAXS profiles of two silica samples](images/using-nomad/silica_usaxs_saxs.png)

*Left: size oscillations of near-monodisperse particles. Right: the low-q upturn of aggregates and a pore-ordering peak near 0.17 Å⁻¹. Both instruments report arbitrary units, so the two curves differ by a scale factor.*

### 4.2 Answer questions from the sample records

Many questions need no data files at all: the sample fields are enough. `pandas` turns them into a table.

**What is in an upload?** The server counts entries for you, without downloading them:

```python
d = call("/entries/query", {"owner": "visible", "query": {"upload_id": UPLOADS["CDSE"]},
                            "pagination": {"page_size": 0},
                            "aggregations": {"types": {"terms": {"quantity": "entry_type", "size": 20}}}})
for b in d["aggregations"]["types"]["terms"]["data"]:
    print(b["count"], b["value"])
```
```text
2520 CdSeSample
57 Optical_spectroscopy Experiment
57 SpectroscopyMeasurement
38 CanSAS Experiment
38 ScatteringCurveMeasurement
32 PRGSynthesisRun
21 PRGAnalysis
…
```

**Which samples were processed at the same temperature?**

```python
import pandas as pd
films = pd.DataFrame(find(UPLOADS["P3HT"], "P3HTFilmSample"))
print(films.groupby("press_temperature", dropna=False).size())
print(films[films.press_temperature == 150][["lab_id", "conjugated_polymer", "cp_weight_percent"]].to_string(index=False))
```
```text
press_temperature
110.0     4
150.0     5
250.0     4
NaN      17
                            lab_id conjugated_polymer  cp_weight_percent
PRG_P3HT_SIS-control-150C_20230816               none                0.0
   PRG_P3HT_RRa-01wt-150C_20230816           RRa-P3HT                1.0
   PRG_P3HT_RRa-05wt-150C_20230816           RRa-P3HT                5.0
   PRG_P3HT_RRa-10wt-150C_20230816           RRa-P3HT               10.0
   PRG_P3HT_RRa-15wt-150C_20230816           RRa-P3HT               15.0
```

`NaN`: the 17 films that were not pressed (cast films and intermediates).

**Which samples use the same chemical or stock?** Each sample lists its ingredients by lab ID, so you can trace a bottle or a stock solution to every sample made from it:

```python
uses = {}
for s in find(UPLOADS["CDSE"], "CdSeSample"):
    for name in items(s, "components", "name"):
        uses.setdefault(name, []).append(s["lab_id"])
for name, samples in sorted(uses.items()):
    print(len(samples), name)
print(uses["PRG_CDSE_Se-TOP-1M-r2_20220504"][:3])      # every sample made with one stock
```
```text
1000 PRG_CDSE_Cd-TOP-0.5M-r1_20210802
500 PRG_CDSE_Cd-TOP-0.5M-r2_20220504
500 PRG_CDSE_Cd-TOP-0.5M-r3_20220526
1000 PRG_CDSE_Se-TOP-1M-r1_20210802
500 PRG_CDSE_Se-TOP-1M-r2_20220504
500 PRG_CDSE_Se-TOP-1M-r3_20220526
2520 PRG_SUB_1-octadecene_SigmaAldrich
20 PRG_SUB_cadmium-acetate_SigmaAldrich
2010 PRG_SUB_oleic-acid_SigmaAldrich
2018 PRG_SUB_oleylamine_SigmaAldrich
20 PRG_SUB_selenium_SigmaAldrich
['PRG_CDSE_Cd0.025-Se0.075-OA0.5-OAm0.5-r2_20220504', 'PRG_CDSE_Cd0.075-Se0.075-OA0.125-OAm0.125-r2_20220504', 'PRG_CDSE_Cd0.05-Se0.025-OA0.375-OAm0-r2_20220504']
```

Replicate 1 counts each stock twice because its precursor mixtures were measured and are samples of their own.

**How does an outcome depend on a design variable?**

```python
cdse = pd.DataFrame(find(UPLOADS["CDSE"], "CdSeSample"))
made = cdse[cdse.sonicated.eq(True) & cdse.replicate.isin([1, 2, 3])]
print(made.groupby("oleylamine_concentration").agg(
    samples=("lab_id", "count"), with_pl_peak=("pl_peak_wavelength", "count"),
    mean_pl_peak_nm=("pl_peak_wavelength", "mean"), mean_stokes_shift_nm=("stokes_shift", "mean")).round(1).to_string())
```
```text
oleylamine_concentration  samples  with_pl_peak  mean_pl_peak_nm  mean_stokes_shift_nm
0.000                         375           240            607.7                 149.3
0.125                         375           240            484.6                  74.2
0.250                         375           240            487.5                  70.9
0.375                         375           239            511.8                  82.5
0.500                         375           240            513.6                  73.9
```

**Everything about one sample:** `entry(entry_id)` returns all of its fields, ingredients, aliases, issues and plots, as shown on its page.

### 4.3 A multi-data analysis, written with an AI assistant

Larger analyses combine sample fields, data files and statistics. An AI coding assistant such as Claude Code, run in this repository, can write them from a plain description. Name the upload, the entry types and the fields you need, and describe each panel. This prompt produced the code and figure below:

> Using `tools/nomad_data.py` in this repository, analyze the CdSe upload (`UPLOADS["CDSE"]`). Load all `CdSeSample` entries into a pandas DataFrame and keep the sonicated samples of replicates 1–3. Group them by the four concentrations and compute, per composition: the mean and standard deviation of `abs_peak_wavelength` across replicates, the number of replicates with a peak, and the means of `pl_peak_wavelength` and `pl_peak_intensity`. Then read the photoluminescence spectra from the `nexus_file` of each `SpectroscopyMeasurement` (one spectrum per `sample_id`) and interpolate them onto 370–700 nm. Make a three-panel figure: (a) first absorption peak against PL peak for compositions with a peak in at least two replicates, coloured by oleylamine concentration, with a y = x line; (b) a histogram of the replicate standard deviation of the absorption peak; (c) the replicate-averaged PL spectra of the four compositions with the highest mean PL intensity. Label all axes with units.

```python
import numpy as np, pandas as pd
import matplotlib.pyplot as plt

upload = UPLOADS["CDSE"]
conc = ["cd_acetate_concentration", "se_concentration", "oleic_acid_concentration", "oleylamine_concentration"]

# sample fields: one row per sample, then one row per composition (mean and spread over replicates)
samples = pd.DataFrame(find(upload, "CdSeSample"))
made = samples[samples.sonicated.eq(True) & samples.replicate.isin([1, 2, 3])]
per_comp = made.groupby(conc).agg(
    abs_nm=("abs_peak_wavelength", "mean"), abs_sd=("abs_peak_wavelength", "std"),
    n_abs=("abs_peak_wavelength", "count"), pl_nm=("pl_peak_wavelength", "mean"),
    pl_int=("pl_peak_intensity", "mean")).reset_index()

# PL spectra from the plate reads' data files, keyed by sample ID
wl = np.arange(370, 701)
spectra = {}
for m in find(upload, "SpectroscopyMeasurement"):
    if m["technique"] == "photoluminescence":
        d = nexus(upload, m["nexus_file"])["entry/data"]
        for sid, row in zip(d["sample_id"].asstr()[()], d["intensity"][()]):
            spectra[sid] = np.interp(wl, d["wavelength"][()], row)

fig, axs = plt.subplots(1, 3, figsize=(15, 4.3))
both = per_comp[(per_comp.n_abs >= 2) & per_comp.pl_nm.notna()]
sc = axs[0].scatter(both.abs_nm, both.pl_nm, c=both.oleylamine_concentration, cmap="viridis", s=25)
axs[0].plot([380, 460], [380, 460], "k--", lw=0.8)
axs[0].set(xlabel="First absorption peak (nm)", ylabel="PL peak (nm)", title="Absorption vs emission")
fig.colorbar(sc, ax=axs[0], label="Oleylamine (M)")
axs[1].hist(per_comp.abs_sd.dropna(), bins=np.arange(0, 32, 2), color="steelblue")
axs[1].set(xlabel="Std. dev. of peak position across replicates (nm)", ylabel="Compositions",
           title="Replicate spread")
for _, c in per_comp.nlargest(4, "pl_int").iterrows():
    mask = np.logical_and.reduce([made[k] == c[k] for k in conc])
    rows = [spectra[s] for s in made[mask].lab_id if s in spectra]
    axs[2].plot(wl, np.mean(rows, 0), label=f"Cd {c.iloc[0]:g}, Se {c.iloc[1]:g}, OA {c.iloc[2]:g}, OAm {c.iloc[3]:g} M")
axs[2].set(xlabel="Wavelength (nm)", ylabel="PL intensity (a.u.)", title="Brightest compositions")
axs[2].legend(fontsize=7)
fig.tight_layout()
```

![Absorption vs emission, replicate spread, and the brightest PL spectra of the CdSe screen](images/using-nomad/cdse_multi_analysis.png)

*218 compositions have an absorption peak in at least two replicates. Most reproduce within 2 nm; a tail of compositions differs by 10–28 nm between replicates. The brightest band-edge emission comes from compositions without oleic acid and with little oleylamine.*

Check what an assistant writes before you trust the figure. Does it filter the samples you meant? Are the units right? Do the counts make sense?

### 4.4 Good to know

- **`owner`:** `"visible"` (the default of `find`) includes uploads shared with you and all published data; `"shared"` (the default of `search`) only uploads that are yours or shared with you or your groups; `"user"` gives only your own; `"public"` gives only published data, and needs no token.
- **Downloads:** files are fetched one at a time. When you repeat an analysis, save them locally instead of downloading again.
- **Units:** numbers come in the unit defined in the schema. Check a field's unit on the entry page before combining fields.
- **Across uploads:** `search` finds entries by field values in all uploads shared with you or your groups (`uploads=[…]` limits it), because it queries a field's path. NOMAD's own field keys, used by its filters, name the schema they come from: they agree across uploads that use the shared schema upload, and differ for older uploads that carry their own copy.
- **In NOMAD itself:** **NORTH** (left menu) runs Jupyter on NOMAD's servers; *Explore* → **AI Toolkit Notebooks** has machine-learning tutorials.

## 5. Sharing and publishing

- **While working:** share your private upload with the group *Pozzo Research Group* as reviewers (read-only; the upload tool does this when `NOMAD_GROUP` is set in `.env`) and add the people who edit it as coauthors.
- **At publication:** with Lilo, publish the upload and create a dataset DOI (an embargo is possible). Cite it under "Data availability". Published data appear in NOMAD's searches for everyone.
