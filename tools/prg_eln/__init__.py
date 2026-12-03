"""PRG ELN toolkit: the project-independent parts of building a NOMAD upload.

    ids        mint and check lab IDs (data rule R1)
    builder    write entries, references, workflows, steps, issues (NOMAD patterns)
    nxcansas   convert reduced scattering curves to NeXus NXcanSAS

A project translator or client (examples/<project>/tools/build_upload.py) imports these and
adds only what is specific to its data: where the records are and what they mean.
"""
