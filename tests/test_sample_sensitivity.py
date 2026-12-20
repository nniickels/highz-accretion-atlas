"""Cross-check the sample tests against the published selection and mass draws."""
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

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

    def test_source_line_measurements(self):
        for source, count in [('baccus26_nirspec_blagn', 49), ('fei26_glimpse_blagn', 10),
                              ('kocevski25_lrd_blagn', 6)]:
            actual = self.objects.loc[self.objects.source_key.eq(source)].set_index('object_id')
            raw = pd.read_csv(next((ROOT/'data/raw').glob(source+'*.csv'))).set_index('object_id')
            self.assertEqual(len(actual), count)
            ids = actual.index[actual.broad_line_species.eq('Halpha')]
            for side in ['plus', 'minus']:
                np.testing.assert_allclose(actual.loc[ids, 'halpha_broad_fwhm_err_'+side],
                                           raw.loc[ids, 'broad_fwhm_err_'+side])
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

    def test_rejects_inconsistent_mass_metadata(self):
        changed = self.objects.copy()
        changed.loc[changed.source_key.eq('fei26_glimpse_blagn'), 'log_mbh_systematic_dex'] = .5
        with self.assertRaisesRegex(ValueError, 'calibration scales'):
            build_sample_sensitivity(ROOT, changed, self.offsets)
