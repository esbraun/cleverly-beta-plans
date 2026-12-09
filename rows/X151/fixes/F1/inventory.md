# X151-F1 inventory (plan rev 6, section 9)

Written by `inventory.py` with `--draws 200` on the implementation branch. A row per clustered scenario of every registered StudyRecord; columns as the script's docstring defines them. `K` is design-only (the label count); `ratio` is E[V3]/E[V0] under independent rows. `cross` lists the floors (and 40) that `J` and `floor(K + 0.5)` fall on different sides of in some draw; `cond` is the share of draws with I > 1.07; `df` marks K < J below 40; `bands` is the share of draws that keep 40 clusters but lose `simultaneous_bands()`; `psu` is (fires at floor 10, fires at floor 20) for a replicate scenario.

Clustered scenarios read: 24; scenarios whose label, tier, condition or df can move: 10; studies among them: 8.

## Studies to regenerate (K, df, label, condition or variance moves)

From the anchor scenarios drawn here (`var` marks a variance-only move, E[V3]/E[V0] off 1 by more than 5e-4):

- `clustered-few-cluster-tmle`: few_unequal_informative_j20
- `clustered-unequal-cvtmle`: unequal_noninformative (var), unequal_informative (var)
- `continuous-time-longitudinal`: day_cf (var), cont_cf (var)
- `few-cluster-floor-stacked`: floor_stacked_d5_estimated_unequal_informative_j10
- `few-cluster-floor-tmle`: floor_unequal_informative_j10
- `few-cluster-point-estimands`: point_estimands_unequal_share_j10
- `learned-rule-stacked`: clustered (var)
- `replicate-weight-tmle`: a31_linearized_brr

From the property cells on laws that are not equal-size (not drawn; see the docstring):

- `clustered-few-cluster-tmle`: unequal_informative (33 cells)
- `few-cluster-adaptive-learners`: nonlinear10 (30 cells)
- `few-cluster-arm-means`: unequal_arms (1269 cells), unequal_informative (1269 cells)
- `few-cluster-arm-means-cross-fitted-ltmle`: unequal40 (270 cells)
- `few-cluster-cross-fitted-ltmle`: unequal40 (6 cells)
- `few-cluster-floor-cross-fitted-ltmle`: unequal40 (159 cells)
- `few-cluster-floor-stacked`: unequal_informative (304 cells)
- `few-cluster-floor-tmle`: unequal_informative (761 cells)
- `few-cluster-point-estimands`: unequal_arms (11080 cells), unequal_dose (450 cells), unequal_informative (11080 cells), unequal_rule (900 cells), unequal_ruleanti (900 cells), unequal_ruleweak (900 cells), unequal_ruleweak_step1 (90 cells), unequal_share (11080 cells), unequal_share3 (1872 cells), unequal_share_step1 (180 cells), unequal_strata (8096 cells)

## Every clustered scenario

| study | scenario | draws | J | K (5%, 50%, 95%) | I (median, max) | ratio | cross | cond | df | bands | psu |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `clustered-tmle` | clustered_binary | 200 | 200 | 200.0, 200.0, 200.0 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `clustered-unequal-cvtmle` | unequal_noninformative | 200 | 200 | 156.1, 161.7, 166.5 | 1.001, 1.001 | 1.002 | - | 0.00 | - | 0.00 | - |
| `clustered-unequal-cvtmle` | unequal_informative | 200 | 200 | 156.3, 161.2, 166.0 | 1.001, 1.001 | 1.002 | - | 0.00 | - | 0.00 | - |
| `clustered-unequal-cvtmle` | unequal_informative_cluster_average | 200 | 200 | 118.7, 124.7, 131.8 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `clustered-few-cluster-tmle` | few_unequal_informative_j20 | 200 | 20 | 14.7, 16.3, 17.6 | 1.006, 1.013 | 1.025 | 15,20 | 0.00 | yes | 0.00 | - |
| `clustered-cross-fitted-ltmle` | clustered_end_of_study | 200 | 100 | 100.0, 100.0, 100.0 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `few-cluster-cross-fitted-ltmle` | few_equal_j20 | 200 | 20 | 20.0, 20.0, 20.0 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `longitudinal-repeated-crossfit` | law_c | 47 | 800 | 800.0, 800.0, 800.0 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `mar-attributable-tmle` | binary_mar_attributable_clustered | 200 | 100 | 89.2, 92.6, 94.9 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `learned-rule-compositions` | clustered | 200 | 200 | 200.0, 200.0, 200.0 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `learned-rule-stacked` | clustered | 200 | 200 | 181.4, 183.3, 185.2 | 1.000, 1.000 | 1.001 | - | 0.00 | - | 0.00 | - |
| `continuous-time-longitudinal` | day_cf | 200 | 1000 | 494.7, 519.6, 546.8 | 1.000, 1.000 | 1.001 | - | 0.00 | - | 0.00 | - |
| `continuous-time-longitudinal` | cont_cf | 200 | 1000 | 490.3, 515.3, 542.1 | 1.000, 1.000 | 1.001 | - | 0.00 | - | 0.00 | - |
| `few-cluster-fold-variance` | equal10__v5_j20 | 200 | 20 | 20.0, 20.0, 20.0 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `few-cluster-floor-tmle` | floor_unequal_informative_j10 | 200 | 10 | 7.1, 8.3, 9.2 | 1.013, 1.044 | 1.051 | 8,9,10 | 0.00 | yes | 0.00 | - |
| `few-cluster-floor-cross-fitted-ltmle` | floor_equal40_j10 | 200 | 10 | 10.0, 10.0, 10.0 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `few-cluster-floor-stacked` | floor_stacked_d5_estimated_unequal_informative_j10 | 200 | 10 | 7.1, 8.2, 9.1 | 1.014, 1.038 | 1.054 | 8,9,10 | 0.00 | yes | 0.00 | - |
| `few-cluster-arm-means` | arm_means_equal10_arms_j20 | 200 | 20 | 20.0, 20.0, 20.0 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `few-cluster-arm-means-cross-fitted-ltmle` | arm_means_equal40_j10 | 200 | 10 | 10.0, 10.0, 10.0 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `few-cluster-point-estimands` | point_estimands_unequal_share_j10 | 200 | 10 | 6.3, 8.1, 9.1 | 1.014, 1.035 | 1.055 | 6,8,9,10 | 0.00 | yes | 0.00 | - |
| `few-cluster-adaptive-learners` | equal10_j20_stacked | 200 | 20 | 20.0, 20.0, 20.0 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `structural-nested-mean` | s2c | 200 | 200 | 200.0, 200.0, 200.0 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `replicate-weight-tmle` | a31_linearized_brr | 200 | 62 | 27.8, 44.1, 50.4 | 1.000, 1.001 | 1.004 | 15,20,40 | 0.00 | yes | 0.25 | (False, False) |
| `replicate-weight-ltmle` | l31_linearized_brr | 200 | 62 | 60.7, 61.0, 61.2 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | (False, False) |
