"""Reproduce key figures of the reference papers from data read back from NOMAD.

A validation check for the uploads: everything comes from the NOMAD API (searchable entry
fields and the standard-format NeXus files in the uploads), nothing from local files. If a figure
matches the published one, the samples, their fields, the sample-measurement links and the
standard files are all working.

    python tools/reproduce_paper_figures.py <out-dir> [--only P3HT|SILICA|CDSE|AUPEP]

Credentials: .env (as for the upload client). Needs numpy, matplotlib, h5py. Downloads are cached in
<out-dir>/cache; delete it to re-read from NOMAD.
"""
import argparse
import fnmatch
import http.client
import io
import json
import re
import sys
import time
import urllib.error
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import h5py
import matplotlib
import numpy as np
import yaml

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '.claude/skills/nomad-upload/scripts'))
import nomad_client as nc  # noqa: E402

UPLOADS = {'P3HT': 'SCae7mfrS02QjOTpa7FbWQ', 'SILICA': 'ulsP0I3gQvutNuHFzPZasA', 'CDSE': '1xHgeAkORv2n8KqLaOWyVg',
           'AUPEP': '16CgxmDVSsCFqUTAlCRpAQ'}


# ------------------------------------------------------------------ NOMAD access
class Nomad:
    def __init__(self, cache):
        self.cache = Path(cache)
        nc.load_env()
        self.token = nc.get_token()

    def entries(self, upload, entry_type):
        """All entries of a type, each as {'mainfile', 'entry_id', 'f': {archive path: value}}."""
        out, after = [], None
        while True:
            body = {'owner': 'user', 'query': {'upload_id': upload, 'entry_type': entry_type},
                    'pagination': {'page_size': 500, **({'page_after_value': after} if after else {})}}
            _, d = nc.request('POST', '/entries/query', self.token, data=json.dumps(body).encode(),
                              headers={'Content-Type': 'application/json'}, idempotent=True)
            for e in d['data']:
                f = {}
                for s in e.get('search_quantities', []):
                    for k, v in s.items():
                        if k.endswith('_value'):
                            f[s['path_archive'].removeprefix('data.')] = v
                out.append({'mainfile': e['mainfile'], 'entry_id': e['entry_id'], 'f': f})
            after = (d.get('pagination') or {}).get('next_page_after_value')
            if not after:
                return out

    def samples(self, upload, old_type, legacy):
        """Samples (not stocks) by lab ID, as fields. Converted uploads (rule G10) hold plain PRGSample entries with
        parameters; `legacy` maps each field this script reads to (parameter name or pattern, or a list of them,
        conversion[, default]), so the same figures are drawn before and after a conversion or renaming."""
        out = {}
        for e in self.entries(upload, old_type) + self.entries(upload, 'PRGSample'):
            f = e['f']
            if f.get('kind') == 'stock':
                continue
            p = parameters(f)
            if p:
                for field, (pattern, conv, *default) in legacy.items():
                    if field in f:          # not converted yet: the old field is there
                        continue
                    pats = [pattern] if isinstance(pattern, str) else pattern
                    hit = [(n, v) for n, v in p.items() if any(fnmatch.fnmatchcase(n, x) for x in pats)]
                    if hit:
                        f[field] = conv(*hit[0])
                    elif default:
                        f[field] = default[0]
            out[f['lab_id']] = f
        return out

    def raw(self, upload, path):
        """Download one raw file, cached under the output folder; backs off on 429 and 5xx."""
        cached = self.cache / upload / path
        if cached.exists():
            return cached.read_bytes()
        req = urllib.request.Request(f'{nc.base_url()}/uploads/{upload}/raw/{urllib.request.quote(path)}',
                                     headers={'Authorization': f'Bearer {self.token}'})
        for attempt in range(12):     # central NOMAD's rate limit can last minutes: back off up to ~13 min in all
            try:
                with urllib.request.urlopen(req, timeout=300) as r:
                    data = r.read()
                break
            except urllib.error.HTTPError as e:
                if e.code not in (429, 500, 502, 503, 504) or attempt == 11:
                    raise
                time.sleep(max(float(e.headers.get('Retry-After') or 0), 10 * (attempt + 1)))
            except (ConnectionError, TimeoutError, urllib.error.URLError, http.client.HTTPException):
                if attempt == 11:
                    raise
                time.sleep(5 * (attempt + 1))
        cached.parent.mkdir(parents=True, exist_ok=True)
        cached.write_bytes(data)
        return data

    def nexus(self, upload, paths):
        """Download NeXus files (2 at a time, to stay under the server's rate limit); {path: h5py.File}."""
        with ThreadPoolExecutor(2) as ex:
            blobs = dict(zip(paths, ex.map(lambda p: self.raw(upload, p), paths)))
        return {p: h5py.File(io.BytesIO(b), 'r') for p, b in blobs.items()}


