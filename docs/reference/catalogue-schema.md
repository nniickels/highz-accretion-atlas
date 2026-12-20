# Catalogue schema and eligibility

The measurement schema is shared across v1, v2, and v3. The
[data field guide](../../data/README.md#columns-units-and-missing-values) explains
column names and units. Counts belong to the [version guide](../guides/versioning.md).

## Classification fields

AGN, broad-line AGN, quasars, and little red dots (LRDs) are not interchangeable.
Canonical rows separately record:

- `object_class` and `spectroscopic_type`;
- `evidence_status`: `secure`, `probable`, `candidate`, or `disputed`, with a basis;
- selection channels and phenotype tags, including `lrd`;
- lensing status and correction provenance;
- mass method, reported errors, additional method systematics, and comparability;
- identity decisions and numerical/primary growth eligibility with reasons.

Classes include broad-line AGN and narrow-line, high-ionization, photometric,
and X-ray candidates. Lensing and LRD phenotype are independent of object class.
Evidence grades refer to accretion. `secure` denotes a well-supported
individual identification, `probable` a favoured but uncertain
interpretation, `candidate` a plausible identification with limited support or
a competing explanation, and `disputed` a challenged identification.
The row gives the reason in `evidence_status_basis`. `quality_flag` describes
the source measurement and can differ from the evidence grade.

Mass-comparability groups distinguish Balmer and UV single-epoch virial masses,
direct methods, proxies or assumed-Eddington estimates, and missing numeric masses.
Upper limits and indirect mass ranges are excluded from growth calculations.
Eight objects have `conditional_mass_flag=True` because the origin of their
broad lines is uncertain. Their virial masses enter the expanded sample only.

## Preferred measurements and object aggregation

Each physical object has exactly one preferred measurement. That row controls
its canonical evidence and mass status. The object table retains all linked
measurement IDs, source keys, evidence statuses and evidence bases in
`available_measurement_ids`, `available_source_keys`,
`all_measurement_evidence_statuses`, and `all_measurement_evidence_status_bases`.
`object_evidence_aggregation_policy` records how the preferred row is used.
Alternate measurements remain visible without adding independent objects.

## Growth eligibility and publication selection

The [sample definitions](../../data/publication/README.md#sample-selection)
list the eligibility flags and the paper’s additional exclusions.
`primary_mass_comparison_flag` describes method comparability alone.
Independent [identity checks](../source-notes/redshift-identity-audit.md)
can flag records that passed catalogue assembly.

`scientific_identity_status` records that independent audit separately from
assembly status. It is `unresolved` for open groups and `no_open_issue_recorded`
otherwise; the latter does not certify uniqueness. `scientific_identity_issue_group`
identifies each open group and propagates to every linked measurement.

Source-reported errors can already include calibration terms. These are retained
once; additional method systematics remain separate unless a sensitivity test
explicitly applies them. Missing errors do not imply exact masses.

## Catalogue checks

Included sources have source/version provenance, explicit missingness
and uncertainty semantics, reviewed cross-source identities and host assignments,
and source-specific observables. Validation checks:

1. unique measurement IDs and exactly one preferred measurement per object;
2. controlled class, evidence, lensing, and mass-comparability values;
3. nonempty bases for candidate, disputed, conditional, and excluded records;
4. source-reported errors and separate additional-systematic fields;
5. measurement/object/host links, nested v1 < v2 < v3 membership, and cardinalities;
6. source caveats and exclusions in generated results.

Run `.venv/bin/python -m src.internal.verify_versions` from the repository root
to check these requirements after [setup](../../README.md#getting-started).
