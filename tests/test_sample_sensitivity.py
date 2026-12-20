"""Cross-check the sample tests against the published selection and mass draws."""
import unittest
from io import StringIO
from pathlib import Path

import numpy as np
import pandas as pd

from src.mass_systematics import load_mass_method_registry
from src.internal.sample_sensitivity import build_sample_sensitivity


ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT/'results/v3/selected_samples/tables'


class SampleSensitivityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.objects = pd.read_csv(ROOT/'data/processed/v3/v3_accreting_objects.csv')
        cls.offsets = pd.read_csv(TABLES/'mass_offset_object_sensitivity.csv')
        cls.outputs = build_sample_sensitivity(ROOT, cls.objects, cls.offsets)

    def test_line_counts_and_shared_bias(self):
        lines = self.outputs['balmer_sensitivity']
        full = lines[lines.scope.eq('primary')]
        baseline = full[full.mass_offset_dex.eq(0)].set_index('line_species')
        self.assertEqual(baseline.n_objects.to_dict(), {'Halpha': 224, 'Hbeta': 7})
        self.assertEqual(baseline.above_unity.to_dict(), {'Halpha': 3, 'Hbeta': 7})
        overlap = lines[lines.scope.eq('overlap') & lines.mass_offset_dex.eq(0)]
        self.assertEqual(overlap.set_index('line_species').n_objects.to_dict(),
                         {'Halpha': 5, 'Hbeta': 2})
        totals = pd.read_csv(TABLES/'mass_offset_sensitivity.csv')
        totals = totals[totals['sample'].eq('primary')].set_index('mass_offset_dex')
        for field in ['n_objects', 'n_reported_errors', 'above_unity', 'probability_ge_095']:
            np.testing.assert_array_equal(full.groupby('mass_offset_dex')[field].sum(), totals[field])
        for line in full.itertuples():
            other = baseline.drop(line.line_species).iloc[0]
            self.assertEqual(line.both_lines_above_unity, line.above_unity + other.above_unity)
            self.assertEqual(line.both_lines_probability_ge_095,
                             line.probability_ge_095 + other.probability_ge_095)

    def test_skyfire_evidence_caveats(self):
        sky = self.objects.loc[self.objects.source_key.eq('skyfire26_ceers_blagn')].set_index('object_id')
        absorption = sky.loc['SKYFIRE-23289']
        self.assertEqual(absorption.source_caveat_tags, 'balmer_absorption')
        self.assertEqual(absorption.halpha_absorption_fit_flag, True)
        flagged = sky.loc[sky.source_caveat_tags.eq('tabulated_broad_flux_over_error_below_5')]
        ratios = {'SKYFIRE-530722': 3.09 / 1.09, 'SKYFIRE-534080': 0.72 / 0.15}
        self.assertEqual(set(flagged.index), set(ratios))
        for name, ratio in ratios.items():
            row = flagged.loc[name]
            self.assertIn(f'{ratio:.2f}', row.evidence_status_basis)
            self.assertIn('Section IV', row.evidence_status_basis)
            self.assertTrue(pd.isna(row.halpha_broad_snr))
        self.assertTrue(sky.evidence_status.eq('secure').all())

    def test_source_line_measurements(self):
        paths = pd.read_csv(ROOT/'data/manual_extraction_audit.csv').set_index('source_keys').raw_path
        for source, count in [('baccus26_nirspec_blagn', 49), ('fei26_glimpse_blagn', 10),
                              ('kocevski25_lrd_blagn', 6), ('skyfire26_ceers_blagn', 22),
                              ('killi24_j0647_lrd_blagn', 1)]:
            actual = self.objects.loc[self.objects.source_key.eq(source)].set_index('object_id')
            raw = pd.read_csv(ROOT/paths.loc[source]).set_index('object_id')
            self.assertEqual(len(actual), count)
            ids = actual.index[actual.broad_line_species.eq('Halpha')]
            for side in ['plus', 'minus']:
                np.testing.assert_allclose(actual.loc[ids, 'halpha_broad_fwhm_err_'+side],
                                           raw.loc[ids, 'broad_fwhm_err_'+side])
            if source.startswith('skyfire'):
                self.assertTrue(actual.dust_correction_applied_flag.eq(False).all())
                np.testing.assert_allclose(actual.halpha_flux_broad_1e18_erg_s_cm2,
                                           raw.loc[ids, 'halpha_flux_broad_1e18_erg_s_cm2'])
                for side in ['plus', 'minus']:
                    np.testing.assert_allclose(actual['halpha_flux_broad_err_'+side],
                                               raw.loc[ids, 'halpha_flux_broad_err'])
            if source.startswith('fei'):
                np.testing.assert_allclose(actual.halpha_broad_snr, raw.loc[actual.index, 'halpha_broad_snr'])
                for key, label in [('quality_flag', 'tentative'), ('detection_evidence', 'individual_tentative')]:
                    self.assertEqual(set(actual.index[actual[key].eq(label)]), {'GLIMPSE-7404', 'GLIMPSE-38548'})
            if source.startswith('kocevski'):
                np.testing.assert_allclose(actual.av_mag, raw.loc[actual.index, 'av_mag'])
                self.assertTrue(actual.dust_correction_applied_flag.eq(True).all())

    def test_stricter_evidence(self):
        evidence = self.outputs['evidence_sensitivity']
        cuts = evidence.loc[evidence.mass_offset_dex.eq(0)].set_index('sample')
        self.assertEqual(cuts.n_objects.to_dict(), dict(primary=231, include_gs200679=232,
                         include_ceers1019=232, secure=214,
                         expanded=248))
        strict = cuts.loc['secure']
        self.assertEqual((strict.above_unity, strict.probability_ge_095, strict.n_reported_errors),
                         (10, 7, 201))
        self.assertEqual(cuts.loc['include_gs200679', 'above_unity'], 10)
        self.assertEqual(cuts.loc['include_ceers1019', 'above_unity'], 11)

    def test_calibration_coverage_and_probabilities(self):
        result = self.outputs['calibration_by_object']
        keys = ['measurement_id', 'mass_offset_dex']
        joined = result.merge(self.offsets, on=keys, validate='one_to_one')
        self.assertEqual(len(joined), 496)
        for prob in ('probability_reported_exact', 'probability_gt_1'):
            self.assertTrue(joined[prob].notna().equals(joined.reported_mass_errors_sampled))
        self.assertTrue(joined.probability_reported_exact.ge(.95).equals(joined.probability_gt_1.ge(.95)))
        self.assertTrue(joined.margin_above_critical_mass_dex.gt(0).equals(joined.required_fedd.gt(1)))
        tested = result.probability_with_calibration.notna()
        self.assertEqual(tested.sum(), 2 * 171)
        self.assertEqual((tested & result.publication_primary_flag).sum(), 2 * 162)
        self.assertFalse(tested[result.source_key.str.startswith(('juodzbalis', 'ubler', 'zhuang'))].any())
        self.assertTrue(result.loc[result.source_key.eq('fei26_glimpse_blagn'), 'added_sigma_dex'].eq(.3).all())
        original = pd.read_csv(TABLES/'calibration_sensitivity.csv')
        match = original.merge(result, on=keys, validate='one_to_one', suffixes=('_old', ''))
        self.assertEqual(len(match), 6)
        for field in ['added_sigma_dex', 'probability_reported_exact', 'probability_with_calibration']:
            np.testing.assert_allclose(match[field], match[field + '_old'], rtol=0, atol=1e-13)

    def test_calibration_included_in_reported_errors(self):
        rows = self.outputs['calibration_by_object']
        included = rows.loc[rows.scatter_test.eq('included')]
        self.assertEqual(len(included), 2 * 19)
        self.assertEqual(included.publication_primary_flag.sum(), 2 * 18)
        self.assertTrue(included.added_sigma_dex.isna().all())
        self.assertTrue(included.probability_with_calibration.isna().all())
        greene = included.loc[included.source_key.eq('greene24_uncover_blagn')]
        self.assertEqual(greene.object_id.tolist(), ['UNCOVER-20466'] * 2)
        ranking = pd.read_csv(ROOT/'results/v3/tables/v3_object_uncertainty_ranking.csv')
        selected = ranking.set_index('measurement_id').loc[rows.measurement_id.unique()]
        marked = selected.reported_mass_error_scope.eq('includes_source_calibration_scatter')
        self.assertCountEqual(selected.index[marked], included.measurement_id.unique())
        target = selected.loc['UNCOVER20466_greene24']
        self.assertEqual((target.log_mbh_sigma_minus_used, target.log_mbh_sigma_plus_used), (.42, .42))
        self.assertFalse(target.additional_systematic_scatter_added)

    def test_kocevski_scale_is_assumed(self):
        registry = load_mass_method_registry(ROOT/'data/mass_method_registry.csv')
        source = 'kocevski25_lrd_blagn'
        methods = registry.loc[registry.source_key.eq(source)]
        self.assertCountEqual(methods.line_species, ['Halpha', 'Hbeta'])
        self.assertTrue(methods.reported_systematic_dex.isna().all())
        self.assertTrue(methods.assumed_systematic_dex.eq(.5).all())
        objects = self.objects.loc[self.objects.source_key.eq(source)]
        self.assertEqual(len(objects), 6)
        self.assertTrue(objects.mbh_systematic_kind.str.startswith('assumed').all())
        rows = self.outputs['calibration_by_object']
        assumed = rows.scatter_test.eq('assumed')
        self.assertTrue(assumed.equals(rows.source_key.eq(source)))
        self.assertEqual(assumed.sum(), 12)
        self.assertTrue(rows.loc[assumed, 'added_sigma_dex'].eq(.5).all())
        primary = rows.loc[rows.publication_primary_flag & rows.mass_offset_dex.eq(0)
                           & rows.scatter_test.eq('separate')]
        self.assertEqual(len(primary), 156)
        self.assertEqual(primary.probability_reported_exact.ge(.95).sum(), 2)
        self.assertEqual(primary.probability_with_calibration.ge(.95).sum(), 0)
        registry.loc[methods.index, 'reported_systematic_dex'] = .5
        with self.assertRaisesRegex(ValueError, 'assumed scale'):
            load_mass_method_registry(StringIO(registry.to_csv(index=False)))

    def test_rejects_inconsistent_mass_metadata(self):
        changed = self.objects.copy()
        changed.loc[changed.source_key.eq('fei26_glimpse_blagn'), 'log_mbh_systematic_dex'] = .5
        with self.assertRaisesRegex(ValueError, 'calibration scales'):
            build_sample_sensitivity(ROOT, changed, self.offsets)
