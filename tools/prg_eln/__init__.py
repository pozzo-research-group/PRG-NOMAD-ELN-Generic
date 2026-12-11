"""PRG ELN toolkit: the project-independent parts of building a NOMAD upload.

    ids        mint and check lab IDs (data rule G1)
    builder    write entries, references, workflows, steps, issues (NOMAD patterns)
    nxcansas   convert reduced scattering curves to NeXus NXcanSAS
    nexus      any other NeXus standard via pynxtools (NXem, NXafm, NXxps ...); SEM settings from TIFFs
    spectra    read optical spectra exports (plate tables, BioTek Gen5) for SpectroscopyMeasurement
    workbook, batch   the campaign workbook route (tools/prg_batch.py)

A project translator or client (examples/<project>/tools/build_upload.py) imports these and
adds only what is specific to its data: where the records are and what they mean.
"""
