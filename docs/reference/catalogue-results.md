# Catalogue result tables

These tables in `results/v3/tables/` contain the paper’s growth products and
additional catalogue summaries. Join each scenario table to the object summary or
publication selection on `physical_object_id` (many rows to one). Filter to the
desired scenarios before comparing tables. Joining all three seed masses to
all three burst rates on object ID alone gives nine rows per object (2,259
rows for 251 objects). The field availability table summarizes groups and has
no object key.

| Table | Contents |
| --- | --- |
| [v3_required_fedd_by_seed_mass.csv](../../results/v3/tables/v3_required_fedd_by_seed_mass.csv) | Required average Eddington ratio for three seed masses. |
| [v3_required_mseed_by_growth_assumption.csv](../../results/v3/tables/v3_required_mseed_by_growth_assumption.csv) | Required log seed mass at average Eddington ratios 0.3 and 1. |
| [v3_object_accretion_history.csv](../../results/v3/tables/v3_object_accretion_history.csv) | Required duty cycles at active Eddington ratios 1, 2, and 3, with no accretion between active phases. |
| [v3_all_object_compatibility.csv](../../results/v3/tables/v3_all_object_compatibility.csv) | Growth compatibility for four seed intervals under 18 growth settings. |
| [v3_object_results.csv](../../results/v3/tables/v3_object_results.csv) | One row per object: mass, errors, method, sample flags, reference growth requirements, and source notes. |
| [v3_growth_assumption_comparison.csv](../../results/v3/tables/v3_growth_assumption_comparison.csv) | Required rates for each usable mass under ten sets of assumptions. |
| [v3_field_availability.csv](../../results/v3/tables/v3_field_availability.csv) | Available and missing fields, counted by source and object class. |
| [v3_minimum_seed_mass.csv](../../results/v3/tables/v3_minimum_seed_mass.csv) | Minimum seeds across starting times, efficiencies, rate limits, and mass shifts. |

