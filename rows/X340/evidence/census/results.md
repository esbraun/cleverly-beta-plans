# X340 census: the registered studies under the rule of rev 7

Written by `results.py`. 20 draws of each cell, fewer where the study hit its time limit. A row is the largest over the fits that a cell makes of a draw, so a cell of `cumulative-bound-rate` shows its arm with the bound .01 and not `auto`. *Clipped* is the largest share of a scored row set that the bound clips, *raw 0* the share of draws in which the estimate reads one. The last two columns are the shares of draws withheld by the 5% line and by the rule of rev 7. Only estimates that one of the two rules withholds in some draw are listed. The `structural-nested-mean` rows are the `LTMLE` inside `check_model`, which files no such status any more (plan section 3).

| study | cell | engine | estimate | draws | clipped | raw 0 | 5% line | new rule |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `cumulative-bound-rate` | `c1_cf__ltmle__never5__auto` | I | `ate_regimen[always vs never @ t=5]` | 3 | 0.075 | 0.00 | 0.67 | 1.00 |
| `cumulative-bound-rate` | `c1_cf__ltmle__never5__auto` | I | `ey_regimen[never @ t=5]` | 3 | 0.075 | 0.00 | 0.67 | 1.00 |
| `cumulative-bound-rate` | `c1_is__ltmle__never5__auto` | I | `ate_regimen[always vs never @ t=5]` | 3 | 0.072 | 0.00 | 0.67 | 1.00 |
| `cumulative-bound-rate` | `c1_is__ltmle__never5__auto` | I | `ey_regimen[never @ t=5]` | 3 | 0.072 | 0.00 | 0.67 | 1.00 |
| `cumulative-bound-rate` | `c4_cf__ltmle__never5__auto` | I | `ate_regimen[always vs never @ t=4]` | 3 | 0.005 | 0.00 | 0.33 | 0.33 |
| `cumulative-bound-rate` | `c4_cf__ltmle__never5__auto` | I | `ate_regimen[always vs never @ t=5]` | 3 | 0.065 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c4_cf__ltmle__never5__auto` | I | `ey_regimen[always @ t=5]` | 3 | 0.002 | 0.00 | 0.33 | 0.33 |
| `cumulative-bound-rate` | `c4_cf__ltmle__never5__auto` | I | `ey_regimen[never @ t=4]` | 3 | 0.005 | 0.00 | 0.33 | 0.33 |
| `cumulative-bound-rate` | `c4_cf__ltmle__never5__auto` | I | `ey_regimen[never @ t=5]` | 3 | 0.065 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c4_is__ltmle__never5__auto` | I | `ate_regimen[always vs never @ t=4]` | 3 | 0.005 | 0.00 | 0.33 | 0.33 |
| `cumulative-bound-rate` | `c4_is__ltmle__never5__auto` | I | `ate_regimen[always vs never @ t=5]` | 3 | 0.059 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c4_is__ltmle__never5__auto` | I | `ey_regimen[always @ t=5]` | 3 | 0.002 | 0.00 | 0.33 | 0.33 |
| `cumulative-bound-rate` | `c4_is__ltmle__never5__auto` | I | `ey_regimen[never @ t=4]` | 3 | 0.005 | 0.00 | 0.33 | 0.33 |
| `cumulative-bound-rate` | `c4_is__ltmle__never5__auto` | I | `ey_regimen[never @ t=5]` | 3 | 0.059 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c5_cf__ltmle__never5__auto` | I | `ate_regimen[always vs never @ t=5]` | 3 | 0.062 | 0.00 | 1.00 | 0.67 |
| `cumulative-bound-rate` | `c5_cf__ltmle__never5__auto` | I | `ey_regimen[never @ t=5]` | 3 | 0.062 | 0.00 | 1.00 | 0.67 |
| `cumulative-bound-rate` | `c5_is__ltmle__never5__auto` | I | `ate_regimen[always vs never @ t=5]` | 3 | 0.042 | 0.00 | 0.00 | 0.33 |
| `cumulative-bound-rate` | `c5_is__ltmle__never5__auto` | I | `ey_regimen[never @ t=5]` | 3 | 0.042 | 0.00 | 0.00 | 0.33 |
| `cumulative-bound-rate` | `c6_cf__ltmle__never5__auto` | I | `ate_regimen[always vs never @ t=2]` | 3 | 0.001 | 0.00 | 0.33 | 0.33 |
| `cumulative-bound-rate` | `c6_cf__ltmle__never5__auto` | I | `ate_regimen[always vs never @ t=3]` | 3 | 0.042 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c6_cf__ltmle__never5__auto` | I | `ate_regimen[always vs never @ t=4]` | 3 | 0.186 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c6_cf__ltmle__never5__auto` | I | `ate_regimen[always vs never @ t=5]` | 3 | 0.294 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c6_cf__ltmle__never5__auto` | I | `ey_regimen[never @ t=2]` | 3 | 0.001 | 0.00 | 0.33 | 0.33 |
| `cumulative-bound-rate` | `c6_cf__ltmle__never5__auto` | I | `ey_regimen[never @ t=3]` | 3 | 0.042 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c6_cf__ltmle__never5__auto` | I | `ey_regimen[never @ t=4]` | 3 | 0.186 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c6_cf__ltmle__never5__auto` | I | `ey_regimen[never @ t=5]` | 3 | 0.294 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c6_is__ltmle__never5__auto` | I | `ate_regimen[always vs never @ t=2]` | 3 | 0.001 | 0.00 | 0.33 | 0.33 |
| `cumulative-bound-rate` | `c6_is__ltmle__never5__auto` | I | `ate_regimen[always vs never @ t=3]` | 3 | 0.042 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c6_is__ltmle__never5__auto` | I | `ate_regimen[always vs never @ t=4]` | 3 | 0.186 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c6_is__ltmle__never5__auto` | I | `ate_regimen[always vs never @ t=5]` | 3 | 0.294 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c6_is__ltmle__never5__auto` | I | `ey_regimen[never @ t=2]` | 3 | 0.001 | 0.00 | 0.33 | 0.33 |
| `cumulative-bound-rate` | `c6_is__ltmle__never5__auto` | I | `ey_regimen[never @ t=3]` | 3 | 0.042 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c6_is__ltmle__never5__auto` | I | `ey_regimen[never @ t=4]` | 3 | 0.186 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c6_is__ltmle__never5__auto` | I | `ey_regimen[never @ t=5]` | 3 | 0.294 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c7_cf__ltmle__never5__auto` | I | `ate_regimen[always vs never @ t=2]` | 3 | 0.002 | 0.00 | 0.33 | 0.33 |
| `cumulative-bound-rate` | `c7_cf__ltmle__never5__auto` | I | `ate_regimen[always vs never @ t=3]` | 3 | 0.044 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c7_cf__ltmle__never5__auto` | I | `ate_regimen[always vs never @ t=4]` | 3 | 0.175 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c7_cf__ltmle__never5__auto` | I | `ate_regimen[always vs never @ t=5]` | 3 | 0.358 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c7_cf__ltmle__never5__auto` | I | `ey_regimen[never @ t=2]` | 3 | 0.002 | 0.00 | 0.33 | 0.33 |
| `cumulative-bound-rate` | `c7_cf__ltmle__never5__auto` | I | `ey_regimen[never @ t=3]` | 3 | 0.044 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c7_cf__ltmle__never5__auto` | I | `ey_regimen[never @ t=4]` | 3 | 0.175 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c7_cf__ltmle__never5__auto` | I | `ey_regimen[never @ t=5]` | 3 | 0.358 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c7_is__ltmle__never5__auto` | I | `ate_regimen[always vs never @ t=2]` | 3 | 0.002 | 0.00 | 0.33 | 0.33 |
| `cumulative-bound-rate` | `c7_is__ltmle__never5__auto` | I | `ate_regimen[always vs never @ t=3]` | 3 | 0.045 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c7_is__ltmle__never5__auto` | I | `ate_regimen[always vs never @ t=4]` | 3 | 0.175 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c7_is__ltmle__never5__auto` | I | `ate_regimen[always vs never @ t=5]` | 3 | 0.364 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c7_is__ltmle__never5__auto` | I | `ey_regimen[never @ t=2]` | 3 | 0.002 | 0.00 | 0.33 | 0.33 |
| `cumulative-bound-rate` | `c7_is__ltmle__never5__auto` | I | `ey_regimen[never @ t=3]` | 3 | 0.045 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c7_is__ltmle__never5__auto` | I | `ey_regimen[never @ t=4]` | 3 | 0.175 | 0.00 | 1.00 | 1.00 |
| `cumulative-bound-rate` | `c7_is__ltmle__never5__auto` | I | `ey_regimen[never @ t=5]` | 3 | 0.364 | 0.00 | 1.00 | 1.00 |
| `eliminated-competing-events` | `ltmle_time_varying_crossfit` | I | `ate_regimen[always vs never @ t=2]` | 20 | 0.031 | 0.20 | 0.00 | 0.20 |
| `eliminated-competing-events` | `ltmle_time_varying_crossfit` | I | `risk_regimen[always @ t=2]` | 20 | 0.031 | 0.20 | 0.00 | 0.20 |
| `full-refit-bootstrap-and-derived-contrasts` | `boot_crossfit` | I | `ate_regimen[always vs never]` | 8 | 0.125 | 1.00 | 1.00 | 1.00 |
| `full-refit-bootstrap-and-derived-contrasts` | `boot_crossfit` | I | `ate_regimen[treat_if_l2 vs never]` | 8 | 0.042 | 0.50 | 0.00 | 0.50 |
| `full-refit-bootstrap-and-derived-contrasts` | `boot_crossfit` | I | `ey_regimen[always]` | 8 | 0.125 | 1.00 | 1.00 | 1.00 |
| `full-refit-bootstrap-and-derived-contrasts` | `boot_crossfit` | I | `ey_regimen[never]` | 8 | 0.042 | 0.50 | 0.00 | 0.50 |
| `longitudinal-repeated-crossfit` | `law_s` | I | `ate_regimen[always vs never @ t=3]` | 20 | 0.003 | 0.05 | 0.00 | 0.10 |
| `longitudinal-repeated-crossfit` | `law_s` | I | `risk_regimen[always @ t=3]` | 20 | 0.003 | 0.05 | 0.00 | 0.10 |
| `longitudinal-repeated-crossfit` | `calibration_s` | I | `ate_regimen[always vs never @ t=3]` | 20 | 0.005 | 0.10 | 0.00 | 0.15 |
| `longitudinal-repeated-crossfit` | `calibration_s` | I | `risk_regimen[always @ t=3]` | 20 | 0.005 | 0.10 | 0.00 | 0.15 |
| `parametric-gformula` | `shared_g1` | I | `ate_regimen[rule vs treat_none]` | 20 | 0.039 | 0.00 | 0.00 | 0.50 |
| `parametric-gformula` | `shared_g1` | I | `ate_regimen[treat_all vs treat_none]` | 20 | 0.039 | 0.00 | 0.00 | 0.50 |
| `parametric-gformula` | `shared_g1` | I | `ey_regimen[treat_none]` | 20 | 0.039 | 0.00 | 0.00 | 0.50 |
| `parametric-gformula` | `shared_g2` | I | `ate_regimen[treat_all vs treat_none]` | 20 | 0.012 | 0.00 | 0.70 | 1.00 |
| `parametric-gformula` | `shared_g2` | I | `ey_regimen[treat_all]` | 20 | 0.001 | 0.00 | 0.05 | 0.20 |
| `parametric-gformula` | `shared_g2` | I | `ey_regimen[treat_none]` | 20 | 0.012 | 0.00 | 0.65 | 1.00 |
| `point-treatment-survival-crossfit` | `three_arm` | I | `ate_regimen[arm1 vs arm0 @ t=3]` | 20 | 0.002 | 0.05 | 0.00 | 0.05 |
| `point-treatment-survival-crossfit` | `three_arm` | I | `ate_regimen[arm2 vs arm0 @ t=3]` | 20 | 0.003 | 0.15 | 0.00 | 0.15 |
| `point-treatment-survival-crossfit` | `three_arm` | I | `risk_regimen[arm0 @ t=3]` | 20 | 0.002 | 0.05 | 0.00 | 0.05 |
| `point-treatment-survival-crossfit` | `three_arm` | I | `risk_regimen[arm2 @ t=3]` | 20 | 0.003 | 0.10 | 0.00 | 0.10 |
| `point-treatment-survival-crossfit` | `three_arm_t3` | I | `ate_regimen[arm1 vs arm0 @ t=3]` | 20 | 0.008 | 0.15 | 0.00 | 0.15 |
| `point-treatment-survival-crossfit` | `three_arm_t3` | I | `ate_regimen[arm2 vs arm0 @ t=3]` | 20 | 0.008 | 0.15 | 0.00 | 0.15 |
| `point-treatment-survival-crossfit` | `three_arm_t3` | I | `risk_regimen[arm1 @ t=3]` | 20 | 0.008 | 0.15 | 0.00 | 0.15 |
| `point-treatment-survival-crossfit` | `three_arm_t3` | I | `risk_regimen[arm2 @ t=3]` | 20 | 0.008 | 0.15 | 0.00 | 0.15 |
| `structural-nested-mean` | `check_sp_f10` | I | `ate_regimen[r01 vs r00]` | 20 | 0.016 | 0.00 | 0.00 | 0.55 |
| `structural-nested-mean` | `check_sp_f10` | I | `ate_regimen[r10 vs r00]` | 20 | 0.018 | 0.00 | 0.00 | 0.20 |
| `structural-nested-mean` | `check_sp_f10` | I | `ey_regimen[r01]` | 20 | 0.016 | 0.00 | 0.00 | 0.55 |
| `structural-nested-mean` | `check_sp_f10` | I | `ey_regimen[r10]` | 20 | 0.018 | 0.00 | 0.00 | 0.20 |
| `survival-ctmle` | `or10_qcorrect_crossfit` | H | `ate_regimen[a1 vs a0 @ t=2]` | 8 | 0.006 | 0.00 | 0.00 | 0.25 |
| `survival-ctmle` | `or10_qcorrect_crossfit` | H | `risk_regimen[a0 @ t=2]` | 8 | 0.006 | 0.00 | 0.00 | 0.25 |
| `survival-ctmle` | `or15_qcorrect_n2000` | H | `ate_regimen[a1 vs a0 @ t=2]` | 8 | 0.003 | 0.00 | 0.00 | 0.38 |
| `survival-ctmle` | `or15_qcorrect_n2000` | H | `risk_regimen[a0 @ t=2]` | 8 | 0.003 | 0.00 | 0.00 | 0.25 |
| `survival-ctmle` | `or15_qcorrect_n2000` | H | `risk_regimen[a1 @ t=2]` | 8 | 0.001 | 0.00 | 0.00 | 0.12 |
| `survival-ctmle` | `or15_qcorrect` | H | `ate_regimen[a1 vs a0 @ t=2]` | 8 | 0.006 | 0.00 | 0.00 | 0.25 |
| `survival-ctmle` | `or15_qcorrect` | H | `risk_regimen[a0 @ t=2]` | 8 | 0.006 | 0.00 | 0.00 | 0.25 |
| `survival-ctmle` | `s2_or10_qcorrect` | H | `ate_regimen[a1 vs a0 @ t=2]` | 8 | 0.007 | 0.00 | 0.00 | 0.38 |
| `survival-ctmle` | `s2_or10_qcorrect` | H | `risk_regimen[a0 @ t=2]` | 8 | 0.007 | 0.00 | 0.00 | 0.12 |
| `survival-ctmle` | `s2_or10_qcorrect` | H | `risk_regimen[a1 @ t=2]` | 8 | 0.003 | 0.00 | 0.00 | 0.25 |
| `survival-ctmle` | `s2_or15_qcorrect` | H | `ate_regimen[a1 vs a0 @ t=2]` | 8 | 0.015 | 0.00 | 0.00 | 0.38 |
| `survival-ctmle` | `s2_or15_qcorrect` | H | `risk_regimen[a0 @ t=2]` | 8 | 0.015 | 0.00 | 0.00 | 0.25 |
| `survival-ctmle` | `s2_or15_qcorrect` | H | `risk_regimen[a1 @ t=2]` | 8 | 0.004 | 0.00 | 0.00 | 0.12 |
| `weighted-ltmle-crossfit` | `discarded_learner_weight_control` | I | `ate_regimen[always vs never]` | 20 | 0.016 | 0.05 | 0.00 | 0.05 |
| `weighted-ltmle-crossfit` | `discarded_learner_weight_control` | I | `ey_regimen[always]` | 20 | 0.016 | 0.05 | 0.00 | 0.05 |
| `weighted-ltmle-crossfit` | `weighted_learners` | I | `ate_regimen[always vs never]` | 20 | 0.016 | 0.05 | 0.00 | 0.05 |
| `weighted-ltmle-crossfit` | `weighted_learners` | I | `ey_regimen[always]` | 20 | 0.016 | 0.05 | 0.00 | 0.05 |
| `learner-assessment-longitudinal` | `LC` | I | `ate_regimen[never vs always]` | 20 | 0.012 | 0.00 | 0.00 | 0.25 |
| `learner-assessment-longitudinal` | `LC` | I | `ey_regimen[always]` | 20 | 0.012 | 0.00 | 0.00 | 0.25 |

