"""Reduced 1D small-angle scattering curves -> NeXus NXcanSAS (.nxs), the NeXus/canSAS standard.

NOMAD parses NXcanSAS with its NeXus parser (pynxtools) and shows the curve in its H5Web viewer.
Values not present in the source are left out (never guessed).

Readers (one per export format; add one when a new instrument or reduction tool appears):
    read_xsact(path)    Xenocs XSACT .dat: '# key value' header, a column-name line, q I sigma
    read_columns(path)  plain text: one column-name line, then q I [sigma] (e.g. Igor/Irena USAXS)
Writer:
    write_nxcansas(nxs, q, i, idev, sample_name=..., instrument=..., radiation=..., ...)
Convenience:
    xsact_to_nxcansas(dat, nxs, ...)  one call for Xeuss exports

Strings are written as variable-length UTF-8 (fixed-length bytes are ignored by NOMAD's parser).
`radiation` must be an NXcanSAS enumeration value, e.g. 'Fixed Tube X-ray',
'Synchrotron X-ray Source', 'Spallation Neutron Source', 'Pulsed Reactor Neutron Source'.
"""

import argparse
import re
from pathlib import Path

import h5py
import numpy as np


def read_xsact(path):
    """Returns (header dict, column names, q, I, sigma or None)."""
    header, rows, cols = {}, [], None
    for line in open(path, encoding='utf-8', errors='replace'):
        if line.startswith('#'):
            m = re.match(r'#\s*(\S+)\s+(.*\S)\s*$', line)
            if m and m.group(1) not in header:
                header[m.group(1)] = m.group(2)
            n = re.match(r'#\s*(\S+)\s+(\d+)\s+(.*\S)\s*$', line)   # numbered keys, e.g. "Data 1", "Data 2" (XSACT)
            if n and f'{n.group(1)} {n.group(2)}' not in header:
                header[f'{n.group(1)} {n.group(2)}'] = n.group(3)
            continue
        parts = line.split()
        if not parts:
            continue
        if cols is None:
            cols = parts
            continue
        rows.append([float(x) for x in parts[:3]])
    a = np.array(rows)
    return header, cols, a[:, 0], a[:, 1], (a[:, 2] if a.shape[1] > 2 else None)


def read_columns(path):
    """Returns (column names, q, I, sigma or None) from a plain whitespace-separated file."""
    cols, rows = None, []
    for line in open(path, encoding='utf-8', errors='replace'):
        parts = line.split()
        if not parts or line.startswith('#'):
            continue
        if cols is None:
            try:
                [float(x) for x in parts]
            except ValueError:
                cols = parts
                continue
            cols = []
        rows.append([float(x) for x in parts[:3]])
    a = np.array(rows)
    return cols, a[:, 0], a[:, 1], (a[:, 2] if a.shape[1] > 2 else None)


def _str(group, name, value):
    group.create_dataset(name, data=str(value), dtype=h5py.string_dtype('utf-8'))


def _num(group, name, value, units):
    d = group.create_dataset(name, data=float(value))
    d.attrs['units'] = units


def write_nxcansas(nxs, q, i, idev=None, *, sample_name, title, run, instrument, radiation,
                   q_units='1/angstrom', i_units='arbitrary', wavelength_angstrom=None, sdd_m=None,
                   transmission=None, sample_details=None, process_name=None, process_date=None,
                   process_description=None):
    q, i = np.asarray(q, float), np.asarray(i, float)
    Path(nxs).parent.mkdir(parents=True, exist_ok=True)
    with h5py.File(nxs, 'w') as f:
        f.attrs['default'] = 'sasentry01'
        f.attrs['creator'] = 'PRG ELN tools/prg_eln/nxcansas.py'
        e = f.create_group('sasentry01')
        e.attrs.update(NX_class='NXentry', canSAS_class='SASentry', version='1.1', default='sasdata01')
        _str(e, 'definition', 'NXcanSAS')
        _str(e, 'title', title)
        _str(e, 'run', run)

        d = e.create_group('sasdata01')
        d.attrs.update(NX_class='NXdata', canSAS_class='SASdata', signal='I', I_axes='Q',
                       Q_indices=np.int32(0), mask='Mask')
        d.create_dataset('Q', data=q).attrs['units'] = q_units
        di = d.create_dataset('I', data=i)
        di.attrs['units'] = i_units
        if idev is not None:
            di.attrs['uncertainties'] = 'Idev'
            d.create_dataset('Idev', data=np.asarray(idev, float)).attrs['units'] = i_units
        d.create_dataset('Mask', data=np.zeros(q.shape, dtype=np.int8))

        ins = e.create_group('sasinstrument')
        ins.attrs.update(NX_class='NXinstrument', canSAS_class='SASinstrument')
        _str(ins, 'name', instrument)
        src = ins.create_group('sassource')
        src.attrs.update(NX_class='NXsource', canSAS_class='SASsource')
        _str(src, 'radiation', radiation)
        if wavelength_angstrom is not None:
            _num(src, 'incident_wavelength', wavelength_angstrom, 'angstrom')
        if sdd_m is not None:
            det = ins.create_group('sasdetector')
            det.attrs.update(NX_class='NXdetector', canSAS_class='SASdetector')
            _num(det, 'SDD', sdd_m, 'm')

        smp = e.create_group('sassample')
        smp.attrs.update(NX_class='NXsample', canSAS_class='SASsample')
        _str(smp, 'name', sample_name)
        if transmission is not None:
            _num(smp, 'transmission', transmission, 'dimensionless')
        if sample_details:
            _str(smp, 'details', sample_details)

        if process_name:
            p = e.create_group('sasprocess')
            p.attrs.update(NX_class='NXprocess', canSAS_class='SASprocess')
            _str(p, 'name', process_name)
            if process_date:
                _str(p, 'date', process_date)
            if process_description:
                _str(p, 'description', process_description)
    return len(q)


def xsact_to_nxcansas(dat, nxs, sample_name, title, technique='SAXS', instrument='Xenocs Xeuss 3.0',
                      process_name='XSACT reduction (merged, q-range selected)', include_sdd=True):
    # include_sdd=False for curves merged from several configurations: one header distance would mislead.
    """Convert a Xenocs XSACT export. Returns the header, so callers can reuse its metadata."""
    header, cols, q, i, s = read_xsact(dat)
    details = '; '.join(f'{k}: {header[k]}' for k in ('Comment', 'Sample') if k in header)
    write_nxcansas(
        nxs, q, i, s, sample_name=sample_name, title=title,
        run=header.get('title') or header.get('Data') or Path(dat).stem,
        instrument=instrument, radiation='Fixed Tube X-ray',
        wavelength_angstrom=float(header['Wavelength']) * 1e10 if 'Wavelength' in header else None,
        sdd_m=float(header['SampleDistance']) if include_sdd and 'SampleDistance' in header else None,
        transmission=float(header['Transmission']) if 'Transmission' in header else None,
        sample_details=details or None, process_name=process_name, process_date=header.get('Date'),
        process_description=f'{technique} 1D curve converted from {Path(dat).name}; columns {" ".join(cols or [])}')
    return header, q


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description='Convert a Xenocs XSACT .dat export to NXcanSAS.')
    ap.add_argument('dat')
    ap.add_argument('nxs')
    ap.add_argument('--sample', required=True, help='lab ID of the sample')
    ap.add_argument('--title')
    ap.add_argument('--technique', default='SAXS')
    a = ap.parse_args()
    _, q = xsact_to_nxcansas(a.dat, a.nxs, a.sample, a.title or Path(a.dat).stem, a.technique)
    print(f'wrote {a.nxs} ({len(q)} points)')
