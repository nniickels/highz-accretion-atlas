"""Source-linked manuscript comparisons, separate from frozen catalogue admission."""
from __future__ import annotations
import json
from statistics import NormalDist
import pandas as pd
from src import models


def build_review_outputs(root, selection, offsets):
    inputs = json.loads((root/'data/publication/review_inputs.json').read_text())
    objects = pd.read_csv(root/'data/processed/v3/v3_accreting_objects.csv')
    primary = set(selection.loc[selection.publication_primary_flag, 'physical_object_id'])
    baseline = offsets.loc[offsets.mass_offset_dex.eq(0) & offsets.publication_primary_flag]
    tail = baseline.loc[baseline.required_fedd.gt(1)].copy()
    tail = tail.merge(objects[['physical_object_id', 'source_key', 'redshift', 'mbh_method',
                              'log_mbh_msun_std', 'log_mbh_err_plus_std', 'log_mbh_err_minus_std',
                              'log_mbh_systematic_dex', 'lensing_status']], on='physical_object_id', validate='one_to_one')
    lower = offsets.loc[offsets.mass_offset_dex.eq(-.5), ['physical_object_id', 'required_fedd', 'probability_gt_1']]
    tail = tail.merge(lower.rename(columns={'required_fedd':'f_minus05', 'probability_gt_1':'p_minus05'}), on='physical_object_id', validate='one_to_one')
    if set(tail.object_id) != set(inputs['targets']):
        raise AssertionError('Review notes must cover exactly the reference primary tail')
    for key in ['caveat', 'proposed_observation']:
        tail[key] = tail.object_id.map(lambda x: inputs['targets'][x][key])
    tail = tail.sort_values('required_fedd', ascending=False).reset_index(drop=True)
    # At f_Edd=1 the inverse seed mass exceeds the reference log seed by
    # exactly the downward shift in observed log mass needed to reach unity.
    tail['mass_reduction_to_f1_dex'] = models.required_seed_mass_for_growth(
        tail.log_mbh_msun_std, 1, .1, 30, tail.redshift) - 2
    for offset in (1, 2):
        tail[f'f_minus{offset}dex'] = models.required_fedd_for_seed(
            2, tail.log_mbh_msun_std-offset, .1, 30, tail.redshift)
    sources = pd.DataFrame(inputs['sources'])
    native = pd.read_csv(root/'results/v3/tables/v3_source_caveat_summary.csv')
    if set(sources.source_key) != set(native.source_key):
        raise AssertionError('Source inventory must cover every admitted source family')
    sources = sources.merge(native[['source_key','n_measurements','n_growth_eligible_measurements',
                                   'selection_channels','source_caveat_tags','source_url']], on='source_key', validate='one_to_one')
    counts = objects.loc[objects.physical_object_id.isin(primary)].groupby('source_key').size()
    sources['n_publication_primary_preferred'] = sources.source_key.map(counts).fillna(0).astype(int)
    by_name = objects.set_index('object_id')
    matched = []
    for row in inputs['dayal_comparison']['rows']:
        obj = by_name.loc[row['object_id']]
        old = float(models.required_fedd_for_seed(2, row['log_mass'], .1, 25, row['redshift']))
        revised = float(models.required_fedd_for_seed(2, obj.log_mbh_msun_std, .1, 25, obj.redshift))
        reference = float(models.required_fedd_for_seed(2, obj.log_mbh_msun_std, .1, 30, obj.redshift))
        matched.append(dict(object_id=row['object_id'], source_id=row['source_id'],
            source_url=inputs['dayal_comparison']['source_url'], locator=inputs['dayal_comparison']['locator'],
            earlier_redshift=row['redshift'], earlier_log_mass=row['log_mass'],
            current_redshift=obj.redshift, current_log_mass=obj.log_mbh_msun_std,
            earlier_inputs_z25=old, current_inputs_z25=revised, current_inputs_z30=reference,
            delta_measurement=revised-old, delta_start_time=reference-revised))
    direct = inputs['direct_mass']
    obj = by_name.loc[direct['object_id']]
    external = []
    for label, mass, sigma in [('catalogue_virial',obj.log_mbh_msun_std,obj.log_mbh_err_plus_std),
                               ('external_dynamical',direct['log_mass'],direct['sigma_dex'])]:
        coefficient = float(models.required_fedd_for_seed(2, 3, .1, 30, obj.redshift))
        # Symmetric log-mass errors: exact normal quantiles, no MC noise.
        f = float(models.required_fedd_for_seed(2, mass, .1, 30, obj.redshift))
        external.append(dict(object_id=direct['object_id'], comparison=label, redshift=obj.redshift,
            log_mass=mass, sigma_dex=sigma, required_fedd=f,
            p16=max(0,f+NormalDist().inv_cdf(.16)*sigma*coefficient),
            p84=max(0,f+NormalDist().inv_cdf(.84)*sigma*coefficient),
            probability_gt_1=NormalDist().cdf((f-1)/(sigma*coefficient)),
            source_url=obj.source_url if label=='catalogue_virial' else direct['source_url'],
            locator='Adopted catalogue row '+obj.measurement_id if label=='catalogue_virial' else direct['locator'],
            scope='Separate comparison; no replacement in primary counts'))
    scenarios = _virial_scenarios(root, inputs, by_name, offsets)
    from src.internal.calibration_sensitivity import build_calibration_sensitivity
    return {'calibration_sensitivity': build_calibration_sensitivity(tail),
            'alternative_virial_masses':pd.DataFrame(scenarios),
            'target_robustness':tail, 'source_inventory':sources,
            'matched_literature_comparison':pd.DataFrame(matched),
            'external_direct_mass_comparison':pd.DataFrame(external)}