def curve(h5):
    d = h5['sasentry01/sasdata01']
    q, i = d['Q'][()], d['I'][()]
    ok = (q > 0) & (i > 0)
    return q[ok], i[ok]


def save(fig, out, name, report):
    p = out / f'{name}.png'
    fig.savefig(p, dpi=130, bbox_inches='tight')
    plt.close(fig)
    report.append(f'  wrote {p.name}')


def parameters(f):
    """{parameter name: value or text} from an entry's fields (parameters.<i>.name, .value, .text_value)."""
    out, i = {}, 0
    while f'parameters.{i}.name' in f:
        v = f.get(f'parameters.{i}.value')
        out[f[f'parameters.{i}.name']] = v if v is not None else f.get(f'parameters.{i}.text_value')
        i += 1
    return out


VALUE = lambda n, v: v   # noqa: E731
# Peptides of the chemical registry (subjects since version 5; before: 'peptide-<name>')
PEPTIDES = [k for k, e in (yaml.safe_load((Path(__file__).resolve().parents[1] / 'schema/substances.yaml').read_text()) or {}).items()
            if e.get('sequence_type') == 'peptide']
PEPTIDE_CONC = ['molar concentration of peptide-*'] + [f'molar concentration of {k}' for k in PEPTIDES]
# Fields read below -> parameters of converted uploads (schema/parameters.yaml); '?' spans the version 5 renaming
# of subjects to chemical labels ('cadmium-acetate' -> 'cadmium acetate')
LEGACY = {
    'P3HT': {'press_temperature': ('temperature (press)', VALUE),
             'cp_weight_percent': ('mass fraction of RRa-P3HT', lambda n, v: v * 100),
             'conjugated_polymer': ('role of RRa-P3HT', lambda n, v: 'RRa-P3HT', 'none')},
    'SILICA': {'teos_volume_fraction': ('volume fraction of TEOS', VALUE),
               'ethanol_volume_fraction': ('volume fraction of ethanol', VALUE),
               'ctab_concentration': ('mass concentration of CTAB', VALUE),
               'f127_concentration': ('mass concentration of Pluronic?F127', VALUE)},
    'CDSE': {'cd_acetate_concentration': ('molar concentration of cadmium?acetate', VALUE),
             'se_concentration': ('molar concentration of selenium', VALUE),
             'oleic_acid_concentration': ('molar concentration of oleic?acid', VALUE),
             'oleylamine_concentration': ('molar concentration of oleylamine', VALUE),
             'sonicated': ('treatment (sonication)', lambda n, v: v == 'yes'),
             'replicate': ('replicate number', lambda n, v: int(v)),
             'abs_peak_wavelength': ('peak wavelength of absorbance (first excitonic peak)', VALUE),
             'abs_mean_300_340nm': ('absorbance (mean 300-340 nm)', VALUE),
             'pl_peak_wavelength': ('peak wavelength of photoluminescence (excitation 325 nm)', VALUE),
             'pl_peak_intensity': ('peak intensity of photoluminescence (diluted 1:100)', VALUE)},
    'AUPEP': {'peptide_concentration': (PEPTIDE_CONC, VALUE),
              'peptide': (PEPTIDE_CONC, lambda n, v: n.split(' of ', 1)[1].removeprefix('peptide-')),
              'haucl4_concentration': (['molar concentration of HAuCl4-trihydrate', 'molar concentration of HAuCl4'], VALUE),
              'hepes_concentration': ('molar concentration of HEPES', VALUE),
              'guinier_rg': ('radius of gyration', VALUE)},
}


