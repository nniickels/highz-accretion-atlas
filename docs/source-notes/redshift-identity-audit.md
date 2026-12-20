# Redshift and identity audit

The 20 December 2026 checks include the [Hα additions](halpha-extraction-notes.md).

The catalogue retains 365 measurements for 353 provisional objects in 352
host systems. Of these objects, 251 have usable masses and 102 do not.
The [identity registry](../../data/assembly/reconciled_identity_pairs.json)
resolves two duplicates. Three groups remain unresolved.

## Resolved duplicates

| Group | Evidence and disposition |
| --- | --- |
| GS-30148179 / SMILES-MIRI-2743 | Source positions agree to 0.004 arcsec, z=5.922/5.920. Both measurements now share the JADES physical/host ID; the JADES mass-bearing row is preferred and SMILES SED evidence remains an alternate. |
| RUBIES-EGS-927271 / DJA-8219 | Source positions agree to 0.026 arcsec, z=6.786/6.785. Both measurements share the RUBIES physical/host ID; the mass-bearing row is preferred and the narrow-line interpretation remains an alternate. |

For RUBIES-EGS-927271, [Kocevski et al. Table 5](https://arxiv.org/html/2404.03576v3)
reports broad Hα and [Hviding et al. Table A.1](https://arxiv.org/pdf/2506.05459#page=19)
also supports broad emission. [Zhang et al. Table 1 and Section III.2](https://arxiv.org/html/2506.04350v2)
favour a single narrow component for the same object (UID-8219). The secure
grade follows the adopted Kocevski measurement.

The audit fixture records these decisions separately from the assembly registry;
verification checks their consistency. Matching thresholds for other targets were
not widened. Source observables and all numerical mass rows remain. These
two reconciliations do not change the numerical
growth sample or its headline requirements.

## Scope and evidence

- Checked all **365 admitted redshifts** against the recorded source versions.
- Checked all **338 available coordinate pairs**. The 27 rows without coordinates
  (25 Mazzolari objects, GHZ2 and MoM-BH*-1) remain explicitly missing; a sky search
  cannot establish their identity completeness.
- Checked the spectroscopic/photometric labels for all **31 mixed-sample rows**
  from SMILES and MEOW. The fixture contains **1,072 source-field expectations**,
  with source cells/excerpts, locators, URLs and archive/member hashes.
- Verified propagation through v1/v2/v3 measurements, preferred objects, aliases
  and measurement/object/host links. Cross-version aliases are retained by design.
- Independently computed great-circle separations using the haversine formula,
  scanning every measurement pair regardless of source family or redshift. Reviewed
  all **18 pairs within 2 arcsec or sharing a physical-object ID**. This deliberately
  avoids the existing incremental matcher's narrow redshift cut.
- Reviewed all **20 Mascia source rows**: eight retained new measurements, eleven
  matches to existing objects, and one scope exclusion. GS-3073 is **not ZS7**.
  Mascia's discussion cites its pre-JWST AGN identification (Grazian 2020); the
  project's JWST-essential identification rule supports a scope exclusion,
  not the previously asserted alias. The false alias explanation was corrected.

Expectations were read from primary TeX tables, independently retrieved HTML
cells, publisher tables and prior independent fixtures, not from generated
catalogue values. Numerical comparison uses absolute tolerance 1e-8 and no relative
tolerance; sexagesimal conversions and retained coordinate rounding are explicit.
The source checks concern central values and selected redshift-type labels, not
an exhaustive audit of redshift uncertainties or spectral reliability.

The JADES coordinate recheck used the current official DR3 GOODS-S v1.1 FITS
product: all 21 target positions agree. Its file hash differs from the originally
recorded v3.1.3 input, so this is an independent cross-check, not a claim that the
original archive was retrieved unchanged. GN-z11 coordinates were independently
checked against Oesch et al. (2016), ZS7 against the spectroscopic reanalysis by
Trefoloni et al. (2025), and UHZ1 against Bogdan's original sexagesimal position.
These supporting coordinate references do not replace admitted redshifts.

## Open scientific identity groups

| Group | Evidence | Unresolved question |
| --- | --- | --- |
| Baccus GDS_1210_9515 / JADES GS-8083 / Scholtz 00008083 | 0.014–0.024 arcsec; z=4.6477/4.753/4.665 | Likely duplicate missed by the delta-z cut; source target identifiers, spectra/redshift versions, and preferred mass are not reconciled. |
| JADES GS-10013704 / Scholtz 00099671 | 1.332 arcsec; delta-z=0.017 | Imaging and aperture/target definitions have not established distinct galaxies versus components/images. |
| Scholtz 00016745 / 00208643 | 0.612 arcsec; delta-z=0.008 | Imaging and aperture definitions have not established whether distinct target IDs represent distinct astrophysical objects. |

The existing CEERS repeated measurements, GS-204851/GOODS-S-13971, NX10835/Mascia,
and UHZ1 links are supported. Ren's DC_848185_a and _b remain explicitly distinct
components in a shared host. UHZ1's photometric and spectroscopic redshifts are
legitimate historical measurements, not a transcription discrepancy.

Each resolved pair includes a mass-free contextual row, so those reconciliations
change object/class/coverage counts without adding a mass or changing the
reference high-pressure tail. The Baccus group
also involves competing masses and redshifts; resolving its preferred
measurement could change object-level results.

## Executable checks

```bash
.venv/bin/python -m src.internal.verify_redshift_identity
.venv/bin/python -m src.internal.verify_redshift_identity --require-resolved
```

The first command verifies the numerical expectations and review coverage and
prints the open groups. The second is the **strict full-catalogue identity gate**
and currently fails because three groups remain open. Closure is required before
readmitting their records or claiming a final unique-object census. The
conservative manuscript excludes those records and has a separate passing
exclusion check, described below. A green regression or reproduction run is
not a claim that these groups have been resolved.

`data/validation/redshift_identity_checks.json` is pinned in the source-provenance
manifest. It records independently read source values, coordinate conventions,
archive/member hashes, and reviewed pair decisions. The
[validation guide](../../data/validation/README.md) describes source-check
coverage and limitations.

Primary references: [Mascia Table 2 and GS-3073 discussion](https://arxiv.org/html/2608.25021v1),
[official JADES DR3 coordinate catalogue](https://archive.stsci.edu/hlsps/jades/dr3/goods-s/catalogs/hlsp_jades_jwst_nirspec_goods-s_prism-line-fluxes_v1.1_catalog.fits),
[GN-z11 discovery paper](https://assets.science.nasa.gov/content/dam/science/missions/hubble/releases/2016/03/STScI-01EVSR4JPCXZB7365EVHP9905G.pdf),
[ZS7 spectroscopic reanalysis, Table 1](https://api.repository.cam.ac.uk/server/api/core/bitstreams/152489de-fd1d-4de4-b0bf-82027721d6ec/content).
Individual pair evidence is linked through the fixture's measurement source records.

## Evidence still needed

- **Baccus/JADES 8083.** [Maiolino et al., Table 1](https://ricerca.sns.it/retrieve/5197b6d9-dd15-4fa2-bd4c-85c9aec490f0/aa47640-23.pdf#page=6)
  give z=4.6482 for 8083, within 0.024 arcsec of GDS_1210_9515 at z=4.6477.
  This supports a common target. The [Baccus table comparison](../../results/v3/tables/v3_baccus_revision_comparison.csv)
  shows that the published version omits this entry. Reconciling the JADES and Scholtz redshifts
  and choosing a mass still require the target identifiers and spectra.
- **99671 / 10013704 and 16745 / 208643.** [Scholtz et al.](https://api.repository.cam.ac.uk/server/api/core/bitstreams/7d5f5d95-94f3-4ceb-925f-18abfe17f938/content#page=21) list
  separate targets in programs 1210/3215. Target IDs, line diagnostics,
  angular proximity and similar redshifts alone do not settle distinct hosts
  versus components or repeated apertures. NIRCam segmentation/cutouts and
  NIRSpec shutter footprints are needed to distinguish those possibilities.

`identity_resolution_status` records the catalogue assembly decision.
`scientific_identity_status` records the independent review. Open groups
are `unresolved`. Elsewhere, `no_open_issue_recorded` means that no conflict
has been identified. Each linked measurement carries the group identifier
`scientific_identity_issue_group`.

## Publication selection

The manuscript excludes the records in all three open groups. The mass-bearing
exclusions are GDS_1210_9515, GS-8083 and GS-10013704; the other affected records
already lack eligible masses. Their source measurements remain in the catalogue.

See [sample selection](../../data/publication/README.md#sample-selection)
for the exclusion rules and their effect on the results.
