# X41 progress

## Mutation controls (plan 4.2), 2026-10-14

Each mutation was applied once to cleverly-tmle at branch head `9e75955` and
`tests/unit/test_sequential_baselines.py` was run in full. Every mutation turns at least one
witness red. The runner is `reviews/x41/mutate.py`.

| mutation | red tests (of 87) | witnesses that failed |
| --- | --- | --- |
| M1 drop the censoring factor from lambda | 22 failed | ltmle_and_the_baselines_share_a_target, the_stacked_curve_is_the_gateaux_derivative_on_a_saturated_law, w10_an_independent_numpy_construction_agrees, w1_w2_w4_every_estimate_is_the_g_formula, w6_the_curve_is_the_derivative_in_each_observation_weight |
| M2 Hajek denominator without the ratio | 10 failed | ltmle_and_the_baselines_share_a_target, the_stacked_curve_is_the_gateaux_derivative_on_a_saturated_law, w10_an_independent_numpy_construction_agrees, w1_w2_w4_every_estimate_is_the_g_formula, w6_the_curve_is_the_derivative_in_each_observation_weight |
| M3 carry a fluctuated prediction in g-computation | 23 failed | a_diagnostic_mechanism_that_cannot_fit_leaves_the_estimate, the_stacked_curve_is_the_gateaux_derivative_on_a_saturated_law, w10_an_independent_numpy_construction_agrees, w1_w2_w4_every_estimate_is_the_g_formula, w3_the_policy_path_on_a_point_mass_is_the_regimen, w5_every_stacked_curve_has_mean_zero, w6_the_curve_is_the_derivative_in_each_observation_weight, w8_g_computation_is_the_shared_untargeted_recursion |
| M4 policy average with uniform weights | 3 failed | g_computation_of_a_modified_treatment_policy_is_exact, the_stacked_curve_is_the_gateaux_derivative_on_a_saturated_law, w1_w2_w4_every_estimate_is_the_g_formula |
| M5 drop (1 - Y_t) | 4 failed | the_stacked_curve_is_the_gateaux_derivative_on_a_saturated_law, w1_w2_w4_every_estimate_is_the_g_formula |
| M6 drop the b term | 20 failed | the_stacked_curve_is_the_gateaux_derivative_on_a_saturated_law, w10_an_independent_numpy_construction_agrees, w6_the_curve_is_the_derivative_in_each_observation_weight, w7_each_stacked_term_moves_the_standard_error |
| M7 drop the N_t link of the chain | 8 failed | g_computation_of_a_modified_treatment_policy_is_exact, the_stacked_curve_is_the_gateaux_derivative_on_a_saturated_law, w10_an_independent_numpy_construction_agrees, w6_the_curve_is_the_derivative_in_each_observation_weight |
| M8 arm-2 column off by one | 11 failed | g_computation_of_a_modified_treatment_policy_is_exact, the_stacked_curve_is_the_gateaux_derivative_on_a_saturated_law, w1_w2_w4_every_estimate_is_the_g_formula |
| M9 drop the event-free factor of R_t in HT survival | 4 failed | the_stacked_curve_is_the_gateaux_derivative_on_a_saturated_law, w1_w2_w4_every_estimate_is_the_g_formula |
| M10 flip the sign of b | 19 failed | the_stacked_curve_is_the_gateaux_derivative_on_a_saturated_law, w10_an_independent_numpy_construction_agrees, w6_the_curve_is_the_derivative_in_each_observation_weight |

Deviations from the plan table:

- M2 replaces the Hajek denominator by the follower mass without the ratio. "Over all rows"
  gives `P_n w = 1`, which makes Hajek equal HT and both exact, so it is no mutation.
- M7 and M10 are caught by W6 and the Gateaux witness, not by W7. W7 checks term size, and
  these mutations keep the term's norm.

## Implementation review remediation, 2026-10-14

The review is `X41-impl-review.md`, with its probes in `reviews/x41/impl-probes/`.

