# Support-label cross-check

cleverly checkout: `/home/user/cleverly-tmle`

| measure | count |
| --- | --- |
| rows | 457 |
| studies | 222 |
| grid_pages | 213 |
| matrix_rows | 49 |
| emitters | 41 |
| supported_fits | 119 |

## Listed for review

### (information) interval kinds resting only on reporting-policy studies (212)

- `('T05.binary', ['derived', 'wald'])`
- `('T05.continuous', ['derived', 'wald'])`
- `('T10.cluster_average', ['wald'])`
- `('T10.fold_evaluated', ['wald_t'])`
- `('T11.in_sample', ['wald_t'])`
- `('T11.stacked', ['wald_t'])`
- `('T11.fold_evaluated', ['wald_t'])`
- `('T12', ['derived', 'wald'])`
- `('T15', ['wald'])`
- `('T16.logit_binary', ['wald'])`
- `('T16.dose_logit', ['wald'])`
- `('T16.dose_identity', ['wald'])`
- `('T16.natural_course', ['wald'])`
- `('T17', ['wald'])`
- `('T21', ['wald'])`
- `('T22', ['wald'])`
- `('T-point-shift-learned-density', ['wald'])`
- `('T-point-mtp-tuning', ['wald'])`
- `('T-point-mtp-tuning.strata', ['wald'])`
- `('T-point-mtp-tuning.missing', ['wald'])`
- `('T-point-mtp-tuning.intermediate', ['wald'])`
- `('T-point-mtp-tuning.atoms', ['wald'])`
- `('T-point-mtp-tuning.fitted', ['wald'])`
- `('T26.continuous', ['band', 'wald'])`
- `('T26.three_arm_continuous', ['band', 'wald'])`
- `('T31', ['bootstrap', 'derived', 'wald'])`
- `('T31.incremental', ['wald'])`
- `('T32', ['wald'])`
- `('T33.density', ['wald'])`
- `('T33.classifier', ['wald'])`
- `('T34', ['wald'])`
- `('D01', ['wald'])`
- `('D02', ['derived', 'wald'])`
- `('D03', ['wald'])`
- `('D04', ['wald'])`
- `('D05', ['wald_t'])`
- `('D06.none', ['wald'])`
- `('D06.q', ['wald'])`
- `('D06.g', ['wald'])`
- `('D06.qg', ['wald'])`
- `('D06.none_three_arm', ['wald'])`
- `('D07.estimated_g', ['wald'])`
- `('D09', ['band', 'derived', 'wald'])`
- `('D10.outcome', ['derived', 'wald'])`
- `('D10.outcome_treatment', ['derived', 'wald'])`
- `('D10.three_arm', ['derived', 'wald'])`
- `('D10.tmle_outcome_treatment', ['derived', 'wald'])`
- `('D10.tmle_three_arm', ['derived', 'wald'])`
- `('C10.in_sample', ['wald'])`
- `('C10.stacked', ['wald'])`
- `('C10.multi_arm', ['derived', 'wald'])`
- `('C10.missing_outcome', ['wald'])`
- `('C10.clustered', ['wald'])`
- `('AI.known_arms.targeted', ['band', 'derived', 'wald'])`
- `('AI.known_arms.one_step', ['derived', 'wald'])`
- `('AI.known_regimes.targeted', ['wald'])`
- `('AI.known_regimes.one_step', ['wald'])`
- `('AI.known_weighted', ['wald'])`
- `('AI.known_clustered', ['wald'])`
- `('AI.known_stratified', ['wald'])`
- `('AI.known_arms.targeted.repeated', ['derived', 'wald'])`
- `('AI.known_arms.one_step.repeated', ['derived', 'wald'])`
- `('AI.known_regimes.targeted.repeated', ['wald'])`
- `('AI.known_regimes.one_step.repeated', ['wald'])`
- `('T49.drtmle.known', ['wald'])`
- `('T52.scaled_var.newton.binary', ['wald'])`
- `('T52.scaled_var.newton.continuous', ['wald'])`
- `('T52.scaled_var.one_step.binary', ['wald'])`
- `('T52.scaled_var.one_step.continuous', ['wald'])`
- `('T52.sample_size.newton.binary', ['wald'])`
- `('T52.sample_size.newton.continuous', ['wald'])`
- `('T52.sample_size.one_step.binary', ['wald'])`
- `('T52.sample_size.one_step.continuous', ['wald'])`
- `('T53.in_sample.binary', ['derived', 'wald'])`
- `('T53.in_sample.continuous', ['derived', 'wald'])`
- `('T53.stacked.binary', ['derived', 'wald'])`
- `('T53.stacked.bounded', ['derived', 'wald'])`
- `('T54.in_sample', ['derived', 'wald'])`
- `('T54.stacked', ['derived', 'wald'])`
- `('T55.in_sample', ['wald'])`
- `('T55.stacked', ['wald'])`
- `('T55.binary', ['wald'])`
- `('T55.arms3', ['wald'])`
- `('T-case-control.design-i', ['derived', 'wald'])`
- `('T-case-control.design-ii', ['derived', 'wald'])`
- `('G02', ['derived', 'wald'])`
- `('G03', ['wald'])`
- `('G04', ['wald'])`
- `('G05.cross_fitted', ['band', 'wald'])`
- `('G06', ['wald_t'])`
- `('G07', ['wald_t'])`
- `('G10.continuous_cross_fitted', ['wald'])`
- `('G10.categorical', ['wald'])`
- `('G10.rr_tilt', ['wald'])`
- `('G10.continuous_atoms', ['wald'])`
- `('G11', ['band', 'wald'])`
- `('G11.nodes4', ['bootstrap', 'derived', 'wald'])`
- `('G12.nodes4', ['derived', 'wald'])`
- `('G14.survival', ['band', 'wald'])`
- `('G14.competing', ['wald'])`
- `('G14.three_arm', ['wald'])`
- `('G14.continuous_time', ['wald'])`
- `('G14.end_of_study', ['wald'])`
- `('G15', ['wald'])`
- `('G16', ['wald_t'])`
- `('G17.survival', ['band', 'wald'])`
- `('G17.three_arm', ['wald'])`
- `('G18.stochastic', ['wald'])`
- `('G18.policy', ['wald'])`
- `('G30.survival', ['band', 'wald'])`
- `('G30.competing', ['wald'])`
- `('G31.survival', ['band', 'wald'])`
- `('G31.competing', ['wald'])`
- `('G31.three_arm', ['wald'])`
- `('G31.weighted', ['wald'])`
- `('G31.weighted_per_horizon', ['wald'])`
- `('G31.clustered', ['wald_t'])`
- `('G31.clustered_per_horizon', ['wald_t'])`
- `('G31.isotonic', ['wald'])`
- `('G32.survival', ['band', 'wald'])`
- `('G32.survival_per_horizon', ['wald'])`
- `('G32.competing', ['wald'])`
- `('G21', ['wald'])`
- `('G23.in_sample', ['wald'])`
- `('G24.survival.in_sample', ['wald'])`
- `('G24.survival.cross_fitted', ['wald'])`
- `('G24.competing', ['wald'])`
- `('G24.mtp.in_sample_atoms', ['wald'])`
- `('G24.mtp.cross_fitted', ['wald'])`
- `('G24.policy.in_sample', ['wald'])`
- `('G24.policy.cross_fitted', ['wald'])`
- `('G24.msm', ['wald'])`
- `('G25', ['wald'])`
- `('G26.clusters_200', ['wald'])`
- `('G26.clusters_20', ['wald_t'])`
- `('G34.in_sample', ['wald'])`
- `('G34.cross_fitted', ['wald'])`
- `('G34.survival.in_sample', ['wald'])`
- `('G34.survival.cross_fitted', ['band', 'wald'])`
- `('G34.competing', ['wald'])`
- `('G34.msm', ['wald'])`
- `('G34.weighted', ['wald'])`
- `('G34.clustered', ['wald'])`
- `('G28.d2.gcomp', ['wald'])`
- `('G28.d2.ipw.hajek', ['wald'])`
- `('G28.d2.ipw.horvitz_thompson', ['wald'])`
- `('G28.g.gcomp', ['wald'])`
- `('G28.g.ipw.hajek', ['wald'])`
- `('G28.g.ipw.horvitz_thompson', ['wald'])`
- `('G29.g1', ['wald'])`
- `('G29.g2_g5', ['wald'])`
- `('G29.g3', ['wald'])`
- `('G29.g4', ['wald'])`
- `('G42.two_nodes', ['wald'])`
- `('G42.three_nodes', ['wald'])`
- `('G42.categorical', ['wald'])`
- `('G42.dose', ['wald'])`
- `('G42.covariate_feature', ['wald'])`
- `('G42.weighted', ['wald'])`
- `('G42.clustered', ['wald'])`
- `('G35.density', ['wald'])`
- `('G35.classifier', ['wald'])`
- `('G36.density', ['wald'])`
- `('G36.classifier', ['wald'])`
- `('G39.ltmle.tau3', ['wald'])`
- `('G39.sdr.tau3', ['wald'])`
- `('G39.ltmle.tau3_cross_fitted', ['wald'])`
- `('G39.sdr.tau3_cross_fitted', ['wald'])`
- `('G39.ltmle.tau3_revenue', ['wald'])`
- `('G39.ltmle.tau3_cross_fitted_censored', ['wald'])`
- `('G39.sdr.tau3_cross_fitted_censored', ['wald'])`
- `('G40.tau2', ['wald'])`
- `('G40.tau3', ['wald'])`
- `('G40.tau5', ['wald'])`
- `('G41.ltmle', ['wald'])`
- `('G41.sdr', ['wald'])`
- `('G41.ltmle_cross_fitted', ['wald'])`
- `('G41.ltmle_cross_fitted_classifier', ['wald'])`
- `('G41.ltmle_atoms', ['wald'])`
- `('G41.ltmle_cross_fitted_atoms', ['wald'])`
- `('G41.ltmle_cross_fitted_fitted', ['wald'])`
- `('G41.ltmle_cross_fitted_stopping', ['wald'])`
- `('G41.ltmle_repeated_classifier', ['wald'])`
- `('G44.law_d.tmle', ['band', 'wald'])`
- `('G44.law_d.sdr', ['band', 'wald'])`
- `('G44.law_s', ['band', 'wald'])`
- `('G44.law_c', ['band', 'wald'])`
- `('G44.law_m', ['band', 'wald'])`
- `('G44.law_i', ['band', 'wald'])`
- `('G45.mean_model', ['wald'])`
- `('G45.hazard_model', ['wald'])`
- `('G46.tmle.binary_k3', ['wald'])`
- `('G46.tmle.binary_k4', ['wald'])`
- `('G46.tmle.binary_k5', ['band', 'wald'])`
- `('G46.tmle.binary_k5_msm', ['wald'])`
- `('G46.tmle.categorical_k3', ['wald'])`
- `('G46.tmle.categorical_k4', ['wald'])`
- `('G46.tmle.categorical_k5', ['wald'])`
- `('G46.tmle.categorical_k5_crossfit', ['wald'])`
- `('G46.sdr.sdr_binary_k3', ['wald'])`
- `('G46.sdr.sdr_binary_k4', ['wald'])`
- `('G46.sdr.sdr_binary_k5', ['wald'])`
- `('G46.sdr.sdr_categorical_k5', ['wald'])`
- `('G46.sdr.sdr_categorical_k5_crossfit', ['wald'])`
- `('G46.sdr.sdr_categorical_k3', ['wald'])`
- `('G46.sdr.sdr_categorical_k4', ['wald'])`
- `('G55.scaled_var.end_of_study', ['derived', 'wald'])`
- `('G55.scaled_var.survival', ['wald'])`
- `('G55.sample_size.end_of_study', ['derived', 'wald'])`
- `('G55.sample_size.survival', ['wald'])`
- `('G57', ['wald'])`
- `('G68', ['wald'])`