**The bound clips and neither rule withholds (cells):** `cumulative-bound-rate` 6, `hazard-time-varying-multinode` 3, `learner-assessment-longitudinal` 1, `longitudinal-sdr` 1, `point-treatment-survival-policies` 1, `survival-ctmle` 1.

**No scored row clipped, in the cells that ran:** `long-horizon-ltmle`, `mtp-pricing`, `mtp-tuning-extensions`, `mtp-tuning`, `point-survival-curve`, `refuter-calibration-longitudinal`, `separable-effects`, `continuous-time-longitudinal`, `few-cluster-adaptive-learners`, `few-cluster-arm-means`, `few-cluster-floor-cross-fitted-ltmle`, `few-cluster-floor-tmle`, `hazard-mtp`, `hazard-multinode`, `hazard-time-varying`, `inverse-weight-calibration-families`, `inverse-weight-calibration-longitudinal`, `learned-regimen-ltmle-three-node`, `learned-rule-ep-declared`, `learner-assessment-families`, `long-horizon-categorical-ltmle`, `long-horizon-sdr`, `longitudinal-calibration`, `longitudinal-incremental-dropout`, `longitudinal-incremental`, `longitudinal-mtp`, `mtp-boundaries`, `mtp-density-tails`, `mtp-policy-variance`, `refuter-calibration-band`, `survival-dr-tmle`, `vector-mtp`.

