# Glossary

Terms used in the group's data documents. Start with [START_HERE.md](START_HERE.md).

| Term | Meaning |
|---|---|
| **NOMAD** | FAIRmat's open platform for materials-science data; our system of record. |
| **NOMAD Oasis** | A NOMAD server run by a group or institution. |
| **App** | A NOMAD search page specialized for a kind of data (e.g. Solar Cells, NeXus, ELN). |
| **Upload / project** | A container of files and entries; private until published. |
| **Entry** | One record (sample, run, measurement…) created from a file in an upload. |
| **Schema** | The definition of entry types and fields; the group's core is `schema/prg_eln.archive.yaml`, and each project adds a small `prg_<project>.archive.yaml`. |
| **Lab ID / alias** | The permanent ID of a sample (`PRG_P3HT_RRa-01wt-150C_20230816`; rules in [data rules](rules/README.md#identifiers)) / any other name for it (old number, robot UUID, well). |
| **Descriptor** | The middle part of a sample ID that says what the sample is (composition or processing), e.g. `RRa-05wt-150C`. |
| **Issue** | A note on an entry about something missing, unclear or contradictory. |
| **Stock** | A solution or mixture you prepare and then use to make samples; recorded as a sample of kind `stock`. |
| **Campaign** | One study: its goal, its samples, runs and measurements, and the graph linking them. |
| **Living upload** | The one NOMAD upload of a campaign that you keep adding to; published at paper time. |
| **Reference** | A link from one entry to another (measurement → sample). |
| **Workflow graph** | NOMAD's drawing of inputs → steps → outputs for a run or a whole study, shown on the entry's page (open the campaign entry for the whole study). |
| **Project (in NOMAD)** | How NOMAD's interface shows an upload: `nomad-lab.eu/projects/<upload ID>`, with its list of entries. |
| **NeXus** | The standard HDF5 data format NOMAD reads and plots, with one definition per technique (e.g. NXcanSAS for small-angle scattering curves, NXoptical_spectroscopy for UV-Vis and PL, NXem for electron microscopy). Which to use: [standard formats](rules/FORMATS.md). |
| **Standard format** | A file format defined by the community that NOMAD reads directly; uploaded next to the original file (rule G4). |
| **API** | The web interface used from Python to query and download NOMAD data. |
| **Aggregation** | Statistics computed by the server (counts, histograms) without downloading the data. |
| **FAIR** | Findable, Accessible, Interoperable, Reusable. |
