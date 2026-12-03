# Morphology of poly-3-hexyl-thiophene blends with styrene–isoprene–styrene block-copolymer elastomers from X-ray and neutron scattering

**Authors:** S. C. Scheiwiller, J. P. Mata, L. D. Pozzo  
**Journal:** Soft Matter 2024, 20, 6247  
**DOI:** [10.1039/d4sm00495g](https://doi.org/10.1039/d4sm00495g)

## Summary
Nano- and micron-scale morphology of regioregular (RRe, 42/60/77 kDa) and regiorandom (RRa) P3HT blended at 1–15 wt% into PS–PI–PS (SIS) elastomer films, studied by USAXS, SAXS and SANS. Loading up to about 5 wt% P3HT barely distorts the elastomer structure; higher loadings disrupt it, and heat-press processing (110–250 °C, radial or intentional alignment) can produce anisotropic structures.

## Experimental methods and instruments
Solution casting from chloroform plus multi-step heat pressing; SAXS on Xenocs Xeuss 3.0 with films in a 96-well-format holder; Bonse–Hart USAXS; SANS of free chains in chloroform-d on Quokka (ANSTO), reduced with NIST Igor macros; SasView/sasmodels/bumps fitting; TGA (TA Q50) and DSC (TA Q200); GPC and NMR from the supplier (Rieke Metals).

## Data availability (as published)
'The data supporting this article have been included as part of the ESI.' ESI 1 is a zip of minimally processed data for all samples; ESI 2 is the supplementary-figures PDF.

## Supplementary information
RSC ESI downloaded manually from the article page: d4sm00495g2 (16-page PDF: GPC, NMR, TGA/DSC, extra SANS/SAXS figures) and d4sm00495g1 (raw-data zip, kept as received in supplementary/ and extracted to data/).

## Contents of this folder

| Path | Source | Files | Size |
|---|---|---|---|
| `paper/Scheiwiller2024_SoftMatter_d4sm00495g.pdf` | publisher | 1 | 4.5 MB |
| `supplementary/Scheiwiller2024_ESI_d4sm00495g1_RawData.zip` | publisher | 1 | 2.3 MB |
| `supplementary/Scheiwiller2024_ESI_d4sm00495g2.pdf` | publisher | 1 | 3.7 MB |
| `data/RSC-ESI-d4sm00495g1_RawData` | RSC ESI (manual download) | 172 | 10.9 MB |

## Notes
- The data are organized by instrument: SANS_liquid (6 `.sub` curves; stitched and background-subtracted), SAXS_solid (Intentionally_Aligned; Radially_Aligned by molecular weight and press temperature, including 250 °C replicates; RRa-P3HT), USAXS_solid (14 `.dat`; scaled, empty-beam subtracted), and TGA_DSC (TA Universal Analysis text exports, UTF-16 encoded).
- Each experiment folder has a `Sample_Info.csv` (sample number, composition, MW, wt%, press temperature and times, replicate, well). SAXS curves link to samples only through the 96-well position written in the file header's `Comment` field (e.g. `C4 - ESAXS_360`). USAXS curves link only through the `Sample` header, and TGA/DSC files through `TGA_DSC_Info.txt`.
- The original folder in the drop was named 'Pluronic-P3HT', but this paper is on SIS (PS–PI–PS) elastomers. The related Pluronic paper (Macromolecules 2024, 10.1021/acs.macromol.4c02429) has data at github.com/pozzo-research-group/papers/tree/main/pluronic-phasemaps (about 550 MB, not downloaded).

## ELN relevance
This shows how much context lives outside the data files. Sample numbers are reused for different samples across sub-studies (e.g. #404 is RRa 1 wt% as-cast in the SAXS table but RRa 1 wt% pressed at 150 °C in the USAXS table). Well positions repeat across plates. The SAXS sample tables do not map one-to-one onto the curve files (126 rows vs 106 files), so the mapping has to be rebuilt from file headers. An ELN with unique sample IDs, linked processing steps and measurement entries would remove that ambiguity.