### grid page that is no registered study's page (1)

- `how-to-read.md`

### classification matched a row but every estimate reads experimental (53)

- `('point-bin-bin', 'ate', 'tmle', 'in_sample', ['T01.binary'])`
- `('point-bin-bin', 'ate', 'drtmle', 'in_sample', ['D07.estimated_g'])`
- `('point-bin-bin', 'att', 'tmle', 'in_sample', ['T01.binary'])`
- `('point-bin-bin', 'atc', 'tmle', 'in_sample', ['T01.binary'])`
- `('point-bin-bin', 'rr', 'tmle', 'in_sample', ['T01.binary'])`
- `('point-bin-bin', 'or', 'tmle', 'in_sample', ['T01.binary'])`
- `('point-bin-bin', 'mean1', 'tmle', 'in_sample', ['T01.binary'])`
- `('point-bin-bin', 'mean1', 'drtmle', 'in_sample', ['D07.estimated_g'])`
- `('point-bin-bin', 'natural', 'tmle', 'in_sample', ['T01.binary'])`
- `('point-bin-bin', 'par', 'tmle', 'in_sample', ['T01.binary'])`
- `('point-bin-bin', 'paf', 'tmle', 'in_sample', ['T01.binary'])`
- `('point-bin-cont', 'ate', 'tmle', 'in_sample', ['T01.continuous'])`
- `('point-bin-cont', 'att', 'tmle', 'in_sample', ['T01.continuous'])`
- `('point-bin-cont', 'mean1', 'tmle', 'in_sample', ['T01.continuous'])`
- `('point-bin-cont', 'natural', 'tmle', 'in_sample', ['T01.continuous'])`
- `('point-bin-cont', 'par', 'tmle', 'in_sample', ['T01.continuous'])`
- `('point-bin-bounded', 'ate', 'tmle', 'in_sample', ['T01.continuous'])`
- `('point-bin-bounded', 'att', 'tmle', 'in_sample', ['T01.continuous'])`
- `('point-bin-bounded', 'mean1', 'tmle', 'in_sample', ['T01.continuous'])`
- `('point-bin-bounded', 'natural', 'tmle', 'in_sample', ['T01.continuous'])`
- `('point-bin-bounded', 'par', 'tmle', 'in_sample', ['T01.continuous'])`
- `('point-multi-bin', 'ate_ref0', 'tmle', 'in_sample', ['T08'])`
- `('point-multi-bin', 'mean2', 'tmle', 'in_sample', ['T08'])`
- `('point-multi-bin', 'rr_ref0', 'tmle', 'in_sample', ['T08'])`
- `('point-missing-y', 'ate', 'tmle', 'in_sample', ['T25'])`
- `('point-missing-y', 'ate', 'drtmle', 'in_sample', ['D10.outcome'])`
- `('point-missing-y', 'rr', 'drtmle', 'in_sample', ['D10.outcome'])`
- `('point-missing-y', 'or', 'drtmle', 'in_sample', ['D10.outcome'])`
- `('point-missing-y', 'mean1', 'tmle', 'in_sample', ['T25'])`
- `('point-missing-y', 'mean1', 'drtmle', 'in_sample', ['D10.outcome'])`
- `('point-missing-y', 'natural', 'tmle', 'in_sample', ['T25'])`
- `('point-missing-y', 'par', 'tmle', 'in_sample', ['T25'])`
- `('point-missing-y', 'paf', 'tmle', 'in_sample', ['T25'])`
- `('point-cluster', 'ate', 'tmle', 'in_sample', ['T12'])`
- `('point-cluster', 'rr', 'tmle', 'in_sample', ['T12'])`
- `('point-cluster', 'or', 'tmle', 'in_sample', ['T12'])`
- `('point-cluster', 'mean1', 'tmle', 'in_sample', ['T12'])`
- `('point-weights', 'ate', 'tmle', 'in_sample', ['T06'])`
- `('point-weights', 'rr', 'tmle', 'in_sample', ['T06'])`
- `('point-weights', 'or', 'tmle', 'in_sample', ['T06'])`
- `('point-weights', 'mean1', 'tmle', 'in_sample', ['T06'])`
- `('point-weak-overlap', 'ate', 'tmle', 'in_sample', ['T01.binary'])`
- `('point-weak-overlap', 'ate', 'drtmle', 'in_sample', ['D07.estimated_g'])`
- `('point-weak-overlap', 'att', 'tmle', 'default', ['T02.binary'])`
- `('point-weak-overlap', 'att', 'tmle', 'in_sample', ['T01.binary'])`
- `('point-weak-overlap', 'att', 'tmle', 'simultaneous', ['T02.binary'])`
- `('point-weak-overlap', 'att', 'tmle', 'bootstrap', ['T02.binary'])`
- `('point-weak-overlap', 'att', 'tmle', 'repeated_splits', ['T05.binary'])`
- `('point-weak-overlap', 'att', 'tmle', 'two_jobs', ['T02.binary'])`
- `('point-case-control', 'ate', 'tmle', 'in_sample', ['T-case-control.design-i'])`
- `('point-case-control', 'rr', 'tmle', 'in_sample', ['T-case-control.design-i'])`
- `('point-case-control', 'or', 'tmle', 'in_sample', ['T-case-control.design-i'])`
- `('point-case-control', 'mean1', 'tmle', 'in_sample', ['T-case-control.design-i'])`