# ------------------------------------------------------------------ P3HT (Scheiwiller 2024, Fig. 10a)
def p3ht(nm, out, report):
    up = UPLOADS['P3HT']
    samples = nm.samples(up, 'P3HTFilmSample', LEGACY['P3HT'])
    saxs = [m['f'] for m in nm.entries(up, 'ScatteringCurveMeasurement') if m['f'].get('technique') == 'SAXS']
    report.append(f'P3HT: {len(samples)} samples, {len(saxs)} SAXS measurements')
    pick = {}
    for m in saxs:
        s = samples.get(m.get('samples.0.lab_id'))
        if not s or s.get('press_temperature') is None:
            continue
        cp = s.get('conjugated_polymer')
        if cp not in (None, 'RRa-P3HT'):
            continue
        wt = float(s.get('cp_weight_percent') or 0.0)
        pick[(wt, float(s['press_temperature']))] = m['nexus_file']
    files = nm.nexus(up, sorted(set(pick.values())))
    colors = {110.0: '#b2182b', 150.0: '#f0a30a', 250.0: '#9b30d9'}
    wts = sorted({w for w, _ in pick})
    fig, ax = plt.subplots(figsize=(5.2, 6.5))
    peaks = []
    for k, wt in enumerate(wts):
        for t, col in colors.items():
            if (wt, t) not in pick:
                continue
            q, i = curve(files[pick[(wt, t)]])
            ax.loglog(q, i * 100 ** k, color=col, lw=1.2, label=f'{t:.0f} °C' if k == 0 else None)
            win = (q > 0.012) & (q < 0.025)
            if win.any():
                peaks.append((wt, t, float(q[win][np.argmax(i[win] * q[win] ** 2)])))
        ax.text(1.6, float(np.interp(1.0, q, i)) * 100 ** k * 2, f'{wt:g} wt%', fontsize=8)
    ax.set(xlabel='Q (Å$^{-1}$)', ylabel='I(Q) arbitrary units', xlim=(3e-3, 10),
           title='RRa-P3HT / PS-PI-PS blends from NOMAD\n(cf. Scheiwiller 2024, Fig. 10a)')
    ax.legend(frameon=False)
    save(fig, out, 'P3HT_fig10a_SAXS_by_temperature', report)
    report.append(f'  curves plotted: {len(pick)} (wt% {wts}; temperatures {sorted(colors)})')
    report.append('  peak near 0.018 1/Å (max of q²I, 0.012–0.025): '
                  + ', '.join(f'{w:g}%/{t:.0f}°C {q:.4f}' for w, t, q in sorted(peaks)))


