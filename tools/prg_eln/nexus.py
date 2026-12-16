"""Any instrument file -> a NeXus standard, with the FAIRmat converter (pynxtools `dataconverter`).

For data our own writers do not cover (nxcansas, nxoptical): electron microscopy (reader em, NXem),
scanning probe (spm: NXafm, NXstm, NXsts), XPS (xps), Raman (raman), ellipsometry (ellips), ...
docs/rules/FORMATS.md maps each technique to its definition and reader.

The readers are pynxtools plugins and may need a newer pynxtools than nomad-lab pins, so the converter
runs from its own environment: set PRG_DATACONVERTER to its `dataconverter` executable
(e.g. ~/.venvs/pynxtools/bin/dataconverter; `pip install pynxtools-em`), or have it on PATH.

    convert(inputs, reader='em', nxdl='NXem', output='x.nxs')   fails loudly; returns the output path
    definition(nxs)                                            the file's /entry/definition
    tfs_settings(tif)                                          SEM settings from a Thermo Fisher TIFF
"""

import os
import shutil
import subprocess
from pathlib import Path

import h5py


def _dataconverter():
    exe = os.environ.get('PRG_DATACONVERTER') or shutil.which('dataconverter')
    if not exe or not Path(exe).exists():
        raise FileNotFoundError('no pynxtools dataconverter: set PRG_DATACONVERTER (see tools/prg_eln/nexus.py)')
    return exe


def convert(inputs, reader, nxdl, output):
    """Convert instrument files to NeXus `nxdl` with pynxtools reader `reader`. Raises if the converter
    fails, writes nothing, or writes a file without data (e.g. a JPEG the reader cannot parse)."""
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    cmd = [_dataconverter(), *map(str, inputs), '--reader', reader, '--nxdl', nxdl, '--output', str(output)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode or not output.exists():
        raise RuntimeError(f'dataconverter failed for {inputs}: {r.stderr[-2000:]}')
    if definition(output) != nxdl:
        raise RuntimeError(f'{output}: definition {definition(output)!r}, expected {nxdl!r}')
    with h5py.File(output) as h:
        big = []
        h.visititems(lambda k, v: big.append(k) if isinstance(v, h5py.Dataset) and v.size > 1 else None)
    if not big:
        raise RuntimeError(f'{output}: the {reader} reader wrote no data from {inputs}')
    return output


def convert_afm(spm, output):
    """A Bruker NanoScope AFM file (with or without its .spm extension) to NXafm. The spm reader needs the
    extension and an ELN file naming the technique; both are made in a folder next to `output`."""
    output = Path(output)
    work = output.parent / f'.{output.stem}_input'
    work.mkdir(parents=True, exist_ok=True)
    src = work / (Path(spm).stem + '.spm')
    shutil.copyfile(spm, src)
    (work / 'eln.yaml').write_text('experiment_technique: AFM\n')
    try:
        return convert([src, work / 'eln.yaml'], 'spm', 'NXafm', output)
    finally:
        shutil.rmtree(work, ignore_errors=True)


def definition(nxs):
    """The application definition named in the first NXentry of a NeXus file (None if there is none)."""
    with h5py.File(nxs) as h:
        for k in h:
            d = h[k].get('definition') if isinstance(h[k], h5py.Group) else None
            if d is not None:
                v = d[()]
                v = v.flat[0] if hasattr(v, 'flat') else v
                return v.decode() if isinstance(v, bytes) else str(v)
    return None


def _sig(x, n=6):
    """x to n significant digits (unit conversion adds float noise, e.g. 2.3623499999999997)."""
    return float(f'{x:.{n}g}')


def tfs_settings(tif):
    """Settings of a Thermo Fisher / FEI SEM image from its TIFF metadata (tag 34682) as parameters
    for PRGMeasurement.parameters, plus the date and time. Raises if the metadata are missing."""
    import configparser

    from PIL import Image

    from .builder import param
    txt = Image.open(tif).tag_v2.get(34682)
    if not txt:
        raise ValueError(f'{tif}: no Thermo Fisher metadata (TIFF tag 34682)')
    c = configparser.ConfigParser(strict=False, interpolation=None)
    c.read_string(txt)
    g = lambda sec, key: float(c.get(sec, key))  # noqa: E731
    src = dict(source='parsed', method=f'Thermo Fisher TIFF metadata ({Path(tif).name})')
    out = [param(quantity='pixel size', value=_sig(g('Scan', 'PixelWidth') * 1e9), unit='nm', **src),
           param(quantity='voltage', condition='accelerating', value=_sig(g('EBeam', 'HV') / 1e3), unit='kV', **src),
           param(quantity='current', condition='beam', value=_sig(g('EBeam', 'BeamCurrent') * 1e12), unit='pA', **src),
           param(quantity='working distance', value=_sig(g('EBeam', 'WD') * 1e3), unit='mm', **src),
           param(quantity='exposure time', condition='per pixel', value=_sig(g('Scan', 'Dwelltime') * 1e6), unit='us', **src),
           param(quantity='detector', text=f"{c.get('Detectors', 'Name')} ({c.get('Detectors', 'Mode')})", **src)]
    if g('Scan', 'PixelHeight') != g('Scan', 'PixelWidth'):
        out[0] = param(quantity='pixel size', condition='x', value=_sig(g('Scan', 'PixelWidth') * 1e9), unit='nm', **src)
        out.insert(1, param(quantity='pixel size', condition='y', value=_sig(g('Scan', 'PixelHeight') * 1e9), unit='nm', **src))
    return out, f"{c.get('User', 'Date')} {c.get('User', 'Time')}"
