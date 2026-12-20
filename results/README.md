# Results

The catalogue’s growth calculations, rankings, uncertainty estimates, and
figures are stored here. Figures use PNG.

## Catalogue outputs

The full-catalogue outputs in `v1/`, `v2/`, and `v3/` share this structure:

```text
results/<version>/
├── figures/                    summary plots
├── tables/                     growth rates, uncertainties, rankings, and audits
└── parameter_maps/
    ├── fedd_mass_maps/          Eddington ratio versus seed mass
    └── seedredshift_mass_maps/  starting redshift versus seed mass
```

v1 and v2 have growth calculations for 23 and 226 objects. v3 has 251 objects
with usable masses and 102 without. The visual-coverage table links each usable
mass to both maps and records why other objects have no calculation. Unchanged
accretion/seed maps are stored once, in their earliest version. The v3 count remains
provisional because of [unresolved identities](../docs/source-notes/redshift-identity-audit.md).

| v3 table | Contents |
| --- | --- |
| [Required accretion rates](v3/tables/v3_required_fedd_by_seed_mass.csv) | Three seed masses per usable object; 744 rows in the expanded sample. |
| [Required seed masses](v3/tables/v3_required_mseed_by_growth_assumption.csv) | Two average accretion rates per usable object; 496 expanded-sample rows. |
| [Duty cycles](v3/tables/v3_object_accretion_history.csv) | Three active accretion rates per usable object; 744 expanded-sample rows. |
| [Growth compatibility](v3/tables/v3_all_object_compatibility.csv) | 72 checks per object; 17,856 expanded-sample rows. Check `status` before interpreting `compatible`. |
| [Object results](v3/tables/v3_object_results.csv) | Masses, errors, methods, sample flags, and growth requirements for all 353 objects. |
| [Assumption comparisons](v3/tables/v3_growth_assumption_comparison.csv) | Required rates under ten sets of assumptions for 251 usable masses. |
| [Field availability](v3/tables/v3_field_availability.csv) | Available and missing fields by source and object class. |
| [Minimum seed masses](v3/tables/v3_minimum_seed_mass.csv) | Starting-time, efficiency, rate-limit, and mass-shift tests for all 251 usable masses. |
| [Follow-up priorities](v3/tables/v3_followup_priority.csv) | Heuristic recommendations and ranks; unresolved identities require review and have no numerical follow-up score or rank. |

The required-rate, required-seed, duty-cycle, and compatibility tables contain
19,840 expanded-sample rows. They also retain other catalogue records; join the [publication mask](v3/selected_samples/tables/publication_object_selection.csv)
on `physical_object_id` to select the 248 expanded objects. The
[data example](../data/README.md#example-select-the-manuscript-sample) shows the
join and how to find an object's maps.

See [settings and column definitions](../docs/reference/catalogue-results.md).
The [follow-up policy](../docs/reference/science-policy.md#follow-up-priorities)
defines the categories and scores. See [sensitivity tests](v3/selected_samples/README.md#sensitivity-results)
for counts by emission line, detection evidence and calibration treatment.

## v3 figures

Files are in `v3/figures/`. See [all figure types and previews](../docs/reference/figures.md).

| Figure | Purpose | Preview |
| --- | --- | --- |
| `v3_all_object_growth_tracks.png` | Selected growth tracks and measured masses. | <a href="v3/figures/v3_all_object_growth_tracks.png"><img src="v3/figures/v3_all_object_growth_tracks.png" height="90" alt="Selected growth tracks and measured masses."></a> |
| `v3_compatibility_summary.png` | Compatibility with fixed growth models. | <a href="v3/figures/v3_compatibility_summary.png"><img src="v3/figures/v3_compatibility_summary.png" height="90" alt="Compatibility with fixed growth models."></a> |
| `v3_monte_carlo_summary.png` | Effects of reported mass errors. | <a href="v3/figures/v3_monte_carlo_summary.png"><img src="v3/figures/v3_monte_carlo_summary.png" height="90" alt="Effects of reported mass errors."></a> |
| `v3_uncertainty_robustness.png` | Required rates and error intervals for twenty ranked objects. | <a href="v3/figures/v3_uncertainty_robustness.png"><img src="v3/figures/v3_uncertainty_robustness.png" height="90" alt="Required rates and error intervals."></a> |
| `v3_catalogue_growth_landscape.png` | Masses, redshifts, and mass availability. | <a href="v3/figures/v3_catalogue_growth_landscape.png"><img src="v3/figures/v3_catalogue_growth_landscape.png" height="90" alt="Catalogue overview."></a> |
| `v3_class_aware_growth_pressure.png` | Growth requirements by object class. | <a href="v3/figures/v3_class_aware_growth_pressure.png"><img src="v3/figures/v3_class_aware_growth_pressure.png" height="90" alt="Growth requirements by class."></a> |
| `v2_measurement_sensitivity.png` | Alternative mass estimates; unchanged in v3 and shared from v2. | <a href="v2/figures/v2_measurement_sensitivity.png"><img src="v2/figures/v2_measurement_sensitivity.png" height="90" alt="Alternative mass estimates."></a> |

## Growth assumptions

All 72 compatibility checks per object remain in
[the compatibility table](v3/tables/v3_all_object_compatibility.csv).
The selected growth tracks above and [v4 figures](v4/README.md) show the comparisons
without the crowded 72-track variants.

## Selected samples and v4

- [Primary and expanded samples](v3/selected_samples/README.md): the 231-object primary and
  248-object expanded samples.
- [v4 growth tests](v4/README.md): minimum seed masses, starting-time tests,
  and required accretion rates for four v3 objects. Cosmic ages include radiation.

`results_inventory.csv` lists file sizes and hashes. See the
[reproduction guide](../docs/guides/reproducibility.md) for rebuild and verification commands.

## Scientific edition comparison

[Edition comparison](catalogue_edition_comparison.csv) compares the current sample
with `8428747`. Changes include [eleven Hα additions](../docs/source-notes/halpha-extraction-notes.md),
the revised NEXUS redshift cut, two GLASS lensing corrections and the
reclassification of CEERS-1019.
[Alternative mass estimates](v3/tables/v3_admission_source_model_sensitivity.csv)
compare CAPERS dust assumptions and J1007 masses with and without dust correction.