| finding | resolution |
| --- | --- |
| B1 binomial GLM on 3+ labels | `GLM(family="binomial")` raises `ValueError` on a target with more than two labels (`test_binomial_family_refuses_more_than_two_labels`) |
| B2 HT moves with the scale | `_end_of_study` adds `a (P_n[w lambda R] - 1) / (b - a)` and its mass curve. `test_horvitz_thompson_reads_the_outcome_scale` fails with the offset removed |
| B3 aliased extrapolation | `GLM.alias_` and `GLM.outside_span`; g-computation raises `DataError` when an at-risk prediction row leaves the alias relation. The mechanism warning and the docs no longer claim the interval stands or that preflight checks positivity. m5 now uses a separation that aliases no outcome column |
| S1 | `test_w6_holds_where_g_bounds_bind` and `test_w6_holds_where_the_gaussian_clip_binds`; each fails under its mutation (`self.free` all true; no clip in `_clipped_jacobian`) |
| S2 | `test_w5_w6_hold_on_multinomial_nodes`: static, known rule and known policy on three arms, for all three estimators |
| S3 | `_factor` raises `RuntimeError` when the rebuilt score does not sum to zero (relative 1e-6); `test_a_mechanism_factor_off_its_fit_rows_is_refused` |
| S4 | the replay test asserts the restamped status and the unchanged fixed-mechanism curve |
| S5 | W9 reference registered at `04562fdc`; passes |
| S6 | resolved by order: the Python study commit lands in the same PR as the roadmap deletion |
| S7 | `fit_gcomp_cell(stacked=...)` takes the fit-wide flag, and raises if a fitted node model disagrees; `test_the_status_and_every_cell_curve_agree` |
| N1 to N9 | done, except that N2 shares one solver in `baselines.py` and keeps the GLM's own Newton-step solver, whose message differs |
| stored-coefficient prediction test | dropped: W10 recomputes every prediction independently |

Further plan deviations:

- The bootstrap reports `bootstrap sd` only, with no percentile inference.
- The W9 R `Qform` omits the arm columns, as cleverly's outcome design does at label and rule
  nodes.
- Under Eric's 2026-10-14 20:16 rule, the R comparator rows (W9 ltmle parity is in; stremr is
  queue row 28) do not gate the merge.

## Study design and pre-queue review, 2026-10-14

The study `sequential-baselines` is Python only. Its files are in cleverly-tmle at `0d068d52`.
The design review is `X41-study-design-review.md`. The pilot, the MLE probe, the sizing scripts and
the reviewer's probes are in `reviews/x41/design-pilot/`.

| item | resolution |
| --- | --- |
| B1 a lost replicate stops the property phase | declared: a stop is rerun unchanged (laws, n, R, seeds) once RM39b2 makes the 0.01 failure bound operative. Sizes sit where the MLE probe saw 0 failures in 2,000 draws |
| B2 bias unchecked | `bias_equivalent` (0.25 SD) joins every correctly specified verdict |
| B3 status unchecked | each fit asserts its status: `influence_curve` on positive, ladder and K1 fits; `adaptive_baseline_plugin` on K2 and cell A |
| S1 | K2 and K3 gate against the calibration band, with predictive power. K3 is a property of the law |
| S2 | K2 cells on D2 for Hajek and HT. Hajek's D2 mechanism term is too small to power (ratios 0.99 to 1.04), so it reports |
| S3 to S5, S9 | done (negative witnesses, cumulative g-bound minima on G 0.020 to 0.026, pinned confirming reads, the fixed-mechanism point test) |
| S6 | this folder |
| S7 | the cloud run uses `--cache` under `/mnt/project-files`, and the branch takes no commit during the run |
| S8 | cell A: ICE and Hajek only, n = 1,000, 100 replicates. LTMLE costs about 920 CPU-s per fit and has its own studies. Recorded in the study README |

Plan deviations: the ladder is (2,000, 4,000, 8,000) and D2C calibrates at n = 8,000, because the
MLE probe saw singular fits below those sizes. G's plans are `treat_all` and `treat_none`. The R
ltmle study skeleton moved to `reviews/x41/ltmle-study-skeleton/`; R comparators do not gate the merge.