# ------------------------------------------------------------------ SILICA (Pelkie 2025, Figs. 4 and 5)
def silica(nm, out, report):
    up = UPLOADS['SILICA']
    samples = nm.samples(up, 'SilicaSolGelSample', LEGACY['SILICA'])
    usaxs = [m['f'] for m in nm.entries(up, 'ScatteringCurveMeasurement') if m['f'].get('technique') == 'USAXS']
    report.append(f'SILICA: {len(samples)} samples, {len(usaxs)} USAXS measurements')
    by_sample = {m.get('samples.0.lab_id'): m['nexus_file'] for m in usaxs if m.get('nexus_file')}
    files = nm.nexus(up, sorted(set(by_sample.values())))
    paper_no = {}
    for lid, s in samples.items():
        for k, v in s.items():
            if k.startswith('aliases.') and k.endswith('.value') and isinstance(v, str):
                mm = re.match(r'Sample (\d+) in', v)
                if mm:
                    paper_no[int(mm.group(1))] = lid
    # Fig. 4: USAXS of paper samples 1-4
    fig, axs = plt.subplots(1, 4, figsize=(13, 3))
    for ax, n in zip(axs, range(1, 5)):
        lid = paper_no.get(n)
        if lid in by_sample:
            q, i = curve(files[by_sample[lid]])
            ax.loglog(q, i, 'k.', ms=2)
        ax.set(title=f'Sample {n}\n{samples[lid]["sample_label"] if lid else "not found"}', xlabel='Q (Å$^{-1}$)',
               ylabel='I (arb.)')
        ax.title.set_fontsize(8)
    fig.suptitle('USAXS of paper samples 1–4 from NOMAD (cf. Pelkie 2025, Fig. 4 top)', y=1.08)
    save(fig, out, 'SILICA_fig4_USAXS_samples1-4', report)
    report.append(f'  paper samples found by alias: {sorted(paper_no)}')

    # Fig. 5: each USAXS curve drawn at its sample's composition
    fig, axs = plt.subplots(1, 2, figsize=(12, 5.5))
    plotted = 0
    for ax, (xk, yk, xl, yl, sx, sy) in zip(axs, [
            ('teos_volume_fraction', 'ethanol_volume_fraction', 'TEOS vol. frac.', 'Ethanol vol. frac.', 0.0016, 0.012),
            ('ctab_concentration', 'f127_concentration', 'CTAB concentration [mg/mL]', 'Pluronic F127 concentration [mg/mL]', 0.45, 1.6)]):
        xs, ys = [], []
        for lid, path in by_sample.items():
            s = samples.get(lid)
            if not s or s.get(xk) is None or s.get(yk) is None:
                continue
            q, i = curve(files[path])
            lq, li = np.log10(q), np.log10(i)
            u = (lq - lq.min()) / (lq.max() - lq.min())
            v = (li - li.min()) / (li.max() - li.min())
            ax.plot(s[xk] + (u - 0.5) * sx, s[yk] + (v - 0.5) * sy, lw=0.6, color='0.25')
            xs.append(s[xk]); ys.append(s[yk])
            plotted += ax is axs[0]
        ax.set(xlabel=xl, ylabel=yl)
        ax.margins(0.08)
    fig.suptitle('USAXS curves placed at each sample\'s composition, from NOMAD (cf. Pelkie 2025, Fig. 5)')
    save(fig, out, 'SILICA_fig5_composition_scattering', report)
    report.append(f'  curves placed by composition: {plotted}')


