# Publication analysis inputs

## Sample selection

The [v3 selection table](../../results/v3/selected_samples/tables/publication_object_selection.csv)
records membership by `physical_object_id`. The expanded sample includes the primary sample.

| v3 records | Count | Field | Selection |
| --- | ---: | --- | --- |
| Catalogue | 353 | `physical_object_id` | One adopted measurement per object record, including unresolved identities. |
| Growth calculations | 251 | `growth_ranking_eligible_flag` | Usable mass and redshift with a documented method, identity assignment and lensing treatment. |
| Catalogue primary | 239 | `primary_growth_ranking_flag` | Eligible Balmer masses with secure or probable evidence and a comparable method. |
| Paper primary | 231 | `publication_primary_flag` | Catalogue primary excluding five tentative JADES detections and three unresolved mass records. |
| Paper expanded | 248 | `publication_exploratory_flag` | All eligible masses except the three unresolved records. Adds eleven candidates, five tentative JADES detections and the UV estimate for GN-z11. |

`rank_global_navigation` orders the [point ranking](../../results/v3/tables/v3_object_point_ranking.csv)
by [browsing score](../../docs/guides/catalogue-navigation-score.md).
The paper orders each sample by decreasing `required_fedd_seed1e2`.

## Selection inputs

- [Evidence](evidence_selection.json) restricts GS-20057765, GS-20030333,
  GS-164055 and GN-4685 to the expanded sample. The stacked spectrum shows broad Hβ,
  but the individual detections remain tentative.
- [Juodžbalis et al.](https://arxiv.org/html/2504.03551v2) classify GS-200679
  as tentative, so it enters only the expanded sample. The nine new
  [GOODS-N objects](../../docs/source-notes/halpha-extraction-notes.md) also lack
  [O III] widths, but their Hα profiles favour a broad-line region. We include
  them as probable AGN in the primary sample.
- [Identity exclusions](identity_exclusions.json) remove all six records in
  [three open groups](../../docs/source-notes/redshift-identity-audit.md).
  Three already lack eligible masses.
- [Comparison inputs](review_inputs.json) record source caveats, external
  measurements and suggested observations. The alternative-mass test uses
  Kocevski et al. Table 5 for RUBIES-EGS-49140 and the published Baccus & Xu
  Table 1 rows `RUBIES_4233_49140` and `RUBIES_4233_55604`. These cross-study
  substitutions are separate from the revision test of 49 frozen Baccus objects.

## Identity-exclusion sensitivity

In `identity_exclusion_sensitivity.csv`, `catalogue` applies the evidence rule
alone and `publication` also excludes unresolved identities. The exclusions
change the primary median required ratio from 0.570928 to 0.571382. Both
samples retain their threshold counts and top five objects.

See [sensitivity results and reproduction commands](../../results/v3/selected_samples/README.md).