### fit with no support classification record (label set outside the rows) (12)

- `('point-dose-bin', 'dose_curve', 'tmle', 'default', ['supported'])`
- `('point-dose-bin', 'dose_curve', 'tmle', 'in_sample', ['experimental'])`
- `('point-dose-bin', 'dose_curve', 'tmle', 'simultaneous', ['supported'])`
- `('point-dose-bin', 'dose_curve', 'tmle', 'linear_fluctuation', ['experimental'])`
- `('point-dose-bin', 'dose_curve', 'tmle', 'two_jobs', ['supported'])`
- `('point-trial-external', 'trial_ate_trial', 'atmle', 'default', ['experimental'])`
- `('point-trial-external', 'trial_ate_pooled', 'atmle', 'default', ['experimental'])`
- `('med-binary', 'med_interventional', 'tmle', 'q_bounds', ['supported'])`
- `('med-binary', 'med_natural', 'tmle', 'q_bounds', ['experimental'])`
- `('med-binary', 'med_incremental', 'tmle', 'q_bounds', ['experimental'])`
- `('med-multi', 'med_interventional', 'tmle', 'q_bounds', ['supported'])`
- `('med-multi', 'med_natural', 'tmle', 'q_bounds', ['experimental'])`

## Capabilities reported on fitted results

