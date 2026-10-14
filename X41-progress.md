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
