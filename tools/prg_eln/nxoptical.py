"""Optical spectra -> NeXus NXoptical_spectroscopy (.nxs), FAIRmat's standard for UV-Vis, PL and
related optical spectroscopy. NOMAD parses it with its NeXus parser (pynxtools) and shows the data in
its H5Web viewer, as for NXcanSAS scattering curves.

One read of one or many samples (e.g. a 96-well plate) is one file with one NXentry: the spectra are a
2D array, one row per sample, on a common wavelength axis; `sample_id` and `position` give each row's
sample. Points missing in the source are NaN, never filled in. Values not known are left out.

    write_nxoptical(nxs, wavelength, rows, experiment_type='transmission spectroscopy', ...)

experiment_type (NXoptical_spectroscopy enumeration): 'transmission spectroscopy' (UV-Vis absorbance),
'photoluminescence', 'reflection spectroscopy'.
"""

from pathlib import Path

import h5py
import numpy as np


def _str(group, name, value):
    group.create_dataset(name, data=str(value), dtype=h5py.string_dtype('utf-8'))


def write_nxoptical(nxs, wavelength, rows, *, experiment_type, signal_name, signal_units, title,
                    instrument, sample_name, sample_ids=None, positions=None, start_time=None,
                    excitation_wavelength=None, description=None, wavelength_units='nm'):
    """rows: list of (wavelengths, values) per sample; resampled onto `wavelength` by exact match."""
    axis = np.asarray(wavelength, float)
    index = {round(float(w), 6): i for i, w in enumerate(axis)}
    data = np.full((len(rows), len(axis)), np.nan)
    for r, (ws, vs) in enumerate(rows):
        for w, v in zip(ws, vs):
            i = index.get(round(float(w), 6))
            if i is not None:
                data[r, i] = v
    Path(nxs).parent.mkdir(parents=True, exist_ok=True)
    with h5py.File(nxs, 'w') as f:
        f.attrs['default'] = 'entry'
        f.attrs['creator'] = 'PRG ELN tools/prg_eln/nxoptical.py'
        e = f.create_group('entry')
        e.attrs.update(NX_class='NXentry', default='data')
        d = e.create_dataset('definition', data='NXoptical_spectroscopy', dtype=h5py.string_dtype('utf-8'))
        d.attrs['version'] = 'NXoptical_spectroscopy'
        d.attrs['URL'] = 'https://fairmat-nfdi.github.io/nexus_definitions/classes/applications/NXoptical_spectroscopy.html'
        _str(e, 'title', title)
        _str(e, 'experiment_type', experiment_type)
        if start_time:
            _str(e, 'start_time', start_time)
        if description:
            _str(e, 'experiment_description', description)

        ins = e.create_group('instrument')
        ins.attrs['NX_class'] = 'NXinstrument'
        _str(ins, 'name', instrument)
        beam = ins.create_group('beam_incident')
        beam.attrs['NX_class'] = 'NXbeam'
        _str(beam, 'parameter_reliability', 'nominal')
        if excitation_wavelength is not None:
            w = beam.create_dataset('incident_wavelength', data=float(excitation_wavelength))
            w.attrs['units'] = 'nm'
        det = ins.create_group('detector_signal')
        det.attrs['NX_class'] = 'NXdetector'
        _str(det, 'detector_channel_type', 'single-channel')

        smp = e.create_group('sample')
        smp.attrs['NX_class'] = 'NXsample'
        _str(smp, 'name', sample_name)

        nd = e.create_group('data')
        nd.attrs.update(NX_class='NXdata', signal=signal_name, axes=['spectrum_index', 'wavelength'],
                        spectrum_index_indices=np.int32(0), wavelength_indices=np.int32(1))
        s = nd.create_dataset(signal_name, data=data)
        s.attrs['units'] = signal_units
        s.attrs['long_name'] = f'{signal_name} ({signal_units})'
        x = nd.create_dataset('wavelength', data=axis)
        x.attrs['units'] = wavelength_units
        nd.create_dataset('spectrum_index', data=np.arange(len(rows), dtype=np.int32))
        if sample_ids:
            nd.create_dataset('sample_id', data=np.array(sample_ids, dtype=object), dtype=h5py.string_dtype('utf-8'))
        if positions:
            nd.create_dataset('position', data=np.array(positions, dtype=object), dtype=h5py.string_dtype('utf-8'))
    return data.shape
