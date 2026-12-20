# Reproducing results

Install the [pinned environment](../../README.md#getting-started) first.
Python 3.12 on Linux and macOS is supported. `requirements/core.txt` pins
numerical and rendering dependencies; `requirements/notebook.txt` adds Jupyter
and the package build tools.

## Independent comparison

Run the following from the repository root. It creates an unchanged baseline
and a separate execution copy of the same committed revision, then removes
generated outputs from the execution copy before running notebooks 00–04.
The original virtual environment supplies Python. This procedure reproduces
`HEAD`; it excludes uncommitted files.

```bash
analysis_python="$PWD/.venv/bin/python"
baseline_root="$(mktemp -d "${TMPDIR:-/tmp}/highz-catalogue-baseline.XXXXXX")"
reproduction_root="$(mktemp -d "${TMPDIR:-/tmp}/highz-catalogue-reproduction.XXXXXX")"
executed_notebooks="$(mktemp -d "${TMPDIR:-/tmp}/highz-catalogue-notebooks.XXXXXX")"
git archive HEAD | tar -x -C "$baseline_root"
cp -R "$baseline_root/." "$reproduction_root/"
export HIGHZ_BASELINE_ROOT="$baseline_root"
cd "$reproduction_root"
"$analysis_python" - <<'PY'
from pathlib import Path
from src.internal.verify_regenerated_artifacts import artifact_paths
root = Path.cwd()
for name in artifact_paths(root):
    (root / name).unlink()
PY
for notebook in scripts/0[0-4]_*.ipynb; do
  "$analysis_python" -m nbconvert --to notebook --execute \
    --ExecutePreprocessor.timeout=1800 \
    --output-dir="$executed_notebooks" "$notebook" || exit 1
done
"$analysis_python" -m src.internal.pbh_growth_v4 --verify
```

Return to the original repository root before running other commands that use
`.venv/bin/python`. Keep the baseline unchanged and `HIGHZ_BASELINE_ROOT` set to
its path throughout regeneration.

Notebook 03 compares regenerated products with the independent baseline before
refreshing [data manifests](../../data/README.md#file-manifests). A baseline must
contain the same intended paths and inputs; comparison with the execution folder
itself, including through a symlink, is rejected.

For v4, CSV serialization may differ across platforms. The independent baseline
must match the pinned input hashes; regenerated CSV values are then compared
numerically. Code and non-CSV inputs remain byte-exact.

The comparison covers canonical v1/v2/v3 catalogues, identity products, science
results, and the CSV tables and PNG figures in `results/v3/selected_samples/`:

- CSV values use the shared numerical tolerance.
- PNG dimensions and alpha must match exactly. Every RGB channel of every pixel
  may differ by at most 3 out of 255, allowing measured cross-platform rendering
  roundoff. There is no averaging, resizing or alignment. Use `--exact-pixels`
  with `src.internal.verify_regenerated_artifacts` for identical renderers.
- Canonical figures have PNG exports only. Retained PDF verification fixtures
  are compared by decoded contents, allowing compression and object numbering to differ.
- Missing or unexpected artifacts fail verification.

## Scientific checks

Run these checks from the original repository root:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover -s tests
.venv/bin/python -m src.internal.verify_manual_extractions
.venv/bin/python -m src.internal.verify_primary_source_values
.venv/bin/python -m src.internal.verify_source_provenance
.venv/bin/python -m src.internal.verify_versions
.venv/bin/python -m src.internal.pbh_growth_v4 --verify
```

`python -m src.internal.verify_versions` independently rebuilds catalogue,
science and compatibility values. `python -m src.internal.publication_selection`
checks publication membership and sensitivity tables. The publication figure
verifier checks PNG exports against newly rendered figures.

Source-value checks have the bounded coverage described in the
[validation guide](../../data/validation/README.md). Reproduction agreement is
not a substitute for independent source evidence.

The [identity verifier](../source-notes/redshift-identity-audit.md#executable-checks)
reports three unresolved groups. Its optional `--require-resolved` check currently
fails; the publication samples exclude the affected records.

## Poster checks

The [posters](../../posters/) use the current primary and expanded samples.
[Poster inputs](../../data/poster_inputs.json) identify the source tables. [Export hashes](../../data/poster_exports.json) cover both layouts.

```bash
.venv/bin/python -m src.internal.verify_poster_exports
.venv/bin/python -m src.internal.poster_figures --output-dir /tmp/highz-poster-figures
```

Poster checks cover file integrity, page size, text-character coverage, fonts,
and regenerated scientific plots. They do not replace visual inspection of
layout. PDF exports are made separately from the analysis notebooks.

## Paper figures and manuscript

The notebook workflow reproduces the numerical analysis and canonical PNG
figures. The Ap&SS paper uses different highlighted targets in two figures:

```bash
.venv/bin/python -m src.internal.apss_figures --destination /tmp/highz-paper-figures
```

This writes `growth_tracks.pdf` and `growth_boundaries.pdf`. Verify them against
the copies in the tracked general manuscript ZIP:

```bash
reference_dir="$(mktemp -d)"
unzip -j paper/early_giants_overleaf.zip figures/growth_tracks.pdf \
  figures/growth_boundaries.pdf -d "$reference_dir"
.venv/bin/python -m src.internal.apss_figures --verify --destination "$reference_dir"
```

Check the general manuscript ZIP and its PDF with:

```bash
.venv/bin/python -m src.internal.package_overleaf --verify
```

This checks stored files; it does not compile LaTeX. The tracked Ap&SS source
lacks figure, table, and class dependencies needed for compilation. Numerical
and figure reproduction do not require those local manuscript files.