def _virial_scenarios(root, inputs, by_name, offsets):
    """Substitute one measurement at a time without changing either sample."""
    from src.internal.assess_baccus_revision import read_published_table
    from src.internal.calibration_sensitivity import asymmetric_probability_above_threshold

    scenarios = []

    def evaluate(name, method, z, mass, plus, minus, url, locator):
        for offset in (0., -.5):
            shifted = mass + offset
            margin = float(models.required_seed_mass_for_growth(shifted, 1, .1, 30, z)) - 2
            probability = asymmetric_probability_above_threshold(margin, plus, minus, 0.)
            group = offsets.loc[offsets.mass_offset_dex.eq(offset)]
            target = group.object_id.eq(name)
            if target.sum() != 1:
                raise ValueError(f'Expected one expanded-sample measurement for {name}')
            rates = group.required_fedd.copy()
            probabilities = group.probability_gt_1.copy()
            rates.loc[target] = float(models.required_fedd_for_seed(2, shifted, .1, 30, z))
            probabilities.loc[target] = probability
            above = probabilities.ge(.95)
            scenarios.append(dict(
                object_id=name, redshift=z, method=method, log_mass=mass,
                sigma_dex=plus if plus == minus else None, err_plus_dex=plus, err_minus_dex=minus,
                mass_offset_dex=offset,
                required_fedd=rates.loc[target].item(), probability_gt_1=probability,
                primary_ge_095=int((above & group.publication_primary_flag).sum()),
                expanded_above_unity=int(rates.gt(1).sum()),
                expanded_ge_095=int(above.sum()),
                source_url=url, locator=locator))

    # Jones et al. already include calibration scatter in the quoted errors.
    alternative = inputs["alternative_virial"]
    obj = by_name.loc[alternative['object_id']]
    sigma = alternative['sigma_dex']
    for method, mass in alternative['estimates'].items():
        evaluate(obj.name, method, obj.redshift, mass, sigma, sigma,
                 alternative['source_url'], alternative['locator'])

    name = 'RUBIES-EGS-55604'
    source = pd.read_csv(root/'data/raw/kocevski25_lrd_blagn_table5_zge4_new.csv').set_index('object_id').loc[name]
    for method, mass in [('Kocevski_Hbeta_dust_corrected', source.log_mbh_msun),
                         ('Kocevski_Hbeta_uncorrected', source.log_mbh_no_dust)]:
        evaluate(name, method, source.redshift, mass, source.log_mbh_err_plus, source.log_mbh_err_minus,
                 'https://arxiv.org/html/2404.03576v3', 'Kocevski et al., Table 5, RUBIES-CEERS 55604')
    comparison = inputs['rubies_49140']
    for method, mass in comparison['estimates'].items():
        evaluate(comparison['object_id'], method, comparison['redshift'], mass,
                 comparison['sigma_dex'], comparison['sigma_dex'],
                 comparison['source_url'], comparison['locator'])

    # Use exact RUBIES programme/object IDs. Nearby EGS spectra have distinct IDs.
    baccus = read_published_table(root/'data/raw/baccus_published_table1.txt')
    for name in ('RUBIES-EGS-55604', comparison['object_id']):
        source_id = 'RUBIES_4233_' + name.rsplit('-', 1)[1]
        published = baccus.loc[source_id]
        evaluate(name, 'Baccus_Xu_Halpha', published.redshift, published.log_mbh_msun_std,
                 published.log_mbh_err_plus_std, published.log_mbh_err_minus_std,
                 'https://doi.org/10.3847/1538-4357/ae7de7', 'Baccus & Xu, Table 1, ' + source_id)
    return scenarios
