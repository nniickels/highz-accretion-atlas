# Supplementary growth tests for four v3 objects

v4 tests how early accretion would have to begin for a seed of a given mass
to reach an observed black-hole mass. It uses the growth equation in
[Dayal (2024), Section 2](https://arxiv.org/html/2407.07162v2).
For the same starting mass and accretion history, primordial black holes
(PBHs) and astrophysical seeds give identical results.

## Targets and inputs

CAPERS-LRD-z9, UNCOVER-20466 and CANUCS-LRD-z8.6 have the highest required
average Eddington ratios in the [primary sample](../../data/publication/README.md#sample-selection).
GN-z11 provides a high-redshift comparison from the expanded sample. Its mass
comes from UV lines. The other three use Balmer lines.

### Current central-mass results

The table gives minimum seed masses to the nearest solar mass. It assumes
radiative efficiency 0.1, a maximum average Eddington ratio of one and no mergers.

| Object | Growth from matter–radiation equality (`z=3400`) | Growth from `z=30` |
| --- | ---: | ---: |
| CAPERS-LRD-z9 | 1,144 | 8,243 |
| UNCOVER-20466 | 1,184 | 8,527 |
| CANUCS-LRD-z8.6 | 1,018 | 7,333 |
| GN-z11 | 267 | 1,924 |

Even with growth from equality, a 100-solar-mass seed falls short for all
four objects under these assumptions.

## Equations and interpretation

The seed mass stays constant until accretion begins. For an available time
`Delta_t=t(z_obs)-t(z_accretion)`, `t_Edd=0.45 Gyr`, constant efficiency
`epsilon` and a cap `f_cap` on the mean luminosity-based Eddington ratio,

```text
log10(M_seed,min/Msun) = log10(M_BH/Msun)
                       - f_cap * (1-epsilon)/epsilon * Delta_t/t_Edd / ln(10).
```

Any seed between this minimum and the final mass can reach the target at
some mean rate between zero and the cap. Larger seeds would require mass loss.

The reference ranking uses v3 matter-plus-Lambda ages. Growth comparisons
include radiation, with `H0=67.3 km/s/Mpc`, `Omega_m=0.315`,
`Omega_r=Omega_m/3401` and `Omega_Lambda=1-Omega_m-Omega_r`.

The [settings](../../data/scenarios/v4_pbh_growth.json) specify a logarithmic
grid of starting redshifts including 20, 25, 30, 60, 100, 300, 1100 and 3400.
Both astrophysical controls start at 30. The minimum-seed table tests caps
of 0.3, 1 and 2, efficiencies of 0.1 and `1-sqrt(8/9)`, and mass offsets of
0 and −0.5 dex. The cap of 2 assumes constant efficiency even above unity.
The maps cover seed masses from 10⁻⁶ to 10⁷ solar masses at efficiency 0.1,
cap 1 and zero offset.

## Monte Carlo support

For each target, 10,000 log-mass draws use the reported upper and lower
errors as half-normal scales with equal probability on each side. Each
object has a fixed random stream. Mass shifts translate the same draws.
Redshifts and model parameters stay fixed. No extra scatter is added.
Missing errors leave probabilities and percentiles blank.

`mass_draw_fraction_within_growth_cap` measures the fraction of draws between
the seed mass and the maximum mass reachable at the cap. The tables report
the fraction below the seed mass separately.

## Scope

These fractions depend on the assumed mass errors and growth history. The
calculation omits seed formation, gas supply, feedback and Dayal’s halo
assembly model. The surveys lack a common volume and completeness correction,
so catalogue counts cannot determine PBH abundance. Population tests would
also require a seed mass distribution, survival and occupation estimates,
and mass-dependent observational limits. See [Carr et al.](https://arxiv.org/abs/2002.12778)
and [Ali-Haïmoud & Kamionkowski](https://doi.org/10.1103/PhysRevD.95.043534).

## Run and verify

See [v4 tables, figures and commands](../../results/v4/README.md#generate-and-verify).
The manifest records the v3 inputs, sample rules, code and output hashes.
Verification allows an absolute difference of `1e-13` dex for minimum log
seed masses near zero. Other columns use the [standard tolerances](../guides/reproducibility.md).

The [v3 minimum-seed table](catalogue-results.md) applies the same equation
and radiation-inclusive ages to all 251 usable masses on a smaller grid.
It uses the catalogue’s own mass draws.