| facade | operation | status | available | fits |
| --- | --- | --- | --- | --- |
| diagnostics | calibration | passed | True | 4 |
| diagnostics | corrections | not_applicable | False | 803 |
| diagnostics | corrections | passed | True | 135 |
| diagnostics | learners | not_applicable | False | 32 |
| diagnostics | learners | passed | True | 671 |
| diagnostics | learners | unavailable | False | 235 |
| diagnostics | modifier_stability | unavailable | False | 4 |
| diagnostics | nuisance_models | not_applicable | False | 32 |
| diagnostics | nuisance_models | passed | True | 906 |
| diagnostics | refute | deferred | False | 796 |
| diagnostics | refute | passed | True | 138 |
| diagnostics | refute | unavailable | False | 4 |
| diagnostics | risk_comparison | passed | True | 4 |
| diagnostics | score_equations | not_applicable | False | 90 |
| diagnostics | score_equations | passed | True | 848 |
| diagnostics | stability | passed | True | 4 |
| diagnostics | support | not_applicable | False | 32 |
| diagnostics | support | passed | True | 892 |
| diagnostics | support | unavailable | False | 14 |
| diagnostics | targeting_curve | passed | True | 4 |
| diagnostics | truncation_curve | not_applicable | False | 32 |
| diagnostics | truncation_curve | passed | True | 863 |
| diagnostics | truncation_curve | unavailable | False | 43 |
| sensitivity | benchmark | deferred | False | 25 |
| sensitivity | benchmark | passed | True | 151 |
| sensitivity | benchmark | unavailable | False | 762 |
| sensitivity | contour | deferred | False | 25 |
| sensitivity | contour | passed | True | 161 |
| sensitivity | contour | unavailable | False | 752 |
| sensitivity | elements | deferred | False | 25 |
| sensitivity | elements | passed | True | 161 |
| sensitivity | elements | unavailable | False | 752 |
| sensitivity | evalue | deferred | False | 108 |
| sensitivity | evalue | not_applicable | False | 328 |
| sensitivity | evalue | passed | True | 191 |
| sensitivity | evalue | unavailable | False | 311 |
| sensitivity | marginal_bounds | deferred | False | 101 |
| sensitivity | marginal_bounds | passed | True | 373 |
| sensitivity | marginal_bounds | unavailable | False | 464 |
| sensitivity | missingness | not_applicable | False | 494 |
| sensitivity | missingness | passed | True | 71 |
| sensitivity | missingness | unavailable | False | 373 |
| sensitivity | omitted_confounding | deferred | False | 25 |
| sensitivity | omitted_confounding | passed | True | 161 |
| sensitivity | omitted_confounding | unavailable | False | 752 |
| sensitivity | robustness_value | deferred | False | 25 |
| sensitivity | robustness_value | passed | True | 161 |
| sensitivity | robustness_value | unavailable | False | 752 |
| sensitivity | simulated_confounding | passed | True | 762 |
| sensitivity | simulated_confounding | unavailable | False | 176 |
| sensitivity | tipping_gamma | deferred | False | 16 |
| sensitivity | tipping_gamma | not_applicable | False | 494 |
| sensitivity | tipping_gamma | passed | True | 55 |
| sensitivity | tipping_gamma | unavailable | False | 373 |

