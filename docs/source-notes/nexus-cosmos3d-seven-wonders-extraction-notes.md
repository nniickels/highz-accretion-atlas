# NEXUS, COSMOS-3D, and Seven Wonders extraction notes

First extracted 2026-09-03. NEXUS revised 2026-12-20. Each source is assigned only to v3 because
its source-level object or phenotype mix is heterogeneous. All identifications
depend essentially on JWST imaging or spectroscopy.

| Source | Raw rows | New objects | New plottable objects | Object types | Source archive SHA-256 |
| --- | ---: | ---: | ---: | --- | --- |
| Zhuang et al., NEXUS WFSS | 14 | 13 | 10 | Broad-line AGN, LRDs, quasar-like AGN | `6667e15a1dbce08639056477601c8e78414ae0568f5f5124d89b450347ba50e9` |
| Lin et al., COSMOS-3D | 13 | 13 | 13 | Broad-Halpha/Hbeta AGN, red compact sources, blue quasar-like sources | `3a056a22de95bf81524433d955905d15f65176e16e138fd00128826e5fa5bb52` |
| Napolitano et al., “Seven Wonders” | 2 | 2 | 0 | High-ionization-line AGN candidates | `a8eb5e6c2ea10e65d70d5a7cee5e9d5df4681f24f262296f6c19477faa024b31` |

## NEXUS WFSS

[Zhuang et al. (2026), Table 1](https://iopscience.iop.org/article/10.3847/1538-4357/ae3612/pdf#page=5)
lists 14 objects at `z>=4`. NX15499 falls below the cutoff at `z=2.341`
after the line was identified as He I. Appendix B confirms broad Hα in
NX12143. The authors give no masses for NX12143 or the candidates NX8933 and NX7680.

Eleven objects have Hα virial masses. The typical 0.5 dex uncertainty
is stored separately because the authors give no individual mass errors.
The revised FWHM error for NX26913 is 217.8 km/s. Column 8 measures line
flux significance within the broad FWHM.

NX10835 is the same object as the previously admitted Mascia identifier
`nexus-obs3_5105_10835`: the positions differ by 0.066 arcsec and the redshifts
by 0.001. The NEXUS mass-bearing measurement becomes preferred without deleting
the earlier candidate measurement. Consequently NEXUS adds 13 objects and 10
new plottable objects while upgrading one existing object.

## COSMOS-3D

All 13 Table 1 objects are at `z>=5` and have published asymmetric statistical
mass errors. Halpha and Hbeta calibrations remain distinct in `mbh_method`.
The source warns that scattering could bias virial masses high by 1--2 dex;
this directional caveat is recorded but is not converted into a symmetric
statistical error. A 10-arcsec coordinate/redshift search found no match in the
catalogue available before their admission.

## Seven Wonders

GHZ7 is probable because the source places it in the AGN-only CIII]/CIV
diagnostic region and reports [NeV]3346 at S/N=3. GHZ4 remains a candidate
because its spectroscopic redshift is explicitly tentative. Neither source row
publishes a canonical black-hole mass. GHZ9 is omitted from this extract because
it is already represented by the later dedicated Napolitano analysis.

The three checked-in CSV hashes and exact row counts are pinned in
`data/manual_extraction_audit.csv`; source versions and archive hashes are in
`data/source_provenance_registry.csv`.
