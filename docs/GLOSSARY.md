# Glossary

Terms used in the group's data documents.

| Term | Meaning |
|---|---|
| **NOMAD** | FAIRmat's open platform for materials-science data; our system of record. |
| **NOMAD Oasis** | A NOMAD server run by a group or institution. |
| **App** | A NOMAD search page specialized for a kind of data (e.g. Solar Cells, NeXus, ELN). |
| **Upload / project** | A container of files and entries, shown as a project at `nomad-lab.eu/projects/<upload ID>`; private until published. |
| **Entry** | One record (sample, run, measurement…) created from a file in an upload. |
| **Schema** | The definition of entry types and fields; the group's one schema is `schema/prg_eln.archive.yaml`, released with a version (`schema/shared_upload.yaml`) and shared by every project through the PRG schema upload. Project codes, parameter terms and chemicals are registries beside it, not part of it. |
| **Parameter** | One recorded value of a sample, step, measurement or analysis: a quantity (from `schema/parameters.yaml`), what it is of, the condition, value, unit and where it comes from, e.g. *molar concentration of HAuCl4 = 89 µmol/L*. |
| **Substance / chemical label** | A purchased chemical (`PRG_SUB_…`) / its short name, the same in every project, from `schema/substances.yaml` (e.g. HAuCl4, CTAB), used as a parameter's subject. |
| **Lab ID / alias** | The permanent ID of a sample (`PRG_P3HT_RRa-01wt-150C_20230816`; rules in [data rules](rules/README.md#identifiers)) / any other name for it (old number, robot UUID, well). |
| **Descriptor** | The middle part of a sample ID that says what the sample is (composition or processing), e.g. `RRa-05wt-150C`. |
| **Issue** | A note on an entry about something missing, unclear or contradictory. |
| **Stock** | A solution or mixture you prepare and then use to make samples; recorded as a sample of kind `stock`. |
| **Run** | One execution of a protocol (by hand, by robot or both): what was done, when, with which steps; its outputs are samples. |
| **Measurement** | One characterization session on an instrument; a measurement of a whole plate has one result per sample, and each sample's page shows its own data. |
| **Analysis** | A computation that derives results from data or models (peak fit, size distribution, ML model, a simulation NOMAD cannot parse), with the software, code version and result files. |
| **Campaign workbook** | The spreadsheet in which you record a campaign (design, chemicals, runs, measurements); one command turns new rows into NOMAD entries ([SPREADSHEET.md](SPREADSHEET.md)). |
| **Campaign** | One study: its goal, its samples, runs and measurements, and the graph linking them. |
| **Living upload** | The one NOMAD upload of a campaign that you keep adding to; published at paper time. |
| **Workflow graph** | NOMAD's drawing of inputs → steps → outputs for a run or a whole study, shown on the entry's page (open the campaign entry for the whole study). |
| **NeXus** | The standard HDF5 data format NOMAD reads and plots, with one definition per technique (e.g. NXcanSAS for small-angle scattering curves, NXoptical_spectroscopy for UV-Vis and PL, NXem for electron microscopy). Which to use: [standard formats](rules/FORMATS.md). |
| **Standard format** | A file format defined by the community that NOMAD reads directly; uploaded next to the original file (rule G4). |
| **API** | The web interface used from Python to query and download NOMAD data. |
| **FAIR** | Findable, Accessible, Interoperable, Reusable. |
