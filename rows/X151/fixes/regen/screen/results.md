# Results of the consolidated rerun at 4940e26b

Read by the rerun thread, registered by X151. Each record is on the cleverly-tmle branch
`claude/x151-rerun-<directory>`. "Upper" is the 99% upper end of mean SE over SD.

| study | commit | verdict | reading |
| --- | --- | --- | --- |
| `multi_arm_tmle3` | `7888b059` | newly red | Four primary readings fail SE calibration: upper 1.2004 to 1.2031 against 1.2 (before: 1.176 to 1.180). SE/SD 1.119 to 1.126, coverage 0.966 to 0.971. tmle3 rows unchanged. Too wide, not too narrow. All properties and paired readings pass. |
| `omitted_variable_bound_plugin` | `96a5f0a2` | red, two new | `binary_unbalanced_atc_lower` and `_upper` (n 1000): SE/SD 1.049 and 1.051 (before 1.035 and 1.037), upper 1.069 and 1.071, coverage 0.958 and 0.959. Too wide. The two multinomial cross-fitted lower bounds stay red under their X26 owners, slightly nearer the bound. 48 of 48 primaries pass. The x26 diagnostic is in the same commit. |
| `ctmle_oat_per_arm_parametric` | `c9b3f432` | target cleared, one new red | `kappa_cubic` ATE passes (SE/SD 1.068 to 1.043, upper 1.056). `kappa_cubic` EY0 now fails (1.044 to 1.071, upper 1.086, coverage 0.961). Too wide. Everything else is unchanged to the third decimal. |
| `few_cluster_floor_stacked` | `d4f46735` | red, improved | Red property rows 64 to 40: 24 clear, none new. The primary stays red but narrows (SE/SD 1.637 to 1.242, coverage 0.996 to 0.974). |
| `few_cluster_fold_variance` | `65facf3f` | improved | All 3 red primaries clear. Red property rows 18 to 2, none new. The two left are deflated controls at 4 clusters (`cluster_covariate__v2_j4`), red before too. |
| `clustered_unequal_cvtmle` | `f7797bd0` | red, narrower | The one red property stays: `cluster_robust_fold_evaluated_cluster_covariate`, SE/SD 1.079 to 1.048, upper 1.079. All 9 primaries pass. |
| `learner_assessment_reassignment` | `49d088b3` | target cleared | The red primary clears. No red left. |
| `case_control_known_prevalence` | `881d7f1f` | targets cleared, three new reds | The 3 red `design_ii_j2` rows clear. New, all too wide: `design_i_j1` EY0 (SE/SD 0.993 to 1.065, upper 1.097) and RR (1.000 to 1.044, upper 1.076), `design_i_j3` EY0 (1.016 to 1.051, upper 1.084); coverage 0.957 to 0.961. |
| `case_control_known_prevalence_small` | `16d313a0` | target cleared | The red primary clears. No red left. |
| `two_phase_tmle` | `662dc876` | newly red | Three augmented case-cohort rows (`augmented_booster`, `_declared`, `_parametric`) have SE/SD 1.038 to 1.039, upper 1.0702 to 1.0722 against 1.07 (before 1.010 to 1.013). Coverage 0.970 to 0.973. Too wide. 27 other property rows, all 10 primaries and both txshift comparisons pass. |
| `learner_assessment_point` | `33ee71d8` | target cleared | The red primary clears (L1 ATE SE/SD 1.155 to 0.974, coverage 0.987 to 0.969). No red left. Ungated readings moved both ways: `P-ok__base` SE/SD 1.113 to 0.934, coverage 0.945 to 0.925 (200 draws); `P-slow` at n 4,000 0.797 to 1.203, coverage 0.794 to 0.935. |

In every study above the mean estimates and biases are identical to the committed ones. In
`learner_assessment_point` that holds for the effect estimates; the ladder and drift rows are
readings in units of the standard error, so they move with it.

**Owners of the new reds** (X151, from refits): X315 for `multi_arm_tmle3` and
`omitted_variable_bound_plugin` (the calibrated propensity); X313 for `kappa_cubic` EY0 (the leverage
factor held at 3 on labelled fits). X151 assigns the others at registration. A red that is too short, or
whose estimates moved, goes to the X151 thread at once. `../registration/paired_se.py` prints the paired
comparison of a study branch.

## Why coverage rose more than the standard error in `two_phase_tmle`

The 0.2.12 interval changed twice on these weighted fits: the standard error rose 2.7%, and the critical
value moved from the normal 1.96 to a t value. In 80 replicates refitted at the run commit (estimates and
standard errors match the record), the critical value has median 2.06, 95th percentile 2.58 and maximum
2.59. On the parametric arm's 3,600 committed rows:

| interval | coverage |
| --- | --- |
| old SE, 1.96 | 0.954 |
| new SE, 1.96 | 0.959 |
| new SE, median new critical value | 0.969 |
| new SE, each fit's own critical value (the record) | 0.970 |

The calibrated propensity adds 1.5% of the 2.7% and the leverage factor 1.1%. The gate that fails reads
SE/SD alone. Without the calibration's share its upper end would be about 1.055, inside the limit.
