"""Convert a Xenocs XSACT 1D export (.dat: '#' header + q, I, sigma columns) into a NeXus
NXcanSAS file (.nxs), the NeXus/canSAS standard for reduced small-angle scattering data.

NOMAD parses NXcanSAS with its NeXus parser (pynxtools) and shows the curve in its
H5Web viewer. Values not present in the export are left out (never guessed).

Usage (library): write_nxcansas(dat_path, nxs_path, sample_name=..., title=..., technique=...)
Usage (CLI):     python dat_to_nxcansas.py in.dat out.nxs --sample PRG-P3HT-0009 --title "SAXS ..."
"""

import argparse
import re
from pathlib import Path

import h5py
import numpy as np


def read_xsact(path):
    header, rows, cols = {}, [], None
    for line in open(path, encoding='utf-8', errors='replace'):
        if line.startswith('#'):
            m = re.match(r'#\s*(\S+)\s+(.*\S)\s*$', line)
            if m and m.group(1) not in header:
                header[m.group(1)] = m.group(2)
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


def _str(group, name, value):
    # variable-length UTF-8 string; fixed-length bytes were ignored by NOMAD's NeXus parser
    group.create_dataset(name, data=str(value), dtype=h5py.string_dtype('utf-8'))


def write_nxcansas(dat, nxs, sample_name=None, title=None, technique='SAXS', run=None):
    header, cols, q, i, s = read_xsact(dat)
    with h5py.File(nxs, 'w') as f:
        f.attrs['default'] = 'sasentry01'
        f.attrs['creator'] = 'PRG ELN dat_to_nxcansas.py'
        e = f.create_group('sasentry01')
        e.attrs.update(NX_class='NXentry', canSAS_class='SASentry', version='1.1', default='sasdata01')
        _str(e, 'definition', 'NXcanSAS')
        _str(e, 'title', title or Path(dat).stem)
        _str(e, 'run', run or header.get('title') or header.get('Data') or Path(dat).stem)

        d = e.create_group('sasdata01')
        d.attrs.update(NX_class='NXdata', canSAS_class='SASdata', signal='I', I_axes='Q',
                       Q_indices=np.int32(0), mask='Mask')
        dq = d.create_dataset('Q', data=q)
        dq.attrs['units'] = '1/angstrom'
        di = d.create_dataset('I', data=i)
        di.attrs['units'] = 'arbitrary'
        if s is not None:
            di.attrs['uncertainties'] = 'Idev'
            ds = d.create_dataset('Idev', data=s)
            ds.attrs['units'] = 'arbitrary'
        d.create_dataset('Mask', data=np.zeros(q.shape, dtype=np.int8))

        ins = e.create_group('sasinstrument')
        ins.attrs.update(NX_class='NXinstrument', canSAS_class='SASinstrument')
        _str(ins, 'name', 'Xenocs Xeuss 3.0')
        src = ins.create_group('sassource')
        src.attrs.update(NX_class='NXsource', canSAS_class='SASsource')
        _str(src, 'radiation', 'Fixed Tube X-ray')  # NXcanSAS enumeration value
        if 'Wavelength' in header:
            w = src.create_dataset('incident_wavelength', data=float(header['Wavelength']) * 1e10)
            w.attrs['units'] = 'angstrom'
        if 'SampleDistance' in header:
            det = ins.create_group('sasdetector')
            det.attrs.update(NX_class='NXdetector', canSAS_class='SASdetector')
            sdd = det.create_dataset('SDD', data=float(header['SampleDistance']))
            sdd.attrs['units'] = 'm'

        smp = e.create_group('sassample')
        smp.attrs.update(NX_class='NXsample', canSAS_class='SASsample')
        _str(smp, 'name', sample_name or header.get('Sample') or 'unknown')
        if 'Transmission' in header:
            t = smp.create_dataset('transmission', data=float(header['Transmission']))
            t.attrs['units'] = 'dimensionless'
        details = '; '.join(f'{k}: {header[k]}' for k in ('Comment', 'Sample') if k in header)
        if details:
            _str(smp, 'details', details)

        p = e.create_group('sasprocess')
        p.attrs.update(NX_class='NXprocess', canSAS_class='SASprocess')
        _str(p, 'name', 'XSACT reduction (merged, q-range selected)')
        if 'Date' in header:
            _str(p, 'date', header['Date'])
        _str(p, 'description', f'{technique} 1D curve converted from {Path(dat).name}; columns {" ".join(cols or [])}')
    return len(q)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('dat')
    ap.add_argument('nxs')
    ap.add_argument('--sample')
    ap.add_argument('--title')
    ap.add_argument('--technique', default='SAXS')
    a = ap.parse_args()
    n = write_nxcansas(a.dat, a.nxs, a.sample, a.title, a.technique)
    print(f'wrote {a.nxs} ({n} points)')