**Stopped by its time limit, so not every cell has 20 draws:** `cumulative-bound-rate`, `full-refit-bootstrap-and-derived-contrasts`, `long-horizon-ltmle`, `longitudinal-repeated-crossfit`, `mtp-pricing`, `mtp-tuning-extensions`, `mtp-tuning`, `point-survival-curve`, `refuter-calibration-longitudinal`, `separable-effects`, `survival-ctmle`, `continuous-time-longitudinal`, `few-cluster-adaptive-learners`, `few-cluster-arm-means`, `few-cluster-floor-cross-fitted-ltmle`, `few-cluster-floor-tmle`, `hazard-mtp`, `hazard-multinode`, `hazard-time-varying-multinode`, `hazard-time-varying`, `inverse-weight-calibration-families`, `inverse-weight-calibration-longitudinal`, `learned-regimen-ltmle-three-node`, `learned-rule-ep-declared`, `learner-assessment-families`, `learner-assessment-longitudinal`, `long-horizon-categorical-ltmle`, `long-horizon-sdr`, `longitudinal-calibration`, `longitudinal-incremental-dropout`, `longitudinal-incremental`, `longitudinal-mtp`, `mtp-boundaries`, `mtp-density-tails`, `mtp-policy-variance`, `refuter-calibration-band`, `survival-dr-tmle`, `vector-mtp`.
