"""Check complete diagnostics and distinguish assembly from scientific identity."""
from pathlib import Path
import unittest

import numpy as np
import pandas as pd

from src.catalogue_quality import (annotate_scientific_identity, JADES_PROVENANCE_FIELDS,
                                   normalize_boolean_flags)
from src.internal.process_catalogues import build_versions
from src.internal.publication_selection import build_publication_membership
from src.standardize_data import add_eddington_ratio_consistency


ROOT = Path(__file__).resolve().parents[1]


class CatalogueQualityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.versions = build_versions()

    def test_thrils_table_discrepancies_preserve_published_mass(self):
        for version in ('v2', 'v3'):
            rows = self.versions[version]['measurements'].set_index('object_id')
            self.assertEqual(rows.loc['THRILS-40467', 'log_mbh_msun_std'], 7.12)
            tags = rows.loc['THRILS-40467', 'source_caveat_tags']
            self.assertIn('halpha_flux_ratio_conflicts_with_text', tags)
            self.assertIn('central_inputs_do_not_reproduce_virial_mass', tags)
            flagged = rows.source_caveat_tags.str.contains('tabulated_broad_flux_over_error_below_3', na=False)
            self.assertCountEqual(rows.index[flagged], ['THRILS-101567', 'THRILS-25501'])

    def test_consistency_uses_independent_luminosity_mass_algebra(self):
        frame = pd.DataFrame({
            'log_mbh_msun_std': [8.] * 6,
            'log_lbol_erg_s_std': [np.log10(1.26e45)] * 6,
            'edd_ratio_std': [.1, .01, 0., -1., np.nan, np.inf],
        })
        result = add_eddington_ratio_consistency(frame)
        pd.testing.assert_frame_equal(result[frame.columns], frame)
        self.assertAlmostEqual(result.loc[0, 'edd_ratio_from_mbh_lbol'], .1)
        self.assertAlmostEqual(result.loc[1, 'edd_ratio_log_residual_dex'], -1)
        self.assertEqual(result.edd_ratio_consistency_flag.tolist(),
                         ['consistent', 'inconsistent'] + ['not_evaluable'] * 4)
        self.assertTrue(result.loc[2:, 'edd_ratio_log_residual_dex'].isna().all())

    def test_boolean_normalization_preserves_false_unknown_and_categorical_labels(self):
        frame = pd.DataFrame({'lrd_flag': ['1.0', '0.0', 'True', 'False', None],
                              'quality_flag': ['secure'] * 5,
                              'edd_ratio_consistency_flag': ['not_evaluable'] * 5})
        result = normalize_boolean_flags(frame)
        self.assertEqual(result.lrd_flag.iloc[:4].tolist(), [True, False, True, False])
        self.assertTrue(pd.isna(result.lrd_flag.iloc[4]))
        pd.testing.assert_frame_equal(result[frame.columns[1:]], frame[frame.columns[1:]])
        with self.assertRaisesRegex(ValueError, 'Invalid boolean flag'):
            normalize_boolean_flags(pd.DataFrame({'lrd_flag': ['unrecognised']}))

    def test_current_preference_reasons_do_not_claim_singletons_with_alternatives(self):
        for products in self.versions.values():
            measurements = products['measurements']
            multiple = measurements.groupby('physical_object_id').measurement_id.transform('size').gt(1)
            preferred = measurements.loc[multiple & measurements.preferred_measurement_flag]
            self.assertFalse(preferred.preferred_measurement_reason.str.startswith('only ').any())

    def test_lrd_aggregation_respects_false_and_missing_flags(self):
        for products in self.versions.values():
            measurements = products['measurements']
            objects = products['objects'].set_index('physical_object_id')
            for oid, group in measurements.groupby('physical_object_id'):
                known = group.lrd_flag.dropna()
                actual = objects.loc[oid, 'lrd_flag']
                if known.empty:
                    self.assertTrue(pd.isna(actual))
                else:
                    self.assertEqual(actual, bool(known.any()))
            for frame in (measurements, objects):
                for field in frame:
                    if field.endswith('_flag') and field not in {'quality_flag', 'edd_ratio_consistency_flag'}:
                        self.assertTrue(str(frame[field].dtype) in {'bool', 'boolean'}, field)

    def test_halpha_sources_and_logarithmic_endpoints(self):
        families = {"carnall23_gs9209": 1, "akins25_cos66964": 1, "zhang26_goods_n": 9}
        for version in ("v2", "v3"):
            rows = self.versions[version]["measurements"]
            added = rows[rows.source_key.isin(families)].set_index("object_id")
            self.assertEqual(added.source_key.value_counts().to_dict(), families)
            self.assertTrue(added.physical_object_id.is_unique)
            self.assertTrue(added.primary_growth_ranking_flag.all())
            self.assertTrue(added.broad_line_species.eq("Halpha").all())
            goods = added[added.source_key.eq("zhang26_goods_n")]
            self.assertTrue(goods.evidence_status.eq("probable").all())
            self.assertEqual(added.loc["GS-9209", "log_mbh_msun_std"], 8.7)
            cos = added.loc["COS-66964"]
            mass = cos.log_mbh_msun_std
            np.testing.assert_allclose(
                10 ** np.array([mass - cos.log_mbh_err_minus_std, mass,
                                mass + cos.log_mbh_err_plus_std]),
                [1.2e7, 1.9e7, 3.5e7],
            )

    def test_external_halpha_matches_do_not_add_measurements(self):
        v3 = self.versions["v3"]
        audit = v3["external_literature_identity_audit"].set_index("literature_alias")
        goods = audit.loc[audit.index.str.startswith("GN-")]
        self.assertEqual(len(goods), 8)
        self.assertTrue(goods.identity_disposition.eq("same_physical_object").all())
        dla = audit.loc["A2744-z7DLA"]
        self.assertEqual(dla.object_id, "uncover_2561_11254")
        self.assertEqual(dla.identity_disposition, "probable_match")
        rows = v3["measurements"].set_index("measurement_id")
        self.assertFalse(rows.loc[dla.measurement_id, "growth_ranking_eligible_flag"])
        self.assertFalse(rows.object_id.isin([*goods.index, "A2744-z7DLA"]).any())

    def test_all_evaluable_measurements_and_objects_are_assessed(self):
        for name, count in [('measurements', 101), ('objects', 96)]:
            frame = self.versions['v3'][name]
            valid = (frame.log_mbh_msun_std.notna() & frame.log_lbol_erg_s_std.notna()
                     & frame.edd_ratio_std.gt(0))
            self.assertEqual(int(valid.sum()), count)
            self.assertTrue(frame.loc[valid, 'edd_ratio_consistency_flag'].isin(
                ['consistent', 'inconsistent']).all())
            self.assertTrue(frame.loc[~valid, 'edd_ratio_consistency_flag'].eq('not_evaluable').all())
            self.assertEqual(frame.loc[frame.edd_ratio_consistency_flag.eq('inconsistent'),
                                       'object_id'].unique().tolist(), ['GN-11836'])

    def test_open_audit_status_survives_version_subsetting(self):
        for version, count in [('v1', 2), ('v2', 3), ('v3', 6)]:
            products = self.versions[version]
            objects = products['objects']
            self.assertEqual(int(objects.scientific_identity_status.eq('unresolved').sum()), count)
            self.assertTrue(objects.identity_resolution_status.eq('resolved').all())
            self.assertEqual(set(objects.scientific_identity_status),
                             {'unresolved', 'no_open_issue_recorded'})
            links = products['measurement_object_links'].set_index('measurement_id')
            measurements = products['measurements'].set_index('measurement_id')
            pd.testing.assert_series_equal(links.scientific_identity_status.sort_index(),
                                           measurements.scientific_identity_status.sort_index())

    def test_alternates_inherit_an_objects_open_group(self):
        frame = pd.DataFrame({'measurement_id': ['a', 'b', 'alternate', 'other'],
                              'physical_object_id': ['A', 'B', 'A', 'C']})
        result = annotate_scientific_identity(frame, [{'left': 'a', 'right': 'b', 'issue_group': 'open'}])
        self.assertEqual(result.scientific_identity_status.tolist(),
                         ['unresolved'] * 3 + ['no_open_issue_recorded'])
        self.assertEqual(result.scientific_identity_issue_group.tolist(), ['open'] * 3 + [''])

    def test_unknown_or_conflicting_audit_groups_are_rejected(self):
        frame = pd.DataFrame({'measurement_id': ['a', 'b'], 'physical_object_id': ['A', 'B']})
        with self.assertRaisesRegex(ValueError, 'unknown measurement'):
            annotate_scientific_identity(frame, [{'left': 'a', 'right': 'missing', 'issue_group': 'x'}])
        with self.assertRaisesRegex(ValueError, 'Overlapping'):
            annotate_scientific_identity(frame, [
                {'left': 'a', 'right': 'b', 'issue_group': 'x'},
                {'left': 'a', 'right': 'b', 'issue_group': 'y'},
            ])

    def test_scientific_status_agrees_with_publication_exclusions(self):
        products = self.versions['v3']
        membership = build_publication_membership(
            measurements=products['measurements'], objects=products['objects'])
        status = products['objects'].set_index('physical_object_id').scientific_identity_status
        self.assertEqual(set(membership.loc[membership.excluded_identity_flag, 'physical_object_id']),
                         set(status.loc[status.eq('unresolved')].index))
        self.assertEqual((int(membership.publication_primary_flag.sum()),
                          int(membership.publication_exploratory_flag.sum())), (231, 248))
        broken = products['objects'].copy()
        broken.loc[broken.scientific_identity_status.eq('unresolved'), 'scientific_identity_status'] = 'no_open_issue_recorded'
        with self.assertRaisesRegex(AssertionError, 'scientific identity status'):
            build_publication_membership(measurements=products['measurements'], objects=broken)

    def test_jades_provenance_preserves_unknown_extraction_dates(self):
        registry = pd.read_csv(ROOT/'data/source_provenance_registry.csv').set_index('provenance_id')
        source = registry.loc['juodzbalis25_primary']
        for version, products in self.versions.items():
            rows = products['measurements'].loc[
                products['measurements'].source_key.eq('juodzbalis25_jades_blagn')]
            self.assertEqual(len(rows), 23, version)
            for field in JADES_PROVENANCE_FIELDS:
                self.assertTrue(rows[field].eq(source[field]).all(), field)
            self.assertTrue(rows.extraction_date.eq('not_recorded_in_frozen_v1_source_layer').all())
            self.assertTrue(rows.extraction_date_status.eq('not_recorded').all())


if __name__ == '__main__':
    unittest.main()
