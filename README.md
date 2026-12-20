# High-Redshift Black Holes: Catalogue and Growth Constraints

A catalogue of literature measurements (from journal articles and preprints)
for black holes and candidates at $z \ge 4$ identified using JWST data. It
calculates growth requirements for different seed masses, starting times, and
radiative efficiencies.

**Draft manuscripts:** [Work in progress](paper/).

**Posters** · [Portrait PDF](posters/36x48.pdf) ([PowerPoint](posters/36x48.pptx)) and
[landscape PDF](posters/48x36.pdf) ([PowerPoint](posters/48x36.pptx)).

## Catalogue and key results

For a 100-solar-mass seed growing from $z=30$ at radiative efficiency 0.1
without mergers, **10 of 231 primary objects** require a lifetime-average
Eddington ratio above one at their adopted masses. Of the 218 with reported
mass errors, seven exceed one in at least 95% of draws. Five meet that
criterion after lowering all masses by 0.5 dex. Using the uncorrected Hβ mass
or the Hα mass for RUBIES-EGS-55604 reduces that count to four.
See [tests by emission line, evidence and calibration](results/v3/selected_samples/README.md#sensitivity-results).

| Find | Link |
| --- | --- |
| Compact object results, sample flags, and growth requirements | [v3 object results CSV](results/v3/tables/v3_object_results.csv) |
| Full adopted measurements and coordinates, including provisional objects | [Object catalogue CSV](data/processed/v3/v3_accreting_objects.csv) |
| All v3 measurements, including alternatives | [Measurement catalogue CSV](data/processed/v3/v3_accreting_measurements.csv) |
| Growth requirements at adopted central masses, ordered by browsing score | [v3 object ranking CSV](results/v3/tables/v3_object_point_ranking.csv) |
| Growth requirements with reported mass errors | [v3 uncertainty ranking CSV](results/v3/tables/v3_object_uncertainty_ranking.csv) |
| Highest-ranked primary-sample objects and mass-estimator caveats | [Target comparison CSV](results/v3/selected_samples/tables/target_robustness.csv) |
| Primary and expanded sample figures | [Scientific figures](results/v3/selected_samples/figures/) |

For the paper’s ranking, filter the compact results to `publication_primary_flag=True`
or `publication_exploratory_flag=True` and sort `required_fedd_seed1e2` from
highest to lowest. See [sample definitions](data/publication/README.md#sample-selection)
and [column names and units](data/README.md#columns-units-and-missing-values).

## Repository guide

- [Data](data/README.md): catalogue tables, source records, identities, and validation.
- [Results](results/README.md): growth calculations, figures, and object maps.
- [Documentation](docs/README.md): methods, assumptions, and source audits.
- [Source code](src/README.md): model and processing modules.
- [Notebooks](scripts/README.md): ordered analysis workflows.
- [Tests](tests/README.md): checks of catalogue data and calculations.

## Dataset versions

An active galactic nucleus (AGN) is identified by evidence of black-hole
accretion. The broad-line samples use masses estimated from broad emission lines.
v1–v3 are nested catalogue versions.

| Version | Scope | Measurements | Object records | Host systems |
| --- | --- | ---: | ---: | ---: |
| v1 | Original Juodzbalis et al. JADES broad-line AGN sample | 23 | 23 | 23 |
| v2 | v1 plus comparable JWST broad-line AGN measurements | 233 | 226 | 225 |
| v3 | v2 plus systems with other evidence or mass methods | 365 | 353 | 352 |

The v3 object count is provisional: three identity groups remain unresolved.

The [supplementary v4 analysis](docs/reference/pbh-growth-v4.md) uses four v3 objects to test
growth from assumed seeds, including primordial black holes. It adds no catalogue
records and does not model seed formation or population abundance.

## Getting started

Use Python 3.12 and a complete checkout; the Python package does not include
the data or results. Install the pinned Linux/macOS environment:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install --requirement requirements/notebook.txt
.venv/bin/python -m pip check
```

Use `requirements/core.txt` for catalogue calculations alone. The notebooks
and full test suite require `requirements/notebook.txt`.

Run notebooks 00–04 in [scripts/](scripts/README.md) in numerical order.
Their calculations are implemented in Python modules, so individual notebook
cells do not need to be retained between runs.

Follow [Reproducing results](docs/guides/reproducibility.md) for the complete
procedure, including separate baseline and execution copies, verification
commands, poster checks, and the optional v4 analysis. The procedure uses
`git archive HEAD`, which excludes uncommitted files.

## Sources and limits

The [source bibliography](data/sources.md) records publications and extraction
limits. [Sample rules](data/publication/README.md) select the primary and expanded
samples; [sample results](results/v3/selected_samples/README.md) contain their
tables and figures. The catalogue workflow does not require LaTeX or local
manuscript sources.

Independent checks cover all 258 numerical mass measurements and both error
bounds, all central redshifts, and all available coordinate pairs. Other fields
have partial coverage. See [validation coverage](data/validation/README.md) and
the [identity audit](docs/source-notes/redshift-identity-audit.md).

Reproducing stored results does not validate every mass estimator or make the
sample statistically complete. Growth requirements depend on the adopted
measurements and assumptions; sample counts do not establish population fractions.
See the [scientific limits](docs/reference/science-policy.md). The MIT licence
covers the code. The [Baccus & Xu table](data/raw/README.md) is under CC BY 4.0.