## Label emitters outside the row machinery

- `src/cleverly/_summary/_effect_curve.py`: lines 53
- `src/cleverly/effect_curves.py`: lines 738, 1288, 1476, 1540, 2236
- `src/cleverly/estimators/_dose_response_summary.py`: lines 116
- `src/cleverly/estimators/dose_response.py`: lines 1208, 1252, 1269, 1727
- `src/cleverly/estimators/ep.py`: lines 896, 985
- `src/cleverly/estimators/mediation.py`: lines 262, 316
- `src/cleverly/estimators/tmle.py`: lines 5047
- `src/cleverly/exposure_ranking.py`: lines 203, 251, 265
- `src/cleverly/inference/influence.py`: lines 1537, 2665, 2850
- `src/cleverly/longitudinal/estimator.py`: lines 3725
- `src/cleverly/plotting/_core.py`: lines 1830
- `src/cleverly/plotting/_curves.py`: lines 150, 169
- `src/cleverly/survival/longitudinal_result.py`: lines 355
- `src/cleverly/survival/result.py`: lines 426, 547, 568
- `src/cleverly/targeting_curves.py`: lines 164, 904, 919, 931, 991, 1634, 1636, 1808
- `src/cleverly/validation/_interpretation.py`: lines 2737
- `src/cleverly/validation/simulation.py`: lines 119, 548