The object summary covers all catalogue records. See [sample definitions](../../data/publication/README.md#sample-selection)
for growth eligibility, paper membership and the browsing rank.

## Columns and interpretation

| Field | Meaning |
| --- | --- |
| `physical_object_id`, `measurement_id` | Object join key and adopted measurement key. See the [data fields](../../data/README.md#columns-units-and-missing-values) for source metadata. |
| `publication_primary_flag`, `publication_exploratory_flag`, `excluded_identity_flag` | Primary membership, expanded membership (including primary), and exclusion for unresolved identity. For object-level tables lacking these flags, join the [publication mask](../../results/v3/selected_samples/tables/publication_object_selection.csv). |
| `seed_mass_family`, `fedd_assumption` | Seed mass in solar masses (`1e2`, `1e4`, `1e5`) or average Eddington ratio (`0p3` = 0.3; `1` = 1). |
| `required_fedd`, `required_fedd_seed1e2` | Required lifetime-average luminosity-based Eddington ratio; dimensionless. `seed1e2` specifies a 100-solar-mass seed. |
| `required_log_mseed`, `log10_minimum_seed_central` | Base-10 logarithm of required or minimum seed mass in solar masses. |
| `burst_fedd`, `quiescent_fedd`, `burst_scenario` | Active and inactive Eddington ratios and the active-rate scenario label. |
| `required_duty_cycle_point`, `fixed_burst_scenario_feasible_point` | Required active-time fraction and whether it is at most 1. A fraction above 1 cannot be reached under the stated two-state history. |
| `reported_current_fedd`, `current_to_required_fedd_ratio` | Published instantaneous Eddington ratio and its ratio to the required lifetime average. The instantaneous value does not establish the accretion history. |
| `*_p5`, `*_p16`, `*_p50`, `*_p84`, `*_p95` | Percentiles of the result across mass draws. `point` or `central` uses the adopted central mass. |
| `prob_*_gt_1`, `fraction_mass_draws_within_eddington_cap` | Fractions of mass draws exceeding 1 or satisfying the stated growth cap. Values lie in [0, 1] and depend on the fixed growth assumptions. |
| `reported_mass_errors_sampled`, `n_samples`, `n_mass_draws`, `random_seed` | Whether reported mass errors were sampled, the configured draw count, and the random seed. |
| `seed_model`, `spin_case`, `merger_case`, `f_edd_avg` | Seed interval, efficiency prescription, merger multiplier, and fixed mean rate for a compatibility check. See the [models](model-menu.md). |
| `compatible`, `status` | Whether the required seed lies in the selected interval. Interpret the boolean only when `status=calculated`; `missing_numeric_mbh` denotes an unavailable calculation. |
| `scenario`, `mass_offset_dex`, `central_status` | Growth-assumption label, imposed log-mass shift, and result: `within_zero_to_one`, `requires_mean_above_one`, or `seed_exceeds_target`. The last status cannot be interpreted as successful growth at zero rate. |
| `z_seed`, `z_accretion`, `epsilon`, `merger_boost`, `fedd_cap`, `growth_time_gyr` | Growth starting redshift, radiative efficiency, mass multiplier from mergers, mean Eddington-ratio cap, and available time in Gyr. |

In both point and uncertainty rankings, `required_fedd_seed1e2` uses the
adopted central mass. Ties in the uncertainty score favour higher sampled
medians (`required_fedd_seed1e2_p50`), then higher redshifts, then ascending
`ranking_id`.

When `reported_mass_errors_sampled=False`, the uncertainty rankings and
duty-cycle tables repeat the central estimate in the percentile columns.
Probabilities and uncertainty ranks are blank.

All rates, fractions, efficiencies, and redshifts are dimensionless. Log-mass
shifts and errors are in dex. Blank numeric values are missing, not zero.
Navigation ranks and follow-up scores use chosen weights; they are not
probabilities or the paper’s ordering by required rate. See the
[ranking policy](science-policy.md#samples-identities-and-ranks) and
[browsing score](../guides/catalogue-navigation-score.md).

## Assumptions

[catalogue_growth_comparisons.json](../../data/scenarios/catalogue_growth_comparisons.json)
records the settings. The reference is a 100-solar-mass seed, starting redshift
30, efficiency 0.1, and no merger boost.

The rate, seed-mass, and duty-cycle tables fix starting redshift 30, efficiency
0.1, and no mergers. Duty cycles use a 100-solar-mass seed.
Compatibility checks instead vary the spin-dependent efficiency prescription,
merger multiplier, fixed mean rate, and seed interval. See the
[model guide](model-menu.md).

The comparison changes one assumption at a time: seed masses of 10³, 10⁴,
or 10⁵ solar masses; starting redshift 20; non-spinning efficiency 0.05719;
or mass shifts of ±0.3 and ±0.5 dex. It uses the catalogue’s matter-plus-Lambda
cosmology. `required_fedd` is clipped at zero to match existing results;
`central_status` marks seeds that exceed the final mass as unsuccessful.

Minimum seeds use starting redshifts 30, 100, and 3400; efficiencies 0.1 and
0.05719; rate limits 0.3, 1, and 2; and mass shifts 0 and ±0.5 dex.
This table includes radiation in cosmic ages and assumes no mergers.

By default, both growth tables reuse the catalogue’s 10,000 mass-error draws
with random seed 20260808.
The draws are stable per object and shared across assumptions. Missing errors
give point results only; intervals and sampled fractions remain blank.
Separate calibration scatter is not added. v4 retains its original random
streams, so its central minimum seeds agree while sampled percentiles may differ.

Availability counts distinguish measurements from adopted object records.
Each fraction uses all rows in its group as the denominator. Source groups
use that row’s source; object groups therefore describe preferred measurements.
Mass-error coverage requires a mass and at least one reported error. Host-mass
upper limits are counted separately from measured masses. Coordinates require
both right ascension and declination.

## Generate and verify

Notebook 01 generates the science tables. Notebook 03 generates the
compatibility table and object maps. To rebuild these v3 tables from a complete
checkout after [setup](../../README.md#getting-started), run the following.

```bash
.venv/bin/python -m src.internal.generate_science v3
.venv/bin/python -m src.internal.generate_atlas v3
.venv/bin/python -m src.internal.verify_versions
```

The verifier rebuilds the tables from catalogue inputs and settings. The v3
manifest records their hashes and the relevant code, settings, and sample-rule
hashes.
