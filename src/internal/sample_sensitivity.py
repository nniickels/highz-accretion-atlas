"""Conditional tests of line choice, detection evidence and mass calibration."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import models
from src.internal.calibration_sensitivity import asymmetric_probability_above_threshold
from src.mass_systematics import load_mass_method_registry, validate_catalogue_method_coverage


def _counts(group):
    return dict(n_objects=len(group), n_reported_errors=group.probability_gt_1.count(),
                above_unity=group.required_fedd.gt(1).sum(),
                probability_ge_095=group.probability_gt_1.ge(.95).sum())


def _balmer(primary):
    """Shift one line at a time, keeping the other at its adopted mass."""
    baseline = primary.loc[primary.mass_offset_dex.eq(0)]
    limits = baseline.groupby('line_species').redshift.agg(['min', 'max'])
    if set(limits.index) != {'Halpha', 'Hbeta'}:
        raise ValueError('The primary comparison requires both Balmer estimators only')
    low, high = limits['min'].max(), limits['max'].min()
    rows = []
    for scope, subset in [('primary', primary),
                          ('overlap', primary[primary.redshift.between(low, high)])]:
        for line, group in subset.groupby('line_species'):
            other = subset.loc[subset.line_species.ne(line) & subset.mass_offset_dex.eq(0)]
            for offset, shifted in group.groupby('mass_offset_dex'):
                rows.append(dict(scope=scope, line_species=line, mass_offset_dex=offset,
                                 z_min=shifted.redshift.min(), z_median=shifted.redshift.median(),
                                 z_max=shifted.redshift.max(), **_counts(shifted),
                                 both_lines_above_unity=shifted.required_fedd.gt(1).sum()
                                 + other.required_fedd.gt(1).sum(),
                                 both_lines_probability_ge_095=shifted.probability_gt_1.ge(.95).sum()
                                 + other.probability_gt_1.ge(.95).sum()))
    return pd.DataFrame(rows)


def _calibration(frame):
    """Test reported and assumed calibration scales separately from mass errors."""
    data = frame.loc[frame.mass_offset_dex.isin([0, -.5])].copy()
    data['margin_above_critical_mass_dex'] = models.required_seed_mass_for_growth(
        data.log_mbh_msun_std, 1, .1, 30, data.redshift) - 2 + data.mass_offset_dex
    has_errors = data.reported_mass_errors_sampled
    # Two revised GLASS masses lack errors although other rows use the same estimator.
    glass = data.measurement_id.isin(['GLASS160133_harikane23', 'GLASS150029_harikane23'])
    data.loc[glass, 'scatter_test'] = 'missing_errors'
    if not data.scatter_test.eq('missing_errors').eq(~has_errors).all():
        raise ValueError('Check reported mass errors against the calibration treatment')
    tested = data.scatter_test.isin(['separate', 'assumed'])
    scale = data.reported_systematic_dex.fillna(data.assumed_systematic_dex)
    if (scale.loc[tested].isna().any()
            or data.loc[tested, 'mbh_systematic_applied_flag'].ne(False).any()
            or not np.allclose(scale.loc[tested],
                               data.loc[tested, 'log_mbh_systematic_dex'])):
        raise ValueError('Check the separate calibration scales against the catalogue')
    data['added_sigma_dex'] = scale.where(tested)
    for column, mask, add_scatter in [('probability_reported_exact', has_errors, False),
                                      ('probability_with_calibration', tested, True)]:
        data.loc[mask, column] = [
            asymmetric_probability_above_threshold(
                row.margin_above_critical_mass_dex, row.log_mbh_err_plus_std,
                row.log_mbh_err_minus_std, row.added_sigma_dex if add_scatter else 0.)
            for row in data.loc[mask].itertuples()]
    return data


def _evidence(data):
    primary = data.loc[data.publication_primary_flag]
    secure = primary.evidence_status.eq('secure')
    with_ceers = data.publication_primary_flag | data.measurement_id.eq('CEERS1019_larson23')
    rows = []
    for cut, subset in [
        ('primary', primary),
        ('include_gs200679', data.loc[data.publication_primary_flag | data.object_id.eq('GS-200679')]),
        ('include_ceers1019', data.loc[with_ceers]),
        ('secure', primary.loc[secure]),
        ('expanded', data),
    ]:
        for offset, group in subset.groupby('mass_offset_dex'):
            tested = group.loc[group.probability_with_calibration.notna()]
            rows.append(dict(sample=cut, mass_offset_dex=offset, **_counts(group),
                             n_scatter_test=len(tested),
                             tested_reported_ge_095=tested.probability_reported_exact.ge(.95).sum(),
                             tested_with_scatter_ge_095=tested.probability_with_calibration.ge(.95).sum()))
    return pd.DataFrame(rows)


def build_sample_sensitivity(root, objects, offsets):
    keys = ['physical_object_id', 'measurement_id', 'object_id']
    fields = ['source_key', 'mbh_method', 'redshift', 'quality_flag', 'evidence_status',
              'log_mbh_msun_std', 'log_mbh_err_plus_std', 'log_mbh_err_minus_std',
              'mbh_systematic_applied_flag', 'log_mbh_systematic_dex']
    frame = offsets.merge(objects[keys + fields], on=keys, how='left', validate='many_to_one')
    registry = load_mass_method_registry(root/'data/mass_method_registry.csv')
    validate_catalogue_method_coverage(frame, registry)
    frame = frame.merge(registry, on=['source_key', 'mbh_method'], validate='many_to_one')
    if not frame.scatter_test.isin(['separate', 'assumed', 'included', 'unverified', 'no_single_scale',
                                   'missing_errors']).all():
        raise ValueError('Review the calibration treatment for every selected method')
    if len(frame) != len(offsets) or frame.duplicated(['physical_object_id', 'mass_offset_dex']).any():
        raise ValueError('Expected one reviewed mass per object and offset')
    data = _calibration(frame)
    columns = keys + ['publication_primary_flag', 'source_key', 'line_species', 'calibration_tag',
                      'redshift', 'quality_flag', 'evidence_status', 'mass_offset_dex',
                      'margin_above_critical_mass_dex', 'scatter_test', 'added_sigma_dex',
                      'probability_reported_exact', 'probability_with_calibration']
    return {'balmer_sensitivity': _balmer(frame.loc[frame.publication_primary_flag]),
            'evidence_sensitivity': _evidence(data),
            'calibration_by_object': data[columns]}
