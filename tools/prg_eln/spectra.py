"""Read optical spectra exports (UV-Vis absorbance, photoluminescence), one sample or a whole plate.

Readers (add one when a new instrument or export format appears):
    read_plate_columns(path, axis=None)  table with one column per well or sample, rows = wavelengths;
                                         first column is the wavelength axis unless `axis` is given
    read_biotek(path_or_sheet)           BioTek Gen5 export (Epoch 2, Synergy): metadata block + table

Both return a Plate: the wavelength axis, {column name: signal values} and any metadata found.
Empty cells and non-numbers ('NA') are dropped per column, never filled in.
"""

import csv
import datetime as _dt
import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Plate:
    axis: list                      # wavelengths, nm
    columns: dict                   # name -> list of (wavelength, value) with blanks removed
    meta: dict = field(default_factory=dict)
    axis_source: str = 'file'       # 'file' or 'given' (axis not in the file)


def _num(v):
    try:
        x = float(str(v).strip())
    except (TypeError, ValueError):
        return None
    return None if x != x else x    # NaN -> None


def _table(header, rows, axis):
    """header: list of names; rows: list of lists. If axis is None, column 0 is the axis."""
    names = header[1:] if axis is None else header
    values = [r[1:] for r in rows] if axis is None else rows
    ax = [_num(r[0]) for r in rows] if axis is None else list(axis)
    if len(ax) != len(rows):
        raise ValueError(f'axis has {len(ax)} points but the table has {len(rows)} rows')
    cols = {}
    for j, name in enumerate(names):
        name = str(name).strip()
        if not name:
            continue
        pts = []
        for i, r in enumerate(values):
            y = _num(r[j]) if j < len(r) else None
            if y is not None and ax[i] is not None:
                pts.append((ax[i], y))
        cols[name] = pts
    return [a for a in ax if a is not None], cols


def read_plate_columns(path, axis=None):
    rows = list(csv.reader(open(path, encoding='utf-8-sig')))
    header, body = rows[0], [r for r in rows[1:] if any(c.strip() for c in r)]
    ax, cols = _table(header, body, axis)
    return Plate(ax, cols, axis_source='file' if axis is None else 'given')


def read_biotek(source, sheet=None):
    """BioTek Gen5 export as .xlsx (first sheet with a 'Wavelength' table, or `sheet`) or .csv."""
    p = Path(source)
    if p.suffix.lower() in ('.xlsx', '.xlsm'):
        from openpyxl import load_workbook
        wb = load_workbook(p, data_only=True, read_only=True)
        names = [sheet] if sheet else wb.sheetnames
        for n in names:
            rows = [list(r) for r in wb[n].iter_rows(values_only=True)]
            if any(r and 'Wavelength' in r for r in rows):   # the instrument's own sheet comes first
                break
    else:
        rows = list(csv.reader(open(p, encoding='utf-8-sig')))
    meta, start = {}, None
    for i, r in enumerate(rows):
        cells = [c for c in r if c not in (None, '')]
        if not cells:
            continue
        if cells[0] == 'Wavelength':
            start, off = i, list(r).index('Wavelength')
            break
        if len(cells) >= 2 and isinstance(cells[0], str):
            meta[cells[0].rstrip(':')] = cells[1]
        elif len(cells) == 1 and isinstance(cells[0], str):
            m = re.match(r'Start:\s*([\d.]+)\s*nm,\s*Stop:\s*([\d.]+)\s*nm,\s*Step:\s*([\d.]+)\s*nm', cells[0])
            if m:
                meta['start_nm'], meta['stop_nm'], meta['step_nm'] = (float(x) for x in m.groups())
    if start is None:
        raise ValueError(f'{source}: no "Wavelength" table found')
    header = [str(c) if c is not None else '' for c in rows[start][off:]]
    while header and not header[-1]:
        header.pop()
    body = []
    for r in rows[start + 1:]:
        r = list(r)[off:]
        if not r or _num(r[0]) is None:
            break
        body.append(r[:len(header)])
    ax, cols = _table(header, body, None)
    d, t = meta.get('Date'), meta.get('Time')
    if isinstance(d, _dt.datetime):
        d = d.date()
    if isinstance(d, _dt.date) and isinstance(t, _dt.time):
        meta['datetime'] = _dt.datetime.combine(d, t).isoformat()
    elif isinstance(d, _dt.date):
        meta['datetime'] = d.isoformat()
    return Plate(ax, cols, meta)


def spectrum(points):
    """(wavelengths, values) lists from a column's points."""
    return [w for w, _ in points], [v for _, v in points]


def axis_range(axis):
    """(start, stop, step) of an evenly spaced axis, else (start, stop, None)."""
    if len(axis) < 2:
        return (axis[0] if axis else None, axis[-1] if axis else None, None)
    steps = {round(b - a, 9) for a, b in zip(axis, axis[1:])}
    return axis[0], axis[-1], (steps.pop() if len(steps) == 1 else None)


def spectra_figure(rows, names, title, xlabel='Wavelength (nm)', ylabel='Signal', label='Spectra'):
    """A ready-made plotly figure (all spectra overlaid) for a measurement's `figures`.
    NOMAD keeps figures written in an entry when the section has no plot annotation, and shows
    them on the entry page. rows: list of (wavelengths, values)."""
    traces = [{'type': 'scatter', 'mode': 'lines', 'name': n, 'x': list(map(float, x)), 'y': list(map(float, y)),
               'line': {'width': 1}} for n, (x, y) in zip(names, rows)]
    layout = {'title': {'text': title}, 'xaxis': {'title': {'text': xlabel}}, 'yaxis': {'title': {'text': ylabel}},
              'showlegend': len(traces) <= 12, 'hovermode': 'closest'}   # no 'template': NOMAD 2.0.1 expects a dict there
    return [{'label': label, 'index': 0, 'open': True, 'figure': {'data': traces, 'layout': layout}}]