# ------------------------------------------------------------------ CDSE (Politi 2023, Figs. 2, 4, 5, 6)
def cdse(nm, out, report):
    up = UPLOADS['CDSE']
    samples = nm.samples(up, 'CdSeSample', LEGACY['CDSE'])
    reads = [m['f'] for m in nm.entries(up, 'SpectroscopyMeasurement')]
    report.append(f'CDSE: {len(samples)} samples, {len(reads)} plate reads')
    files = nm.nexus(up, sorted({m['nexus_file'] for m in reads if m.get('nexus_file')}))
    spectra = {'UV-Vis absorbance': {}, 'photoluminescence': {}}
    for m in reads:
        h = files.get(m.get('nexus_file'))
        if h is None or m.get('technique') not in spectra:
            continue
        d = h['entry/data']
        sig = d[d.attrs['signal']][()]
        wl = d['wavelength'][()]
        for row, sid in zip(sig, d['sample_id'].asstr()[()]):
            s = samples.get(sid)
            if s and s.get('sonicated') and s.get('replicate') in (1, 2, 3) and '-sx' not in sid:
                spectra[m['technique']][sid] = (wl, row)
    report.append(f'  sonicated factorial samples with spectra: UV-Vis {len(spectra["UV-Vis absorbance"])}, '
                  f'PL {len(spectra["photoluminescence"])} (expected 1875 each)')
    levels_m = [0.0, 0.025, 0.05, 0.075, 0.1]
    levels_l = [0.0, 0.125, 0.25, 0.375, 0.5]
    colors = ['black', 'purple', 'blue', 'orange', 'red']

    def key(s):
        return tuple(round(float(s[k]), 4) for k in ('cd_acetate_concentration', 'se_concentration',
                                                    'oleic_acid_concentration', 'oleylamine_concentration'))

    groups = {t: defaultdict(list) for t in spectra}
    for t, sp in spectra.items():
        for sid, (wl, row) in sp.items():
            groups[t][key(samples[sid])].append((wl, row))

    def panel_grid(tech, fixed, vary_panel, vary_color, xlim, ylim, ylabel, title, name, legend_fmt):
        fig, axs = plt.subplots(1, 5, figsize=(13, 3.2), sharey=True)
        n = 0
        for ax, pv in zip(axs, vary_panel[1]):
            for col, cv in zip(colors, vary_color[1]):
                k = dict(fixed); k[vary_panel[0]] = pv; k[vary_color[0]] = cv
                reps = groups[tech].get(tuple(k[x] for x in ('cd', 'se', 'oa', 'oam')), [])
                if not reps:
                    continue
                wl = reps[0][0]
                arr = np.array([np.interp(wl, w, r) for w, r in reps])
                mu, sd = np.nanmean(arr, 0), np.nanstd(arr, 0)
                ax.plot(wl, mu, color=col, lw=1.3, label=legend_fmt.format(cv))
                ax.fill_between(wl, mu - sd, mu + sd, color=col, alpha=0.2, lw=0)
                n += len(reps)
            ax.set(xlim=xlim, xlabel='Wavelength [nm]', title=f'{vary_panel[0].upper()} {pv:g} M')
            ax.title.set_fontsize(8)
        axs[0].set(ylim=ylim, ylabel=ylabel)
        axs[-1].legend(fontsize=7, frameon=False)
        fig.suptitle(title, y=1.04)
        save(fig, out, name, report)
        report.append(f'  {name}: {n} spectra averaged')

    panel_grid('UV-Vis absorbance', {'oa': 0.0, 'oam': 0.25}, ('cd', levels_m), ('se', levels_m), (350, 500),
               (-0.05, 0.25), 'Extinction', 'UV-Vis by Cd (panels) and Se (colors), OA 0 M, OAm 0.25 M, mean ± sd of '
               'replicates, from NOMAD (cf. Politi 2023, Fig. 2)', 'CDSE_fig2_UVVis_precursors', '{:g} M Se')
    panel_grid('photoluminescence', {'cd': 0.1, 'se': 0.1}, ('oam', levels_l), ('oa', levels_l), (370, 700),
               (0, 50000), 'Emission', 'PL by OAm (panels) and OA (colors), Cd = Se = 0.1 M, mean ± sd of replicates, '
               'from NOMAD (cf. Politi 2023, Fig. 5)', 'CDSE_fig5_PL_ligands', '{:g} M OA')

    # Figs. 4 and 6: derived peak fields on the samples, on composition grids with jitter
    rng = np.random.default_rng(0)
    fact = [s for sid, s in samples.items() if s.get('sonicated') and s.get('replicate') in (1, 2, 3) and '-sx' not in sid]

    def scatter(ax, xk, yk, levels, wk, ik, vmin, vmax, isize):
        found = 0
        for s in fact:
            x = levels.index(round(float(s[xk]), 4)) + rng.uniform(-0.35, 0.35)
            y = levels_y[yk].index(round(float(s[yk]), 4)) + rng.uniform(-0.35, 0.35)
            if s.get(wk) is None:
                ax.scatter(x, y, marker='s', s=6, color='0.6')
            else:
                sc = ax.scatter(x, y, c=[s[wk]], cmap='viridis', vmin=vmin, vmax=vmax,
                                s=8 + isize * float(s.get(ik) or 0), edgecolors='none')
                found += 1
        ax.set_xticks(range(5), [f'{v:.3f}' for v in levels]); ax.set_yticks(range(5), [f'{v:.3f}' for v in levels_y[yk]])
        for g in np.arange(-0.5, 5, 1):
            ax.axvline(g, color='0.85', lw=0.5); ax.axhline(g, color='0.85', lw=0.5)
        return sc, found

    levels_y = {'se_concentration': levels_m, 'oleic_acid_concentration': levels_l}
    fig, axs = plt.subplots(2, 1, figsize=(6, 10))
    sc, f1 = scatter(axs[0], 'cd_acetate_concentration', 'se_concentration', levels_m, 'abs_peak_wavelength',
                     'abs_mean_300_340nm', 380, 440, 40)
    axs[0].set(xlabel='Cadmium Acetate [M]', ylabel='Selenium [M]', title='UV-Vis first peak position')
    sc, _ = scatter(axs[1], 'oleylamine_concentration', 'oleic_acid_concentration', levels_l, 'abs_peak_wavelength',
                    'abs_mean_300_340nm', 380, 440, 40)
    axs[1].set(xlabel='Oleylamine [M]', ylabel='Oleic Acid [M]')
    fig.colorbar(sc, ax=axs, label='Peak position [nm]', shrink=0.5)
    fig.suptitle('Colour: sample field abs_peak_wavelength; size: abs_mean_300_340nm, from NOMAD\n'
                 '(cf. Politi 2023, Fig. 4; grey squares: no peak)', fontsize=10)
    save(fig, out, 'CDSE_fig4_UVVis_peaks', report)
    fig, ax = plt.subplots(figsize=(6, 5))
    sc, f2 = scatter(ax, 'oleylamine_concentration', 'oleic_acid_concentration', levels_l, 'pl_peak_wavelength',
                     'pl_peak_intensity', 403, 695, 0.004)
    ax.set(xlabel='Oleylamine [M]', ylabel='Oleic Acid [M]')
    fig.colorbar(sc, label='PL peak position [nm]')
    fig.suptitle('Sample fields pl_peak_wavelength / pl_peak_intensity from NOMAD\n(cf. Politi 2023, Fig. 6)')
    save(fig, out, 'CDSE_fig6_PL_peaks', report)
    report.append(f'  samples with a UV-Vis peak: {f1} of {len(fact)}; with a PL peak: {f2}')

    # consistency: each stored peak wavelength vs the nearest local maximum of the stored spectrum
    def nearest_local_max(wl, row, target):
        ok = np.isfinite(row)
        w, y = wl[ok], np.convolve(row[ok], np.ones(5) / 5, mode='same')
        idx = np.where((y[1:-1] > y[:-2]) & (y[1:-1] >= y[2:]))[0] + 1
        return None if not len(idx) else float(w[idx[np.argmin(abs(w[idx] - target))]])

    for tech, field in (('UV-Vis absorbance', 'abs_peak_wavelength'), ('photoluminescence', 'pl_peak_wavelength')):
        diffs = []
        for sid, (wl, row) in spectra[tech].items():
            pk = samples[sid].get(field)
            if pk is not None:
                m = nearest_local_max(wl, row, pk)
                if m is not None:
                    diffs.append(abs(m - pk))
        if diffs:
            d = np.array(diffs)
            report.append(f'  {field} vs nearest local maximum of the spectrum in NOMAD: median |Δ| {np.median(d):.1f} nm, '
                          f'within 3 nm {np.mean(d <= 3):.0%}, n={len(d)}')


