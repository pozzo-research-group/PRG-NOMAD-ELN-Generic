"""Cross-project demonstration: UV-Vis spectra of every PRG project on NOMAD, read through one query path
and joined to sample compositions by the shared parameter names (rule G10). NOMAD data only.

    python tools/cross_project_uvvis.py <output dir>            # read NOMAD, compute, plot
    python tools/cross_project_uvvis.py <output dir> --replot   # plot again from <output dir>/data.pkl

Writes:
  uvvis_overview.png          normalized extinction spectra per project: median and 10-90 % band
  uvvis_peak_distribution.png plasmon peak wavelength (the most prominent local maximum, 450-900 nm) per project
  uvvis_peak_vs_haucl4.png    that wavelength against the molar concentration of HAuCl4, for every sample of any
                              project that records this parameter (aliquots inherit it through derived_from)
Spectra without a local maximum in 450-900 nm (e.g. CdSe, whose absorbance rises towards the UV) count as 'no peak'.
  summary.json                counts and statistics per project
Needs the token in .env (as tools/nomad_data.py). Takes a few minutes (thousands of spectra).
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nomad_data import UPLOADS, call, find, parameters, search  # noqa: E402

UVVIS = ('UV-Vis absorbance', 'plate-reader absorbance')
GRID = np.arange(400, 951, 5.0)
WINDOW = (400, 950)
PEAK_WINDOW = (450, 900)
NO_PLASMON = {'CDSE'}       # semiconductor nanocrystals: no plasmon peak to compare
NAMES = defaultdict(set)   # upload -> parameter names that matched the HAuCl4 pattern


def spectra(upload_id):
    """Every UV-Vis spectrum of an upload: (measurement lab ID, sample lab ID, wavelength, signal)."""
    out, after = [], None
    while True:
        page = {'page_size': 10, **({'page_after_value': after} if after else {})}
        d = call('/entries/archive/query', {'owner': 'visible', 'pagination': page,
                                            'query': {'upload_id': upload_id, 'entry_type': 'SpectroscopyMeasurement'},
                                            'required': {'data': {'lab_id': '*', 'technique': '*', 'results': '*'}}})
        for e in d['data']:
            a = e['archive'].get('data', {})
            if a.get('technique') not in UVVIS:
                continue
            for r in a.get('results', []):
                if r.get('wavelength') and r.get('signal'):
                    out.append((a.get('lab_id'), r.get('sample_lab_id'), np.asarray(r['wavelength'], float),
                                np.asarray([np.nan if v is None else v for v in r['signal']], float)))
        after = d['pagination'].get('next_page_after_value')
        print(f'  {upload_id}: {len(out)} spectra so far', flush=True)
        if not after:
            return out


def peak(x, y):
    """(plasmon peak wavelength or None, curve normalized to its maximum in WINDOW). The peak is the most prominent
    local maximum in PEAK_WINDOW of the 5-point running mean, with a prominence of at least 5 % of that maximum."""
    from scipy.signal import find_peaks
    m = (x >= WINDOW[0]) & (x <= WINDOW[1]) & np.isfinite(y)
    if m.sum() < 10:
        return None, None
    xs, ys = x[m], np.convolve(y[m], np.ones(5) / 5, mode='same')
    top = np.max(ys[2:-2])
    if top <= 0:
        return None, None
    curve = np.interp(GRID, xs, ys / top, left=np.nan, right=np.nan)
    idx, props = find_peaks(ys, prominence=0.05 * top)          # local maxima of the whole curve ...
    keep = (xs[idx] > PEAK_WINDOW[0]) & (xs[idx] < PEAK_WINDOW[1])  # ... inside the window, never at its edge
    if not keep.any():
        return None, curve
    idx, prom = idx[keep], props['prominences'][keep]
    return float(xs[idx[np.argmax(prom)]]), curve


def haucl4_mM():
    """{sample lab ID: molar concentration of HAuCl4 in mM} for every project, by parameter name; samples
    made from one (aliquots) inherit it through derived_from."""
    import pint
    ureg = pint.UnitRegistry()
    conc = {}
    # Before version 5 projects wrote 'HAuCl4', 'HAuCl4-trihydrate' or 'HAuCl4 (in the well)'; the pattern matches all
    for s in search(entry_type='PRGSample', params={'molar concentration of HAuCl4*': ('>', 0)}):
        name = next(n for n in parameters(s) if n.startswith('molar concentration of HAuCl4'))
        v, u = parameters(s)[name]
        conc[s['lab_id']] = conc[s['entry_id']] = ureg.Quantity(v, u or 'mol/L').to('mmol/L').magnitude
        NAMES[s['upload_id']].add(name)
    return conc


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    print('samples with a molar concentration of HAuCl4 ...', flush=True)
    conc = haucl4_mM()
    print(f'  {len(conc)} samples', flush=True)
    data, summary = {}, {}
    for code, uid in UPLOADS.items():
        sp = spectra(uid)
        if not sp:
            continue
        # aliquots point at their parent sample (derived_from, stored by NOMAD as ../upload/archive/<entry id>#/data)
        parent = {}
        d = call('/entries/archive/query', {'owner': 'visible', 'pagination': {'page_size': 1000},
                                            'query': {'and': [{'upload_id': uid}, {'entry_type': 'PRGSample'},
                                                              {'search_quantities': {'path_archive': 'data.kind',
                                                                                     'str_value.keyword': 'aliquot'}}]},
                                            'required': {'data': {'lab_id': '*', 'derived_from': '*'}}})
        for e in d['data']:
            a = e['archive'].get('data', {})
            for ref in a.get('derived_from') or []:
                parent[a.get('lab_id')] = ref.split('/archive/')[-1].split('#')[0]
        rows = []
        for mid, sid, x, y in sp:
            lam, curve = peak(x, y)
            if curve is None:
                continue
            if code in NO_PLASMON:
                lam = None
            c = conc.get(sid)
            if c is None and sid in parent:
                c = conc.get(parent[sid])
            rows.append(dict(measurement=mid, sample=sid, peak=lam, curve=curve, haucl4=c))
        data[code] = rows
        peaks = np.array([r['peak'] for r in rows if r['peak'] is not None])
        summary[code] = {'spectra': len(rows), 'samples': len({r['sample'] for r in rows}),
                         'measurements': len({r['measurement'] for r in rows}), 'with_peak': int(len(peaks)),
                         'with_haucl4': sum(r['haucl4'] is not None for r in rows)}
        if len(peaks):
            summary[code].update(peak_median_nm=float(np.median(peaks)), peak_p10_nm=float(np.percentile(peaks, 10)),
                                 peak_p90_nm=float(np.percentile(peaks, 90)))
        print(f'{code}: {summary[code]}', flush=True)
    summary['_haucl4_parameter_names'] = {code: sorted(NAMES[uid]) for code, uid in UPLOADS.items() if NAMES[uid]}
    (out / 'summary.json').write_text(json.dumps(summary, indent=1))
    summary.pop('_haucl4_parameter_names')
    import pickle
    (out / 'data.pkl').write_bytes(pickle.dumps((data, summary)))
    plot(data, summary, out)


def plot(data, summary, out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    codes = list(data)
    colors = dict(zip(codes, plt.cm.tab10.colors))
    # 1. overview
    fig, axes = plt.subplots(1, len(codes), figsize=(3.2 * len(codes), 3.2), sharey=True)
    for ax, code in zip(np.atleast_1d(axes), codes):
        curves = np.array([r['curve'] for r in data[code]])
        med, lo, hi = (np.nanpercentile(curves, q, axis=0) for q in (50, 10, 90))
        ax.fill_between(GRID, lo, hi, color=colors[code], alpha=0.3, lw=0)
        ax.plot(GRID, med, color=colors[code], lw=1.5)
        ax.set_title(f'{code}\n{summary[code]["spectra"]} spectra, {summary[code]["samples"]} samples', fontsize=9)
        ax.set_xlabel('Wavelength (nm)')
        ax.set_ylim(0, 1.6)
    np.atleast_1d(axes)[0].set_ylabel('Extinction / maximum (400-950 nm)')
    fig.suptitle('UV-Vis spectra from NOMAD, every project through one query: median and 10-90 % band', fontsize=10)
    fig.tight_layout()
    fig.savefig(out / 'uvvis_overview.png', dpi=150)
    # 2. peak distribution
    pk = [c for c in codes if summary[c]['with_peak']]
    fig, ax = plt.subplots(figsize=(1.6 * len(pk) + 2, 3.8))
    parts = ax.violinplot([[r['peak'] for r in data[c] if r['peak'] is not None] for c in pk], showmedians=True)
    for body, c in zip(parts['bodies'], pk):
        body.set_color(colors[c])
    ax.set_xticks(range(1, len(pk) + 1), [f'{c}\n{summary[c]["with_peak"]} of {summary[c]["spectra"]}\nwith a peak'
                                          for c in pk], fontsize=8)
    ax.set_ylabel('Plasmon peak wavelength (nm)')
    ax.set_title('Plasmon peak (most prominent maximum, 450-900 nm) by project', fontsize=10)
    fig.tight_layout()
    fig.savefig(out / 'uvvis_peak_distribution.png', dpi=150)
    # 3. peak vs HAuCl4, across projects
    fig, ax = plt.subplots(figsize=(5.5, 3.8))
    for c in codes:
        pts = [(r['haucl4'], r['peak']) for r in data[c] if r['haucl4'] is not None and r['peak'] is not None]
        if pts:
            x, y = zip(*pts)
            ax.scatter(x, y, s=10, alpha=0.6, color=colors[c], label=f'{c} ({len(pts)})')
    ax.set_xscale('log')
    ticks = [0.04, 0.06, 0.1, 0.2, 0.3, 0.5]
    ax.set_xticks(ticks, [f'{v:g}' for v in ticks])
    ax.minorticks_off()
    ax.set_xlabel('Molar concentration of HAuCl4 (mM)')
    ax.set_ylabel('Plasmon peak wavelength (nm)')
    ax.set_title('Samples of three projects joined by parameter: peak vs HAuCl4', fontsize=10)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out / 'uvvis_peak_vs_haucl4.png', dpi=150)


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[2] == '--replot':
        import pickle
        plot(*pickle.loads((Path(sys.argv[1]) / 'data.pkl').read_bytes()), Path(sys.argv[1]))
    elif len(sys.argv) == 2:
        main(sys.argv[1])
    else:
        sys.exit(__doc__)
