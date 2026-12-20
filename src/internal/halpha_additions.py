"""Adopt published Hα masses for objects absent from the earlier catalogue."""

import numpy as np

CARNALL = "carnall23_gs9209"
AKINS = "akins25_cos66964"
ZHANG = "zhang26_goods_n"


def log_interval(mass, minus, plus):
    """Convert a linear central value and its endpoint distances to dex."""
    if not 0 < minus < mass or plus <= 0:
        raise ValueError("Mass interval must have positive lower endpoint and errors")
    return (
        np.log10(mass),
        np.log10(mass / (mass - minus)),
        np.log10((mass + plus) / mass),
    )


def sexagesimal(value, *, ra=False):
    first, minutes, seconds = map(float, value.split(":"))
    sign = -1 if value.startswith("-") else 1
    return sign * (abs(first) + minutes / 60 + seconds / 3600) * (15 if ra else 1)


def halpha_records(inputs):
    registry = inputs["halpha_registry_expansion"].set_index("provenance_id")
    for key, field, survey, basis, caveats in [
        (
            CARNALL,
            "GOODS-S",
            "GO-2285",
            "NIRSpec resolves a 10300 km/s Halpha component in a quiescent galaxy.",
            "combined_halpha_flux;host_dispersion_not_adopted",
        ),
        (
            AKINS,
            "COSMOS",
            "DDT-6585",
            "Broad Halpha and weak broad Hbeta indicate a dust-obscured broad-line region.",
            "dust_corrected_broad_halpha;weak_broad_hbeta",
        ),
        (
            ZHANG,
            "GOODS-N",
            "CONGRESS/FRESCO",
            "Broad Halpha satisfies the grism selection. Without a narrow [O III] comparison, outflows remain possible.",
            "no_oiii_width_control;outflow_ambiguity",
        ),
    ]:
        source = registry.loc[key + "_primary"]
        meta = dict(
            survey=survey,
            field=field,
            basis=basis,
            caveats=caveats,
            version=source.source_paper_version,
            url=source.source_url,
            doi=source.source_doi,
            archive=source.source_archive_url,
            sha=source.source_archive_sha256,
            status=source.evidence_status,
            locator=source.notes,
            date=source.catalogue_extraction_date,
        )
        for r in inputs[key + "_expansion"].itertuples(index=False):
            extra = dict(
                selection_channel="broad_halpha",
                selection_channels="broad_halpha",
                selection_criteria="JWST broad Halpha detection with a published virial mass",
                broad_line_species="Halpha",
                mbh_method="single-epoch-virial-halpha-"
                + ("reines2013" if key == ZHANG else "greeneho2005"),
                halpha_broad_fwhm_km_s=r.fwhm,
                fwhm_instrument_corrected_flag=True if key == AKINS else np.nan,
                lensing_provenance="Field source with no reported magnification.",
                preferred_measurement_reason="Only admitted measurement.",
                match_reference="Halpha extraction notes and redshift identity checks",
                lrd_flag=True if key == AKINS else np.nan,
                lrd_definition="Akins et al. classification" if key == AKINS else "",
                dust_correction_applied_flag=True if key == AKINS else np.nan,
            )
            if key == ZHANG:
                ra, dec = r.ra_deg, r.dec_deg
                extra.update(
                    survey="CONGRESS" if r.redshift < 5 else "FRESCO",
                    selection_criteria="Compact F444W source with broad Halpha S/N > 3 and FWHM > 1000 km/s",
                    halpha_lum_broad_1e42=r.lha_1e42,
                    halpha_lum_broad_err_plus=r.lha_err,
                    halpha_lum_broad_err_minus=r.lha_err,
                )
                lum, low, high = log_interval(r.lbol_1e44, r.lbol_err, r.lbol_err)
                lum += 44
            else:
                ra, dec = sexagesimal(r.ra, ra=True), sexagesimal(r.dec)
                extra.update(published_ra=r.ra, published_dec=r.dec)
            if key == CARNALL:
                coords = registry.loc[key + "_position"]
                extra.update(
                    selection_channels="broad_halpha;host_selected",
                    coordinate_source_table=coords.notes,
                    coordinate_source_paper_version=coords.source_paper_version,
                    coordinate_source_url=coords.source_url,
                    coordinate_source_archive_url=coords.source_archive_url,
                    coordinate_source_archive_sha256=coords.source_archive_sha256,
                )
            if key == AKINS:
                mass = log_interval(
                    r.mbh_1e7 * 1e7, r.mbh_minus * 1e7, r.mbh_plus * 1e7
                )
                width = r.fwhm, r.width_minus, r.width_plus
                lum, low, high = r.log_lbol, r.lbol_minus, r.lbol_plus
                host = log_interval(
                    r.mstar_1e8 * 1e8, r.mstar_minus * 1e8, r.mstar_plus * 1e8
                )
                method = "unobscured_galaxy_plus_obscured_AGN_SED"
                extra.update(
                    edd_ratio_std=r.edd_ratio,
                    missing_edd_ratio_flag=False,
                    edd_ratio_method="source_Halpha_bolometric_luminosity_and_mass",
                )
            else:
                mass = r.log_mbh, r.mbh_err, r.mbh_err
                width = r.fwhm, r.fwhm_err, r.fwhm_err
                host = r.log_mstar, r.mstar_err, r.mstar_err
                method = "Bagpipes" if key == CARNALL else "Prospector"
            extra.update(
                log_mstar_msun_std=host[0],
                log_mstar_err_plus_std=host[2],
                log_mstar_err_minus_std=host[1],
                log_mstar_err_plus=host[2],
                log_mstar_err_minus=host[1],
                missing_mstar_flag=False,
                host_property_scope="object_specific",
                mstar_method=method,
            )
            if key != CARNALL:
                extra.update(
                    log_lbol_erg_s_std=lum,
                    log_lbol_err_minus_std=low,
                    log_lbol_err_plus_std=high,
                    log_lbol_err_minus=low,
                    log_lbol_err_plus=high,
                    missing_lbol_flag=False,
                    lbol_method="source_broad_Halpha_bolometric_correction",
                )
            extra.update(
                halpha_broad_fwhm_err_minus=width[1],
                halpha_broad_fwhm_err_plus=width[2],
            )
            yield dict(
                source_key=key,
                object_id=r.object_id,
                aliases=r.object_id,
                measurement_id=r.object_id + "_" + key.split("_")[0],
                redshift=r.redshift,
                redshift_err=getattr(r, "redshift_err", np.nan),
                ra_deg=ra,
                dec_deg=dec,
                mass=mass,
                width=width,
                lensing="not_reported",
                mu=np.nan,
                uncertainty="propagated_errors"
                if key == ZHANG
                else "source_reported_interval",
                phenotype="lrd" if key == AKINS else "compact" if key == ZHANG else "",
                meta=meta,
                extra=extra,
            )