# ------------------------------------------------------------------ AUPEP (Lachowski 2022, Fig. 2 and the USAXS grid)
def aupep(nm, out, report):
    """UV-Vis spectra and USAXS curves at 1 mM HEPES on the HAuCl4 x peptide grid, one colour per peptide
    (cf. Fig. 2 of the paper and Figures/1.00E-03_HEPES_Grid.pdf, ..._USAXS_Grid.pdf in the dataset).
    The two series have different designs; each grid takes its levels from the samples it plots."""
    up = UPLOADS['AUPEP']
    samples = nm.samples(up, 'AuPeptideSample', LEGACY['AUPEP'])
    reads = [m['f'] for m in nm.entries(up, 'SpectroscopyMeasurement')]
    sas = [m['f'] for m in nm.entries(up, 'ScatteringCurveMeasurement')]
    report.append(f'AUPEP: {len(samples)} samples (expected 688), {len(reads)} plate reads (14), {len(sas)} USAXS curves (240)')
    peptides = ['Z2', 'MZ2', 'MZ2R', 'PZ2', 'Z2M6I', 'Z2M246I', 'AG3']
    colors = dict(zip(peptides, ['black', 'tab:blue', 'tab:cyan', 'tab:green', 'tab:orange', 'tab:red', 'tab:purple']))

    def val(s, k):
        return round(float(s[k]), 6)

    def grid(curves, xlabel, ylabel, title, name, loglog=False, ylim=None):
        sel = {sid: c for sid, c in curves.items()}
        if not sel:
            report.append(f'  {name}: nothing to plot (no data linked to samples; is the upload indexed?)')
            return 0, {}
        lv = {k: sorted({val(samples[sid], k) for sid in sel}) for k in
              ('peptide_concentration', 'haucl4_concentration', 'hepes_concentration')}
        hepes = lv['hepes_concentration'][-1]   # the highest level, 1 mM
        rows, cols = lv['haucl4_concentration'][::-1], lv['peptide_concentration']
        fig, axs = plt.subplots(len(rows), len(cols), figsize=(2.7 * len(cols), 2.2 * len(rows)), sharex=True, sharey=True)
        n = 0
        for sid, (x, y) in sel.items():
            s = samples[sid]
            if val(s, 'hepes_concentration') != hepes:
                continue
            ax = axs[rows.index(val(s, 'haucl4_concentration')), cols.index(val(s, 'peptide_concentration'))]
            (ax.loglog if loglog else ax.plot)(x, y, color=colors.get(s['peptide'], 'grey'), lw=1)
            n += 1
        for r, au in enumerate(rows):
            axs[r, 0].set_ylabel(f'{ylabel}\nHAuCl4 {au:g}')
        for c, pep in enumerate(cols):
            axs[0, c].set_title(f'peptide {pep:g}')
            axs[-1, c].set_xlabel(xlabel)
        if ylim:
            axs[0, 0].set_ylim(*ylim)   # shared: desmeared curves have a few near-zero points
        fig.legend(handles=[plt.Line2D([], [], color=colors[p], label=p) for p in peptides], loc='lower center',
                   ncol=7, frameon=False, bbox_to_anchor=(0.5, -0.03))
        fig.suptitle(f'{title}\n(concentrations in µM as stored in NOMAD; HEPES {hepes:g})')
        save(fig, out, name, report)
        return n, lv

    files = nm.nexus(up, sorted({m['nexus_file'] for m in reads if m.get('nexus_file')}))
    spectra = {}
    for m in reads:
        d = files[m['nexus_file']]['entry/data']
        for row, sid in zip(d[d.attrs['signal']][()], d['sample_id'].asstr()[()]):
            if sid in samples:
                spectra[sid] = (d['wavelength'][()], row)
    n, lv = grid(spectra, 'Wavelength (nm)', 'Absorbance', 'UV-Vis from NOMAD (cf. Lachowski 2022, Fig. 2)',
                 'AUPEP_fig2_UVVis_grid_1mM_HEPES')
    report.append(f'  spectra linked to samples: {len(spectra)} (expected 448); plotted at 1 mM HEPES: {n} (expected 112)')
    report.append('  UV-Vis levels: ' + '; '.join(f'{k} {v}' for k, v in lv.items()))
    top = {} if not lv else {sid: float(np.interp(400, *spectra[sid])) for sid, s in samples.items() if sid in spectra
           and val(s, 'hepes_concentration') == lv['hepes_concentration'][-1]
           and val(s, 'haucl4_concentration') == lv['haucl4_concentration'][-1]
           and val(s, 'peptide_concentration') == lv['peptide_concentration'][-1]}
    report.append('  A400 at the highest HAuCl4, peptide and HEPES: '
                  + ', '.join(f'{samples[sid]["peptide"]} {a:.2f}' for sid, a in sorted(top.items(), key=lambda t: samples[t[0]]['peptide'])))
    sfiles = nm.nexus(up, sorted({m['nexus_file'] for m in sas if m.get('nexus_file')}))
    curves = {m['samples.0.lab_id']: curve(sfiles[m['nexus_file']]) for m in sas if m.get('samples.0.lab_id') in samples}
    n, lv = grid(curves, 'Q (1/Å)', 'I (1/cm)', 'USAXS from NOMAD (cf. dataset Figures/1.00E-03_HEPES_USAXS_Grid.pdf)',
                 'AUPEP_USAXS_grid_1mM_HEPES', loglog=True, ylim=(1e-2, 3e2))
    report.append(f'  USAXS curves linked to samples: {len(curves)} (expected 240); plotted at 1 mM HEPES: {n} (expected 120)')
    rg = [float(s['guinier_rg']) for s in samples.values() if s.get('guinier_rg') is not None]
    report.append(f'  samples with Guinier Rg: {len(rg)} (expected 178)')


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('out')
    ap.add_argument('--only', choices=list(UPLOADS))
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    nm, report = Nomad(out / 'cache'), []
    for name, fn in [('P3HT', p3ht), ('SILICA', silica), ('CDSE', cdse), ('AUPEP', aupep)]:
        if a.only in (None, name):
            fn(nm, out, report)
            print('\n'.join(report)); report.clear()


if __name__ == '__main__':
    main()
