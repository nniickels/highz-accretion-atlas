# Primary and expanded samples

The [sample definitions](../../../data/publication/README.md#sample-selection)
give the v3 membership rules and field names. The reference model starts with
100 solar masses at `z=30`, assumes radiative efficiency 0.1 and excludes mergers.

## Sensitivity results

The threshold is a required lifetime-average Eddington ratio above one.
The last column counts objects above that threshold in at least 95% of
10,000 draws from their reported mass errors. Eleven NEXUS and two GLASS masses lack individual errors.

| Primary sample | Above one at adopted mass | Above one in ≥95% of draws |
| --- | ---: | ---: |
| All | 10/231 | 7/218 |
| Hα mass | 3/224 | 1/211 |
| Hβ mass | 7/7 | 6/7 |
| Secure evidence | 10/214 | 7/201 |

**Emission line.** Median redshifts are 5.0645 for Hα and 7.646 for Hβ.
Within the shared range (`6.986 ≤ z ≤ 7.1883`), 0/5 Hα and 2/2 Hβ objects
exceed one at their adopted masses. The seven objects in this range come from different surveys,
so the effect of the mass estimator remains uncertain. Lowering Hβ masses alone
by 0.5 dex leaves six Hβ and three Hα objects above one. Lowering Hα
masses alone leaves all seven Hβ objects and no Hα objects above one.

**Detection evidence.** Adding [GS-200679](https://arxiv.org/html/2504.03551v2)
to the primary sample leaves both threshold counts unchanged.
Restricting the sample to `evidence_status=secure` also leaves both counts
unchanged. Adding [CEERS-1019](../../../data/sources.md) raises the counts
to 11/232 and 8/219. Thirteen primary objects have `halpha_broad_snr`.
NEXUS reports the signal-to-noise ratio of the total line flux within the
broad component’s FWHM, recorded as `line_flux_snr_within_broad_fwhm`.

**RUBIES-EGS-55604.** After a −0.5 dex shift, the probability of exceeding
one is above 0.999 with the [dust-corrected Hβ mass](https://arxiv.org/html/2404.03576v3),
0.819 without dust correction and below 0.001 with the
[Baccus and Xu Hα mass](https://doi.org/10.3847/1538-4357/ae7de7).
Either substitution reduces the number meeting the 95% criterion from five to four.

**UNCOVER-20466.** At `z=8.50`, the three [Jones et al. estimates](https://arxiv.org/html/2509.20455v2)
give probabilities of 0.960–0.981 after a −0.5 dex shift. Each calculation
uses the quoted 0.40 dex error, which includes calibration scatter.

**Calibration.** Among 162 primary objects with a separate calibration scale
and reported errors, three meet the 95% criterion with reported errors alone.
Only RUBIES-EGS-55604 still meets it with independent calibration scatter.
The [calibration test](#calibration-test) covers 171 objects in the expanded sample.

## Tables

| File in `tables/` | Contents |
| --- | --- |
| `publication_object_selection.csv` | Sample membership after evidence and identity exclusions. |
| `identity_exclusion_sensitivity.csv` | Effect of identity exclusions with the evidence rules held fixed. |
| `mass_offset_sensitivity.csv`, `mass_offset_object_sensitivity.csv` | Results after uniform mass shifts of −0.5, −0.3, 0, +0.3, and +0.5 dex. |
| `target_robustness.csv` | Ten primary objects above the reference threshold, with source caveats and mass-shift tests. |
| `source_inventory.csv` | Counts of measurements, eligible mass measurements, and adopted primary objects for 40 source families. |
| `matched_literature_comparison.csv` | Four named Dayal matches, separating measurement changes from starting-time changes. |
| [alternative_virial_masses.csv](tables/alternative_virial_masses.csv) | UNCOVER-20466 and RUBIES-EGS-55604 at published masses and after a −0.5 dex shift. `primary_ge_095` counts qualifying primary objects after each substitution. |
| `external_direct_mass_comparison.csv` | A2744-QSO1 virial and dynamical masses with normal log-mass error propagation. |
| `publication_baccus_revision_comparison.csv`, `publication_baccus_revision_summary.csv` | Effect of substituting published Baccus values after identity exclusions. |
| [balmer_sensitivity.csv](tables/balmer_sensitivity.csv) | One line shifted at a time. `both_lines_*` counts include the other line at its adopted masses in the same sample. |
| [evidence_sensitivity.csv](tables/evidence_sensitivity.csv) | Counts by evidence cut at 0 and −0.5 dex. Both `tested_*` columns use `n_scatter_test` as the denominator. |
| [calibration_by_object.csv](tables/calibration_by_object.csv) | Adopted estimator, evidence, calibration treatment and threshold probabilities for each expanded object at both offsets. |
| `calibration_sensitivity.csv` | Separate three-object test of added calibration scatter. |

A shift of 0.5 dex multiplies mass by about 3.2. Fixed shifts reuse the same
mass draws to test a shared bias. The Dayal comparison covers four matches.
The external dynamical mass for A2744-QSO1 leaves the catalogue mass unchanged.

## Generate and verify

From the repository root, after [setup](../../../README.md#getting-started):

```bash
.venv/bin/python -m src.internal.publication_selection --write
.venv/bin/python -m src.internal.publication_selection
.venv/bin/python -m src.internal.publication_figures
.venv/bin/python -m src.internal.publication_figures --verify
```

The first two commands write and check the tables. The next two export and
check six figures. The other two figures use `src.internal.plot_seed_timing_comparison`
and `src.internal.plot_early_start`. The [reproduction guide](../../../docs/guides/reproducibility.md)
covers notebooks 01–04, the independent baseline and comparison tolerances.

## Figure interpretation

Numerical plots use the publication samples. The coverage panel also shows
excluded identities and objects without eligible masses.

The growth-track display uses seed masses of 10², 10⁴, and 10⁵ solar masses,
four fixed efficiencies, and Eddington ratios from 0.1 to 2.0 in steps of 0.1.
For each seed/efficiency pair, it selects two ratios whose tracks pass within
0.5 dex of the most primary objects, requiring at least five objects. It uses
merger multipliers B=1 and B=2, with ties settled by median absolute residual
and then ratio. Bands connect those fixed multipliers; they are not uncertainty
intervals. Objects are not removed to improve the display, and omitted tracks
are not excluded physical histories.

The early-start comparison includes radiation in cosmic ages for both starting
redshifts, 30 and 3400. It uses H0=67.3 km/s/Mpc, Omega_m=0.315,
Omega_r=Omega_m/3401, and Omega_Lambda=1−Omega_m−Omega_r. H0 is the Hubble constant; the Omega values are the density fractions of matter,
radiation, and dark energy. The main catalogue retains the matter-plus-Lambda
approximation. Run
`.venv/bin/python -m src.internal.check_early_start` to check the 98.73 Myr time
difference, 0.858 dex mass shift at efficiency 0.1 and Eddington ratio 1, and
cosmology sensitivity. This comparison assumes growth and available gas; it does
not establish seed formation.

## Calibration test

The [mass-method registry](../../../data/mass_method_registry.csv) specifies
`scatter_test` for each source and method. Only `separate` adds independent
zero-mean Gaussian scatter, using the listed scale as a standard deviation
in dex. JADES Hα and ZS7 already include scatter (`included`). Other rows
lack a single scale (`no_single_scale`), confirmation that scatter is separate
(`unverified`), or individual errors (`missing_errors`). Their added-scatter
probabilities are blank.

The test calculates both probabilities from the same error model used for
the draws. Symmetric errors use the normal tail. Asymmetric errors with
added scatter use 96-point Gauss–Legendre integration on each side out to
ten standard deviations. The original three-object table gives the individual
error scales for RUBIES-EGS-55604, J0910_2028_12910 and J1007_AGN.
