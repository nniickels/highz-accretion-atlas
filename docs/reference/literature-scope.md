# Literature scope and cutoff

The literature cutoff for v1–v3 is **3 September 2026**. Coverage is
incomplete. [GS-9209, COS-66964 and nine GOODS-N emitters](../source-notes/halpha-extraction-notes.md)
enter v2 and v3 from studies available by the cutoff.

## Inclusion criteria

The catalogue covers black holes and candidates at $z \geq 4$. JWST data
must have first revealed evidence of accretion or been essential to linking
a detection at another wavelength to the high-redshift galaxy. Legacy
ground-selected quasars are outside this scope.

Measurements qualify if a journal article or preprint explicitly reports
them in a table, abstract or body text. Each value must be traceable to a
specific object and passage or table entry in a stable source version.

New source families must add at least one object. For known objects we retain
alternative estimates as comparisons unless a source corrects an identification
or supplies a missing correction, such as a lensing magnification. The adopted
values must be available by the cutoff. Later publication details can change
without changing the measurement version.

Admission requires a record of the evidence for accretion, any mass
estimator, reported uncertainties, lensing corrections, missing values
and unit conversions.
[Independent checks](../../data/validation/README.md) cover redshifts,
available coordinates, numerical black-hole masses and their error bounds.
[Identity and host checks](../source-notes/redshift-identity-audit.md)
address possible overlaps between studies.

The [source registry](../../data/source_provenance_registry.csv) lists the
included studies by source family. See the [version guide](../guides/versioning.md)
for catalogue membership and the [sample criteria](../../data/publication/README.md#sample-selection)
for growth calculations and manuscript samples.

RUBIES-EGS-966323 (CEERS-9083, z ≈ 8.35) is an example of a pre-cutoff
object absent from v1–v3. [Wang et al., Figure 8](https://arxiv.org/html/2405.01473v2)
plot model-dependent black-hole masses and flag the broad component as ambiguous.
[Hviding et al., Figure 2 and Table A.1](https://arxiv.org/pdf/2506.05459#page=6)
detect broad Hβ in a joint fit and report its width. We did not estimate a
mass from the plot or convert the width into a new virial mass.

## Considered but not admitted by the cutoff

| Source | Status in v3 | Reason |
| --- | --- | --- |
| [Zhou et al., A2744-z7DLA](https://arxiv.org/html/2601.11125v1) | no additional object or adopted mass | The position and redshift match `uncover_2561_11254` within 0.15 arcsec and 0.007. Table 1 gives a magnification of 2.26, but the text around Eq. 1 does not specify whether the mass includes this correction. |
| Juodzbalis et al. (2026), *A direct black-hole mass measurement in a little red dot at high redshift*, DOI `10.1038/s41586-026-10579-4` | external comparison only | The source is A2744-QSO1, already represented in v2/v3. Its pinned v2 archive reports a preferred direct MOKA3D mass of log(MBH/Msun)=7.7+/-0.3 plus an inclination-free lower-limit result. This method differs from the catalogue's adopted virial estimate. |
| [Jones et al., UNCOVER-20466](https://arxiv.org/html/2509.20455v2) | external comparison only | Table 3 gives three alternative virial estimates for the same object. The [mass-shift test](../../results/v3/selected_samples/tables/alternative_virial_masses.csv) holds redshift fixed. |
| Jin et al., J0226 JWST BLAGN sample | screened, no new membership | All four physical objects are represented by admitted Baccus rows, so adding the dataset would not contribute a new candidate. |
| Baccus GLIMPSE, MACS0416, and MACS1149 cluster-field rows without published magnifications | source-local exclusions | Thirteen otherwise-new Baccus objects lack source-published lensing corrections. Three GLIMPSE objects enter independently through Fei with explicit corrections; the remaining ten are not admitted as comparable mass points. |

## Families added on 17 October 2026

| Admitted family | Placement | Reason |
| --- | --- | --- |
| Taylor CAPERS-LRD-z9, arXiv:2505.04609v4 | v2 and v3 | New object with source-canonical broad-Hbeta virial mass |
| Tripodi CANUCS-LRD-z8.6, published 19 November 2025 | v2 and v3 | New object with lens-corrected Balmer virial mass |
| Schindler J1007_AGN, published 17 September 2025 | v2 and v3 | New object; conservative observed Balmer baseline, correlated dust alternative retained |
| Takechi MACS0416-Y1, arXiv:2605.14922v1 | v2 and v3 | New candidate with lens-corrected Balmer mass; expanded-only inference |
| Fudamoto SAPPHIRES ID-8760, arXiv:2503.15597v1 | v3 only | New tentative LRD/AGN without a published numerical BH mass |

Each family above contributes one physical object.
Morishita arXiv:2508.01372v2 provides additional CANUCS evidence:
it removes the v1 mass calculation and reuses Tripodi's mass, so it supplies no
independent mass measurement. The source notes record exclusions, model
alternatives, and missing values. SAPPHIRES's unidentified foreground contaminant
remains a caveat; no object match is assigned. Three other identity groups remain
unresolved.

Current dataset membership and counts are described in
[`../guides/versioning.md`](../guides/versioning.md), with source-specific
extraction decisions in [`../source-notes/`](../source-notes/).

## External A2744-QSO1 comparison

The direct estimate is evaluated as an external, fixed-assumption comparison in
[`external_direct_mass_comparison.csv`](../../results/v3/selected_samples/tables/external_direct_mass_comparison.csv).
It neither adds an object nor replaces the canonical virial measurement. Its
interval crosses the reference growth threshold, showing the sensitivity of
the result to the mass estimator.

The Baccus revision test substitutes 44 exact ID matches. A
[separate comparison](../../results/v3/selected_samples/tables/alternative_virial_masses.csv)
tests the published Hα mass for `RUBIES_4233_55604` against the dust-corrected
and uncorrected Hβ masses for the same object, RUBIES-EGS-55604.
