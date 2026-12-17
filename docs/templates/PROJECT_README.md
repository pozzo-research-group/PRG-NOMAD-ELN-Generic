# <Project title>

<!--
PROJECT README TEMPLATE. Copy to examples/<project>/project/README.md (or your project folder),
fill it in, and keep it current. The build copies it to README.md at the root of every NOMAD upload
of the project, and the campaign entry links to it, so it is the first thing a reader opens.

Write for a reader who knows chemistry but not your project: a new student, a collaborator, or
someone who finds the data in NOMAD years from now. Plain language, short paragraphs, real numbers.
Delete these comments and any section that truly does not apply.
-->

| | |
|---|---|
| **Project code** | `<CODE>` (registered in `schema/projects.yaml`) |
| **People** | <who did the work, who to contact> |
| **Period** | <start – end, or "ongoing"> |
| **Status** | <planning / data collection / analysis / published> |
| **Publications** | <DOIs, or "in preparation"> |
| **Related data and code** | <Zenodo, GitHub, other NOMAD uploads> |
| **Data standard and tools** | PRG ELN core schema, rules and toolkit: [pozzo-research-group/PRG-NOMAD-ELN-Generic](https://github.com/pozzo-research-group/PRG-NOMAD-ELN-Generic) (version per build in the campaign entry; core schema copy and registries in `schema/`, translator in `code/translator/`) |

## Overview

<!-- 3–6 sentences: what material or system, why it matters, what is new about the approach. -->

## Goals and questions

<!-- The questions the project set out to answer, as a short list. If they changed, say how. -->

1. <question 1>
2. <question 2>

## Approach

<!-- How samples are made and characterized. Name protocols, robots, instruments and facilities.
     Say what is manual, robotic or hybrid. -->

- **Materials:** <key substances and where they come from>
- **Synthesis / preparation:** <protocol in one or two sentences>
- **Characterization:** <techniques, instruments, facilities>
- **Analysis:** <models, software, code>

## Design space

<!-- The variables you change on purpose, their units and ranges, and how points were chosen
     (grid, DOE, Sobol, optimizer). Each becomes a parameter: quantity from schema/parameters.yaml,
     subject and condition, e.g. 'molar concentration of HAuCl4'. -->

| Variable | Unit | Range | Notes |
|---|---|---|---|
| <variable> | <unit> | <min – max> | <how chosen> |

## Sample names

<!-- Explain the <descriptor> part of PRG_<CODE>_<descriptor>_<YYYYMMDD>: which composition or
     processing values it encodes, in what units, and how replicates and controls are marked. -->

`PRG_<CODE>_<descriptor>_<YYYYMMDD>`, for example `PRG_<CODE>_<example>_<date>`: <legend>.

## What is in the upload

<!-- One line per kind of entry, with counts; where the instrument files are; the workflow. -->

| Entries | Count | Notes |
|---|---|---|
| Samples | | |
| Runs | | |
| Measurements | | |

## Known issues and limitations

<!-- What is missing, uncertain or contradictory. The same items are recorded as issues on the
     entries; summarize them here for the reader. -->

## How to use and cite

<!-- How to find things (search fields, the campaign graph), and what to cite. -->
