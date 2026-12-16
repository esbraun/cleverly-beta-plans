# Composition fuzzer

7213 records, 7200 attempted fits: fit 950, refused 6247, timeout 3

Labels of fitted estimates: experimental 1011, supported 152

## Listed for the rows (the fuzzer judges nothing)

### refused under default options although available_methods says available (112)

- 30 x `CapabilityError` at `cleverly/estimators/tmle.py:5990 _refuse_unbounded_cross_fitted_scale`: a cross-fitted fit of a continuous outcome (Y, family='gaussian') needs a declared q_bounds. With q_bounds=None the outc (e.g. point-bin-cont / ate / tmle / default)
- 20 x `CapabilityError` at `cleverly/riesz/direct.py:245 plan_dictionaries`: the default dictionary for stage 0 (paper stage 1) has 327681 columns at this training size, above the 4,096 the minimum (e.g. point-bin-bin / ate / riesz_tmle / default)
- 16 x `CapabilityError` at `cleverly/estimators/two_phase.py:310 _raise`: The two-phase and case-control corrections need the estimator's full-data influence curve as the design weight times the (e.g. point-case-control / ate / adaptive_iptw / default)
- 7 x `CapabilityError` at `cleverly/longitudinal/estimator.py:13633 __init__`: the parametric g-formula fits no sequential pseudo-outcome regression, so pseudo_learner= has nothing to fit. The estima (e.g. long-codes / regime_mean / parametric_gformula / default)
- 6 x `CapabilityError` at `cleverly/longitudinal/estimator.py:13339 __init__`: SequentialIPW fits no outcome regression, so outcome_learner= has nothing to fit. The estimate reads the treatment and c (e.g. long-codes / regime_mean / ipw / default)
- 5 x `DataError` at `cleverly/estimators/mediation.py:1066 _outcome`: a continuous outcome is rescaled to [0, 1] by its known range; declare it with Targeting(q_bounds=(lower, upper)) (e.g. med-binary / med_interventional / tmle / default)
- 4 x `CapabilityError` at `cleverly/estimators/tmle.py:6033 refuse`: Cross-fitted TMLE of arm-indexed means and contrasts with missing outcomes supports one audited stacked CV-TMLE contract (e.g. point-missing-y / ate / collaborative_tmle / default)
- 4 x `CapabilityError` at `cleverly/estimators/drtmle.py:1823 _check_drtmle`: the published missing-outcome DR-TMLE theorem uses Donsker conditions and does not establish its cross-validated extensi (e.g. point-missing-y / ate / drtmle / default)
- 4 x `CapabilityError` at `cleverly/estimators/ctmle.py:4483 _resolve_estimands_for_data`: C-TMLE has no clustered result. The search draws selection folds and, inside each of them, nested folds, and no reviewed (e.g. point-cluster / ate / collaborative_tmle / default)
- 3 x `CapabilityError` at `cleverly/estimators/ctmle.py:4582 _check_estimands`: Only the per-arm outcome-adaptive C-TMLE (strategy='oat', oat_design='per_arm') fits a projection, as a point estimate.  (e.g. point-bin-bin / cate / collaborative_tmle / default)
- 3 x `CapabilityError` at `cleverly/longitudinal/collaborative.py:2095 _validate_settings`: SurvivalCTMLE fits its candidate mechanisms as the main-term logistic models of the source, so it takes no treatment_lea (e.g. surv-codes / surv_contrast / collaborative_tmle / default)
- 3 x `CapabilityError` at `cleverly/longitudinal/drift.py:1798 _validate_settings`: SurvivalDRTMLE fluctuates the event hazard, as Díaz (2019) does, so survival_model is 'hazard' and there is no pseudo-ou (e.g. surv-codes / surv_contrast / drtmle / default)
- 2 x `CapabilityError` at `cleverly/riesz/longitudinal.py:283 _stage_dictionaries`: the default dictionary for stage member 'always' at stage 0 (paper stage 3) has 1073741825 columns at this training size (e.g. long-codes / regime_mean / riesz_tmle / default)
- 2 x `MethodConfigurationError` at `cleverly/survival/data.py:274 continuous_kwargs`: TimeToEvent(grid='continuous') cannot apply ['censoring_learner', 'outcome_learner']: the one-step continuous-time TMLE  (e.g. csurv-codes / csurv_contrast / tmle / default)
- 1 x `DataError` at `cleverly/interventions/policy.py:3562 discrete_assignments`: policy '+0.5' maps 600 rows of treatment 'A' to values that are not levels of the node (first: 0.5). A policy on a categ (e.g. point-bin-bin / shift_mean / tmle / default)
- 1 x `CapabilityError` at `cleverly/riesz/direct.py:245 plan_dictionaries`: the default dictionary for stage 0 (paper stage 1) has 1310721 columns at this training size, above the 4,096 the minimu (e.g. point-dose-bin / shift_mean / riesz_tmle / default)
- 1 x `CapabilityError` at `cleverly/riesz/longitudinal.py:283 _stage_dictionaries`: the default dictionary for stage member 'always' at stage 0 (paper stage 3) has 1275068417 columns at this training size (e.g. long-category / regime_contrast / riesz_tmle / default)

### retried without learners the method refused (harness's learner set) (164)

- 129 x `MethodConfigurationError` at `treatment_learner`: a direct representer fits no treatment, censoring or missingness model, so the declared learner would be ignored. Drop t (e.g. point-bin-bin / ate / riesz_tmle / default)
- 20 x `MethodConfigurationError` at `treatment_learner, missingness_learner`: a direct representer fits no treatment, censoring or missingness model, so the declared learner would be ignored. Drop t (e.g. point-missing-y / ate / riesz_tmle / default)
- 15 x `MethodConfigurationError` at `treatment_learner, censoring_learner`: a direct representer fits no treatment, censoring or missingness model, so the declared learner would be ignored. Drop t (e.g. long-codes / regime_mean / riesz_tmle / default)

### result with no estimates (4)

- `{'case': 'point-bin-bin', 'estimand': 'cate', 'method': 'ep', 'options': 'default'}`
- `{'case': 'point-bin-bin', 'estimand': 'cate', 'method': 'ep', 'options': 'two_jobs'}`
- `{'case': 'point-bin-cont', 'estimand': 'cate', 'method': 'ep', 'options': 'q_bounds'}`
- `{'case': 'point-bin-bounded', 'estimand': 'cate', 'method': 'ep', 'options': 'q_bounds'}`

### timeout (3)

- `{'case': 'point-multi-bin', 'estimand': 'ate_ref0', 'method': 'collaborative_tmle', 'options': 'bootstrap'}`
- `{'case': 'point-multi-bin', 'estimand': 'mean2', 'method': 'collaborative_tmle', 'options': 'bootstrap'}`
- `{'case': 'point-multi-bin', 'estimand': 'rr_ref0', 'method': 'collaborative_tmle', 'options': 'bootstrap'}`

### method never fitted in any case or option set (3)

- `{'method': 'ipw'}`
- `{'method': 'parametric_gformula'}`
- `{'method': 'riesz_tmle'}`

## Refusals (not findings; how much of each surface refused)

| case | method | reason | message | attempts |
| --- | --- | --- | --- | --- |
| csurv-codes | adaptive_iptw | implementation_gap | method 'adaptive_iptw' cannot estimate RegimeContrast: on TimeToEvent(grid='continuous') only the one-step TMLE has a continuous-time form.  | 7 |
| csurv-codes | adaptive_iptw | implementation_gap | method 'adaptive_iptw' cannot estimate RegimeMean: on TimeToEvent(grid='continuous') only the one-step TMLE has a continuous-time form. X6 i | 7 |
| csurv-codes | atmle | implementation_gap | method 'atmle' cannot estimate RegimeContrast: on TimeToEvent(grid='continuous') only the one-step TMLE has a continuous-time form. X6 in do | 7 |
| csurv-codes | atmle | implementation_gap | method 'atmle' cannot estimate RegimeMean: on TimeToEvent(grid='continuous') only the one-step TMLE has a continuous-time form. X6 in docs/r | 7 |
| csurv-codes | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate RegimeContrast: on TimeToEvent(grid='continuous') only the one-step TMLE has a continuous-time f | 7 |
| csurv-codes | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate RegimeMean: on TimeToEvent(grid='continuous') only the one-step TMLE has a continuous-time form. | 7 |
| csurv-codes | drtmle | implementation_gap | method 'drtmle' cannot estimate RegimeContrast: on TimeToEvent(grid='continuous') only the one-step TMLE has a continuous-time form. X6 in d | 7 |
| csurv-codes | drtmle | implementation_gap | method 'drtmle' cannot estimate RegimeMean: on TimeToEvent(grid='continuous') only the one-step TMLE has a continuous-time form. X6 in docs/ | 7 |
| csurv-codes | ep | implementation_gap | method 'ep' cannot estimate RegimeContrast: on TimeToEvent(grid='continuous') only the one-step TMLE has a continuous-time form. X6 in docs/ | 7 |
| csurv-codes | ep | implementation_gap | method 'ep' cannot estimate RegimeMean: on TimeToEvent(grid='continuous') only the one-step TMLE has a continuous-time form. X6 in docs/road | 7 |
| csurv-codes | gcomp | implementation_gap | method 'gcomp' cannot estimate RegimeContrast: on TimeToEvent(grid='continuous') only the one-step TMLE has a continuous-time form. X6 in do | 7 |
| csurv-codes | gcomp | implementation_gap | method 'gcomp' cannot estimate RegimeMean: on TimeToEvent(grid='continuous') only the one-step TMLE has a continuous-time form. X6 in docs/r | 7 |
| csurv-codes | ipsi | implementation_gap | method 'ipsi' cannot estimate RegimeContrast: on TimeToEvent(grid='continuous') only the one-step TMLE has a continuous-time form. X6 in doc | 7 |
| csurv-codes | ipsi | implementation_gap | method 'ipsi' cannot estimate RegimeMean: on TimeToEvent(grid='continuous') only the one-step TMLE has a continuous-time form. X6 in docs/ro | 7 |
| csurv-codes | ipw | implementation_gap | method 'ipw' cannot estimate RegimeContrast: on TimeToEvent(grid='continuous') only the one-step TMLE has a continuous-time form. X6 in docs | 7 |
| csurv-codes | ipw | implementation_gap | method 'ipw' cannot estimate RegimeMean: on TimeToEvent(grid='continuous') only the one-step TMLE has a continuous-time form. X6 in docs/roa | 7 |
| csurv-codes | parametric_gformula | implementation_gap | method 'parametric_gformula' cannot estimate RegimeContrast: on TimeToEvent(grid='continuous') only the one-step TMLE has a continuous-time  | 7 |
| csurv-codes | parametric_gformula | implementation_gap | method 'parametric_gformula' cannot estimate RegimeMean: on TimeToEvent(grid='continuous') only the one-step TMLE has a continuous-time form | 7 |
| csurv-codes | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate RegimeContrast: on TimeToEvent(grid='continuous') only the one-step TMLE has a continuous-time form. X6  | 7 |
| csurv-codes | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate RegimeMean: on TimeToEvent(grid='continuous') only the one-step TMLE has a continuous-time form. X6 in d | 7 |
| csurv-codes | sdr | implementation_gap | method 'sdr' cannot estimate RegimeContrast: on TimeToEvent(grid='continuous') only the one-step TMLE has a continuous-time form. X6 in docs | 7 |
| csurv-codes | sdr | implementation_gap | method 'sdr' cannot estimate RegimeMean: on TimeToEvent(grid='continuous') only the one-step TMLE has a continuous-time form. X6 in docs/roa | 7 |
| csurv-codes | tmle | invalid_declaration | TimeToEvent(grid='continuous') cannot apply ['censoring_learner', 'outcome_learner']: the one-step continuous-time TMLE reads cross_fit, n_f | 10 |
| csurv-codes | tmle | invalid_declaration | TimeToEvent(grid='continuous') cannot apply ['censoring_learner', 'fluctuation', 'outcome_learner']: the one-step continuous-time TMLE reads | 2 |
| csurv-codes | tmle | invalid_declaration | TimeToEvent(grid='continuous') cannot apply ['censoring_learner', 'outcome_learner', 'repeats']: the one-step continuous-time TMLE reads cro | 2 |
| long-category | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate RegimeContrast: Adaptive IPTW has no longitudinal derivation. Use SequentialIPW (method='ipw'). | 7 |
| long-category | atmle | invalid_declaration | method 'atmle' cannot estimate RegimeContrast: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| long-category | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate RegimeContrast: SurvivalCTMLE fits one baseline treatment held over every node with baseline cov | 7 |
| long-category | drtmle | implementation_gap | method 'drtmle' cannot estimate RegimeContrast: SurvivalDRTMLE fits one baseline treatment held over every node with baseline covariates onl | 7 |
| long-category | ep | different_estimand | method 'ep' cannot estimate RegimeContrast: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| long-category | gcomp | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 1 |
| long-category | gcomp | invalid_declaration | repeats combines independent cross-fitting splits, and enabled=False makes no split to draw or repeat. Enable cross-fitting or set repeats=1 | 1 |
| long-category | ipsi | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 1 |
| long-category | ipw | invalid_declaration | SequentialIPW fits no outcome regression, so outcome_learner= has nothing to fit. The estimate reads the treatment and censoring mechanisms  | 5 |
| long-category | ipw | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 1 |
| long-category | ipw | invalid_declaration | repeats combines independent cross-fitting splits, and enabled=False makes no split to draw or repeat. Enable cross-fitting or set repeats=1 | 1 |
| long-category | parametric_gformula | invalid_declaration | the parametric g-formula fits no sequential pseudo-outcome regression, so pseudo_learner= has nothing to fit. The estimate reads the covaria | 5 |
| long-category | parametric_gformula | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 1 |
| long-category | parametric_gformula | invalid_declaration | repeats combines independent cross-fitting splits, and enabled=False makes no split to draw or repeat. Enable cross-fitting or set repeats=1 | 1 |
| long-category | riesz_tmle | implementation_gap | the default dictionary for stage member 'always' at stage 0 (paper stage 3) has 1275068417 columns at this training size, above the 4,096 th | 5 |
| long-category | riesz_tmle | inference_gap | a direct representer is a cross-fitted minimum-distance fit (Chernozhukov, Newey and Singh 2022, equation (3.7)); an in-sample fit has no ra | 1 |
| long-category | riesz_tmle | implementation_gap | the full-refit bootstrap is not evidenced for the Riesz engine. R2 in docs/roadmap.md tracks this. Use the influence-curve interval, the def | 1 |
| long-category | sdr | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 1 |
| long-category | tmle | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 1 |
| long-codes | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate RegimeMean: Adaptive IPTW has no longitudinal derivation. Use SequentialIPW (method='ipw'). | 7 |
| long-codes | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate RegimeContrast: Adaptive IPTW has no longitudinal derivation. Use SequentialIPW (method='ipw'). | 7 |
| long-codes | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate IncrementalMean: Adaptive IPTW has no longitudinal derivation. Use SequentialIPW (method='ipw'). | 7 |
| long-codes | atmle | invalid_declaration | method 'atmle' cannot estimate RegimeMean: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| long-codes | atmle | invalid_declaration | method 'atmle' cannot estimate RegimeContrast: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| long-codes | atmle | invalid_declaration | method 'atmle' cannot estimate IncrementalMean: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| long-codes | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate RegimeMean: SurvivalCTMLE fits one baseline treatment held over every node with baseline covaria | 7 |
| long-codes | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate RegimeContrast: SurvivalCTMLE fits one baseline treatment held over every node with baseline cov | 7 |
| long-codes | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate IncrementalMean: SurvivalCTMLE does not fit a modified treatment policy or an odds tilt. Each ca | 7 |
| long-codes | drtmle | implementation_gap | method 'drtmle' cannot estimate RegimeMean: SurvivalDRTMLE fits one baseline treatment held over every node with baseline covariates only. D | 7 |
| long-codes | drtmle | implementation_gap | method 'drtmle' cannot estimate RegimeContrast: SurvivalDRTMLE fits one baseline treatment held over every node with baseline covariates onl | 7 |
| long-codes | drtmle | implementation_gap | method 'drtmle' cannot estimate IncrementalMean: SurvivalDRTMLE does not fit a modified treatment policy or an odds tilt. Each changes the c | 7 |
| long-codes | ep | different_estimand | method 'ep' cannot estimate RegimeMean: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| long-codes | ep | different_estimand | method 'ep' cannot estimate RegimeContrast: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| long-codes | ep | different_estimand | method 'ep' cannot estimate IncrementalMean: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| long-codes | gcomp | api_redirection | method 'gcomp' cannot estimate IncrementalMean: an incremental policy depends on the observed treatment law, so its estimator needs a mechan | 7 |
| long-codes | gcomp | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 2 |
| long-codes | gcomp | invalid_declaration | repeats combines independent cross-fitting splits, and enabled=False makes no split to draw or repeat. Enable cross-fitting or set repeats=1 | 2 |
| long-codes | ipsi | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 3 |
| long-codes | ipw | invalid_declaration | SequentialIPW fits no outcome regression, so outcome_learner= has nothing to fit. The estimate reads the treatment and censoring mechanisms  | 10 |
| long-codes | ipw | api_redirection | method 'ipw' cannot estimate IncrementalMean: an incremental policy depends on the observed treatment law, so its estimator needs a mechanis | 7 |
| long-codes | ipw | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 2 |
| long-codes | ipw | invalid_declaration | repeats combines independent cross-fitting splits, and enabled=False makes no split to draw or repeat. Enable cross-fitting or set repeats=1 | 2 |
| long-codes | parametric_gformula | invalid_declaration | the parametric g-formula fits no sequential pseudo-outcome regression, so pseudo_learner= has nothing to fit. The estimate reads the covaria | 15 |
| long-codes | parametric_gformula | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 3 |
| long-codes | parametric_gformula | invalid_declaration | repeats combines independent cross-fitting splits, and enabled=False makes no split to draw or repeat. Enable cross-fitting or set repeats=1 | 3 |
| long-codes | riesz_tmle | implementation_gap | the default dictionary for stage member 'always' at stage 0 (paper stage 3) has 1073741825 columns at this training size, above the 4,096 th | 10 |
| long-codes | riesz_tmle | api_redirection | method 'riesz_tmle' cannot estimate IncrementalMean: an incremental or risk-ratio-tilt intervention depends on the treatment mechanism, so t | 7 |
| long-codes | riesz_tmle | inference_gap | a direct representer is a cross-fitted minimum-distance fit (Chernozhukov, Newey and Singh 2022, equation (3.7)); an in-sample fit has no ra | 2 |
| long-codes | riesz_tmle | implementation_gap | the full-refit bootstrap is not evidenced for the Riesz engine. R2 in docs/roadmap.md tracks this. Use the influence-curve interval, the def | 2 |
| long-codes | sdr | api_redirection | method 'sdr' cannot estimate IncrementalMean: the SDR estimator needs a policy that does not depend on the observed-data law (Díaz, Williams | 7 |
| long-codes | sdr | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 2 |
| long-codes | tmle | api_redirection | method 'tmle' cannot estimate IncrementalMean: an odds tilt reads the estimated treatment mechanism, so its influence function has a mechani | 7 |
| long-codes | tmle | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 2 |
| med-binary | adaptive_iptw | implementation_gap | method 'adaptive_iptw' cannot estimate InterventionalMediation: a substitution or weighting estimator of the mediation building blocks needs | 8 |
| med-binary | adaptive_iptw | implementation_gap | method 'adaptive_iptw' cannot estimate NaturalMediation: a substitution or weighting estimator of the mediation building blocks needs the me | 8 |
| med-binary | adaptive_iptw | implementation_gap | method 'adaptive_iptw' cannot estimate IncrementalMediation: a substitution or weighting estimator of the mediation building blocks needs th | 8 |
| med-binary | atmle | invalid_declaration | method 'atmle' cannot estimate InterventionalMediation: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 8 |
| med-binary | atmle | invalid_declaration | method 'atmle' cannot estimate NaturalMediation: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 8 |
| med-binary | atmle | invalid_declaration | method 'atmle' cannot estimate IncrementalMediation: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 8 |
| med-binary | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate InterventionalMediation: no collaborative or doubly robust variant is derived for the three medi | 8 |
| med-binary | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate NaturalMediation: no collaborative or doubly robust variant is derived for the three mediation b | 8 |
| med-binary | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate IncrementalMediation: no collaborative or doubly robust variant is derived for the three mediati | 8 |
| med-binary | drtmle | implementation_gap | method 'drtmle' cannot estimate InterventionalMediation: no collaborative or doubly robust variant is derived for the three mediation buildi | 8 |
| med-binary | drtmle | implementation_gap | method 'drtmle' cannot estimate NaturalMediation: no collaborative or doubly robust variant is derived for the three mediation building bloc | 8 |
| med-binary | drtmle | implementation_gap | method 'drtmle' cannot estimate IncrementalMediation: no collaborative or doubly robust variant is derived for the three mediation building  | 8 |
| med-binary | ep | different_estimand | method 'ep' cannot estimate InterventionalMediation: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 8 |
| med-binary | ep | different_estimand | method 'ep' cannot estimate NaturalMediation: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 8 |
| med-binary | ep | different_estimand | method 'ep' cannot estimate IncrementalMediation: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 8 |
| med-binary | gcomp | implementation_gap | method 'gcomp' cannot estimate InterventionalMediation: a substitution or weighting estimator of the mediation building blocks needs the med | 8 |
| med-binary | gcomp | implementation_gap | method 'gcomp' cannot estimate NaturalMediation: a substitution or weighting estimator of the mediation building blocks needs the mediator d | 8 |
| med-binary | gcomp | implementation_gap | method 'gcomp' cannot estimate IncrementalMediation: a substitution or weighting estimator of the mediation building blocks needs the mediat | 8 |
| med-binary | ipsi | implementation_gap | method 'ipsi' cannot estimate InterventionalMediation: the ipsi method fits longitudinal incremental means; the incremental mediation effect | 8 |
| med-binary | ipsi | implementation_gap | method 'ipsi' cannot estimate NaturalMediation: the ipsi method fits longitudinal incremental means; the incremental mediation effects of He | 8 |
| med-binary | ipsi | implementation_gap | method 'ipsi' cannot estimate IncrementalMediation: the ipsi method fits longitudinal incremental means; the incremental mediation effects o | 8 |
| med-binary | ipw | implementation_gap | method 'ipw' cannot estimate InterventionalMediation: a substitution or weighting estimator of the mediation building blocks needs the media | 8 |
| med-binary | ipw | implementation_gap | method 'ipw' cannot estimate NaturalMediation: a substitution or weighting estimator of the mediation building blocks needs the mediator den | 8 |
| med-binary | ipw | implementation_gap | method 'ipw' cannot estimate IncrementalMediation: a substitution or weighting estimator of the mediation building blocks needs the mediator | 8 |
| med-binary | parametric_gformula | implementation_gap | method 'parametric_gformula' cannot estimate InterventionalMediation: a substitution or weighting estimator of the mediation building blocks | 8 |
| med-binary | parametric_gformula | implementation_gap | method 'parametric_gformula' cannot estimate NaturalMediation: a substitution or weighting estimator of the mediation building blocks needs  | 8 |
| med-binary | parametric_gformula | implementation_gap | method 'parametric_gformula' cannot estimate IncrementalMediation: a substitution or weighting estimator of the mediation building blocks ne | 8 |
| med-binary | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate InterventionalMediation: the Riesz engine has no adapter for InterventionalMediation on this design; its | 8 |
| med-binary | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate NaturalMediation: the Riesz engine has no adapter for NaturalMediation on this design; its initial catal | 8 |
| med-binary | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate IncrementalMediation: the Riesz engine has no adapter for IncrementalMediation on this design; its initi | 8 |
| med-binary | sdr | implementation_gap | method 'sdr' cannot estimate InterventionalMediation: the sequential estimators fit a longitudinal design; a mediation effect is a point-tre | 8 |
| med-binary | sdr | implementation_gap | method 'sdr' cannot estimate NaturalMediation: the sequential estimators fit a longitudinal design; a mediation effect is a point-treatment  | 8 |
| med-binary | sdr | implementation_gap | method 'sdr' cannot estimate IncrementalMediation: the sequential estimators fit a longitudinal design; a mediation effect is a point-treatm | 8 |
| med-binary | tmle | invalid_declaration | a continuous outcome is rescaled to [0, 1] by its known range; declare it with Targeting(q_bounds=(lower, upper)) | 6 |
| med-binary | tmle | implementation_gap | a mediation fit does not yet take inference.simultaneous: the blocks and effects report pointwise intervals and no simultaneous band. X5 in  | 3 |
| med-binary | tmle | inference_gap | a mediation fit reports influence-curve intervals; no bootstrap of the three-tilt targeting step is built. F2 in docs/roadmap.md tracks this | 3 |
| med-binary | tmle | implementation_gap | a mediation fit does not yet take targeting.fluctuation: each tilt is a logistic submodel on the [0, 1] scale, and no linear tilt is derived | 3 |
| med-binary | tmle | implementation_gap | a mediation fit does not yet take cross_fitting.repeats: a median over repeated splits is not built. X5 in docs/roadmap.md tracks this. Fit  | 3 |
| med-binary | tmle | invalid_declaration | a mediation fit runs serially with no memory guard; runtime.n_jobs does not apply. Remove it. | 3 |
| med-multi | adaptive_iptw | implementation_gap | method 'adaptive_iptw' cannot estimate InterventionalMediation: a substitution or weighting estimator of the mediation building blocks needs | 8 |
| med-multi | adaptive_iptw | implementation_gap | method 'adaptive_iptw' cannot estimate NaturalMediation: a substitution or weighting estimator of the mediation building blocks needs the me | 8 |
| med-multi | atmle | invalid_declaration | method 'atmle' cannot estimate InterventionalMediation: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 8 |
| med-multi | atmle | invalid_declaration | method 'atmle' cannot estimate NaturalMediation: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 8 |
| med-multi | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate InterventionalMediation: no collaborative or doubly robust variant is derived for the three medi | 8 |
| med-multi | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate NaturalMediation: no collaborative or doubly robust variant is derived for the three mediation b | 8 |
| med-multi | drtmle | implementation_gap | method 'drtmle' cannot estimate InterventionalMediation: no collaborative or doubly robust variant is derived for the three mediation buildi | 8 |
| med-multi | drtmle | implementation_gap | method 'drtmle' cannot estimate NaturalMediation: no collaborative or doubly robust variant is derived for the three mediation building bloc | 8 |
| med-multi | ep | different_estimand | method 'ep' cannot estimate InterventionalMediation: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 8 |
| med-multi | ep | different_estimand | method 'ep' cannot estimate NaturalMediation: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 8 |
| med-multi | gcomp | implementation_gap | method 'gcomp' cannot estimate InterventionalMediation: a substitution or weighting estimator of the mediation building blocks needs the med | 8 |
| med-multi | gcomp | implementation_gap | method 'gcomp' cannot estimate NaturalMediation: a substitution or weighting estimator of the mediation building blocks needs the mediator d | 8 |
| med-multi | ipsi | implementation_gap | method 'ipsi' cannot estimate InterventionalMediation: the ipsi method fits longitudinal incremental means; the incremental mediation effect | 8 |
| med-multi | ipsi | implementation_gap | method 'ipsi' cannot estimate NaturalMediation: the ipsi method fits longitudinal incremental means; the incremental mediation effects of He | 8 |
| med-multi | ipw | implementation_gap | method 'ipw' cannot estimate InterventionalMediation: a substitution or weighting estimator of the mediation building blocks needs the media | 8 |
| med-multi | ipw | implementation_gap | method 'ipw' cannot estimate NaturalMediation: a substitution or weighting estimator of the mediation building blocks needs the mediator den | 8 |
| med-multi | parametric_gformula | implementation_gap | method 'parametric_gformula' cannot estimate InterventionalMediation: a substitution or weighting estimator of the mediation building blocks | 8 |
| med-multi | parametric_gformula | implementation_gap | method 'parametric_gformula' cannot estimate NaturalMediation: a substitution or weighting estimator of the mediation building blocks needs  | 8 |
| med-multi | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate InterventionalMediation: the Riesz engine has no adapter for InterventionalMediation on this design; its | 8 |
| med-multi | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate NaturalMediation: the Riesz engine has no adapter for NaturalMediation on this design; its initial catal | 8 |
| med-multi | sdr | implementation_gap | method 'sdr' cannot estimate InterventionalMediation: the sequential estimators fit a longitudinal design; a mediation effect is a point-tre | 8 |
| med-multi | sdr | implementation_gap | method 'sdr' cannot estimate NaturalMediation: the sequential estimators fit a longitudinal design; a mediation effect is a point-treatment  | 8 |
| med-multi | tmle | invalid_declaration | a continuous outcome is rescaled to [0, 1] by its known range; declare it with Targeting(q_bounds=(lower, upper)) | 4 |
| med-multi | tmle | implementation_gap | a mediation fit does not yet take inference.simultaneous: the blocks and effects report pointwise intervals and no simultaneous band. X5 in  | 2 |
| med-multi | tmle | inference_gap | a mediation fit reports influence-curve intervals; no bootstrap of the three-tilt targeting step is built. F2 in docs/roadmap.md tracks this | 2 |
| med-multi | tmle | implementation_gap | a mediation fit does not yet take targeting.fluctuation: each tilt is a logistic submodel on the [0, 1] scale, and no linear tilt is derived | 2 |
| med-multi | tmle | implementation_gap | a mediation fit does not yet take cross_fitting.repeats: a median over repeated splits is not built. X5 in docs/roadmap.md tracks this. Fit  | 2 |
| med-multi | tmle | invalid_declaration | a mediation fit runs serially with no memory guard; runtime.n_jobs does not apply. Remove it. | 2 |
| point-bin-bin | adaptive_iptw | inference_gap | AdaptiveIPTW reports a Wald interval from its influence curve only when the treatment mechanism is known. No registered study measures a boo | 7 |
| point-bin-bin | adaptive_iptw | invalid_declaration | AdaptiveIPTW fits no outcome regression, so fluctuation= does not apply. Remove it. | 7 |
| point-bin-bin | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate ATT: AdaptiveIPTW reports arm means, the means of known regimes, the natural-course mean, and the tar | 7 |
| point-bin-bin | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate ATC: AdaptiveIPTW reports arm means, the means of known regimes, the natural-course mean, and the tar | 7 |
| point-bin-bin | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate ConditionalContrast: adaptive_iptw has no projection target for a conditional contrast. A conditional | 7 |
| point-bin-bin | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate LearnedRuleValue: AdaptiveIPTW estimates arm means, the means of known regimes, the natural-course me | 7 |
| point-bin-bin | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate OptimalRuleValue: AdaptiveIPTW estimates arm means, the means of known regimes, the natural-course me | 7 |
| point-bin-bin | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate ModifiedTreatmentPolicy: AdaptiveIPTW estimates arm means, the means of known regimes, the natural-co | 7 |
| point-bin-bin | atmle | invalid_declaration | method 'atmle' cannot estimate ATE: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-bin-bin | atmle | invalid_declaration | method 'atmle' cannot estimate ATT: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-bin-bin | atmle | invalid_declaration | method 'atmle' cannot estimate ATC: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-bin-bin | atmle | invalid_declaration | method 'atmle' cannot estimate RiskRatio: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-bin-bin | atmle | invalid_declaration | method 'atmle' cannot estimate OddsRatio: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-bin-bin | atmle | invalid_declaration | method 'atmle' cannot estimate CounterfactualMean: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-bin-bin | atmle | invalid_declaration | method 'atmle' cannot estimate NaturalCourseMean: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-bin-bin | atmle | invalid_declaration | method 'atmle' cannot estimate PopulationAttributableRisk: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-bin-bin | atmle | invalid_declaration | method 'atmle' cannot estimate PopulationAttributableFraction: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-bin-bin | atmle | api_redirection | method 'atmle' cannot estimate ConditionalContrast: atmle has no projection target for a conditional contrast. A conditional contrast is fit | 7 |
| point-bin-bin | atmle | invalid_declaration | method 'atmle' cannot estimate LearnedRuleValue: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-bin-bin | atmle | invalid_declaration | method 'atmle' cannot estimate OptimalRuleValue: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-bin-bin | atmle | invalid_declaration | method 'atmle' cannot estimate ModifiedTreatmentPolicy: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-bin-bin | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate ATT: no collaborative score is evidenced for this functional. F5 in docs/roadmap.md tracks this. | 7 |
| point-bin-bin | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate ATC: no collaborative score is evidenced for this functional. F5 in docs/roadmap.md tracks this. | 7 |
| point-bin-bin | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate NaturalCourseMean: no collaborative score is evidenced for this functional. X62 in docs/roadmap. | 7 |
| point-bin-bin | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate PopulationAttributableRisk: no collaborative score is evidenced for this functional. X62 in docs | 7 |
| point-bin-bin | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate PopulationAttributableFraction: no collaborative score is evidenced for this functional. X62 in  | 7 |
| point-bin-bin | collaborative_tmle | implementation_gap | Only the per-arm outcome-adaptive C-TMLE (strategy='oat', oat_design='per_arm') fits a projection, as a point estimate. A selector path choo | 7 |
| point-bin-bin | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate LearnedRuleValue: no collaborative or doubly robust learned-rule result was reviewed. F27 in doc | 7 |
| point-bin-bin | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate OptimalRuleValue: no collaborative or doubly robust learned-rule result was reviewed. F27 in doc | 7 |
| point-bin-bin | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate ModifiedTreatmentPolicy: no collaborative score is evidenced for this functional. F5 in docs/roa | 7 |
| point-bin-bin | drtmle | implementation_gap | method 'drtmle' cannot estimate ATT: no reduced-dimension correction is evidenced for this functional. F5 in docs/roadmap.md tracks this. Fi | 7 |
| point-bin-bin | drtmle | implementation_gap | method 'drtmle' cannot estimate ATC: no reduced-dimension correction is evidenced for this functional. F5 in docs/roadmap.md tracks this. Fi | 7 |
| point-bin-bin | drtmle | implementation_gap | method 'drtmle' cannot estimate NaturalCourseMean: no reduced-dimension correction is evidenced for this functional. X62 in docs/roadmap.md  | 7 |
| point-bin-bin | drtmle | implementation_gap | method 'drtmle' cannot estimate PopulationAttributableRisk: no reduced-dimension correction is evidenced for this functional. X62 in docs/ro | 7 |
| point-bin-bin | drtmle | implementation_gap | method 'drtmle' cannot estimate PopulationAttributableFraction: no reduced-dimension correction is evidenced for this functional. X62 in doc | 7 |
| point-bin-bin | drtmle | implementation_gap | method 'drtmle' cannot estimate LearnedRuleValue: no collaborative or doubly robust learned-rule result was reviewed. F27 in docs/roadmap.md | 7 |
| point-bin-bin | drtmle | implementation_gap | method 'drtmle' cannot estimate OptimalRuleValue: no collaborative or doubly robust learned-rule result was reviewed. F27 in docs/roadmap.md | 7 |
| point-bin-bin | drtmle | implementation_gap | method 'drtmle' cannot estimate ModifiedTreatmentPolicy: no reduced-dimension correction is evidenced for this functional. F5 in docs/roadma | 7 |
| point-bin-bin | ep | different_estimand | method 'ep' cannot estimate ATE: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-bin-bin | ep | different_estimand | method 'ep' cannot estimate ATT: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-bin-bin | ep | different_estimand | method 'ep' cannot estimate ATC: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-bin-bin | ep | different_estimand | method 'ep' cannot estimate RiskRatio: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-bin-bin | ep | different_estimand | method 'ep' cannot estimate OddsRatio: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-bin-bin | ep | different_estimand | method 'ep' cannot estimate CounterfactualMean: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-bin-bin | ep | different_estimand | method 'ep' cannot estimate NaturalCourseMean: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-bin-bin | ep | different_estimand | method 'ep' cannot estimate PopulationAttributableRisk: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-bin-bin | ep | different_estimand | method 'ep' cannot estimate PopulationAttributableFraction: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-bin-bin | ep | different_estimand | method 'ep' cannot estimate LearnedRuleValue: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-bin-bin | ep | different_estimand | method 'ep' cannot estimate OptimalRuleValue: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-bin-bin | ep | different_estimand | method 'ep' cannot estimate ModifiedTreatmentPolicy: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-bin-bin | ep | inference_gap | The EP learner reports the conditional effect curve without confidence intervals. Its source (van der Laan, Carone and Luedtke, arXiv:2402.0 | 2 |
| point-bin-bin | ep | invalid_declaration | EPMethod does not read cross_fit=False: the debiasing regression pools every row with its own out-of-fold nuisances from one split, and fits | 1 |
| point-bin-bin | ep | invalid_declaration | EPMethod does not read fluctuation: the EP learner fits no fluctuation, so these settings would change nothing. Remove these settings, or de | 1 |
| point-bin-bin | ep | invalid_declaration | EPMethod does not read repeats above 1: the debiasing regression pools every row with its own out-of-fold nuisances from one split, and fits | 1 |
| point-bin-bin | gcomp | api_redirection | method 'gcomp' cannot estimate ATE: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longitudina | 7 |
| point-bin-bin | gcomp | api_redirection | method 'gcomp' cannot estimate ATT: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longitudina | 7 |
| point-bin-bin | gcomp | api_redirection | method 'gcomp' cannot estimate ATC: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longitudina | 7 |
| point-bin-bin | gcomp | api_redirection | method 'gcomp' cannot estimate RiskRatio: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longi | 7 |
| point-bin-bin | gcomp | api_redirection | method 'gcomp' cannot estimate OddsRatio: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longi | 7 |
| point-bin-bin | gcomp | api_redirection | method 'gcomp' cannot estimate CounterfactualMean: sequential g-computation, sequential IPW and the parametric g-formula are the baselines o | 7 |
| point-bin-bin | gcomp | api_redirection | method 'gcomp' cannot estimate NaturalCourseMean: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 7 |
| point-bin-bin | gcomp | api_redirection | method 'gcomp' cannot estimate PopulationAttributableRisk: sequential g-computation, sequential IPW and the parametric g-formula are the bas | 7 |
| point-bin-bin | gcomp | api_redirection | method 'gcomp' cannot estimate PopulationAttributableFraction: sequential g-computation, sequential IPW and the parametric g-formula are the | 7 |
| point-bin-bin | gcomp | api_redirection | method 'gcomp' cannot estimate ConditionalContrast: sequential g-computation, sequential IPW and the parametric g-formula are the baselines  | 7 |
| point-bin-bin | gcomp | api_redirection | method 'gcomp' cannot estimate LearnedRuleValue: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of  | 7 |
| point-bin-bin | gcomp | api_redirection | method 'gcomp' cannot estimate OptimalRuleValue: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of  | 7 |
| point-bin-bin | gcomp | api_redirection | method 'gcomp' cannot estimate ModifiedTreatmentPolicy: sequential g-computation, sequential IPW and the parametric g-formula are the baseli | 7 |
| point-bin-bin | ipsi | api_redirection | method 'ipsi' cannot estimate ATE: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a one-node | 7 |
| point-bin-bin | ipsi | api_redirection | method 'ipsi' cannot estimate ATT: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a one-node | 7 |
| point-bin-bin | ipsi | api_redirection | method 'ipsi' cannot estimate ATC: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a one-node | 7 |
| point-bin-bin | ipsi | api_redirection | method 'ipsi' cannot estimate RiskRatio: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a on | 7 |
| point-bin-bin | ipsi | api_redirection | method 'ipsi' cannot estimate OddsRatio: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a on | 7 |
| point-bin-bin | ipsi | api_redirection | method 'ipsi' cannot estimate CounterfactualMean: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or  | 7 |
| point-bin-bin | ipsi | api_redirection | method 'ipsi' cannot estimate NaturalCourseMean: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or p | 7 |
| point-bin-bin | ipsi | api_redirection | method 'ipsi' cannot estimate PopulationAttributableRisk: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[.. | 7 |
| point-bin-bin | ipsi | api_redirection | method 'ipsi' cannot estimate PopulationAttributableFraction: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental | 7 |
| point-bin-bin | ipsi | api_redirection | method 'ipsi' cannot estimate ConditionalContrast: ipsi has no projection target for a conditional contrast. A conditional contrast is fitte | 7 |
| point-bin-bin | ipsi | api_redirection | method 'ipsi' cannot estimate LearnedRuleValue: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pa | 7 |
| point-bin-bin | ipsi | api_redirection | method 'ipsi' cannot estimate OptimalRuleValue: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pa | 7 |
| point-bin-bin | ipsi | api_redirection | method 'ipsi' cannot estimate ModifiedTreatmentPolicy: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]) | 7 |
| point-bin-bin | ipw | api_redirection | method 'ipw' cannot estimate ATE: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle or co | 7 |
| point-bin-bin | ipw | api_redirection | method 'ipw' cannot estimate ATT: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle or co | 7 |
| point-bin-bin | ipw | api_redirection | method 'ipw' cannot estimate ATC: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle or co | 7 |
| point-bin-bin | ipw | api_redirection | method 'ipw' cannot estimate RiskRatio: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle | 7 |
| point-bin-bin | ipw | api_redirection | method 'ipw' cannot estimate OddsRatio: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle | 7 |
| point-bin-bin | ipw | api_redirection | method 'ipw' cannot estimate CounterfactualMean: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tml | 7 |
| point-bin-bin | ipw | api_redirection | method 'ipw' cannot estimate NaturalCourseMean: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle | 7 |
| point-bin-bin | ipw | api_redirection | method 'ipw' cannot estimate PopulationAttributableRisk: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional  | 7 |
| point-bin-bin | ipw | api_redirection | method 'ipw' cannot estimate PopulationAttributableFraction: sequential IPW is the baseline of a longitudinal fit. A point-treatment functio | 7 |
| point-bin-bin | ipw | api_redirection | method 'ipw' cannot estimate ConditionalContrast: sequential IPW is the baseline of a longitudinal fit. Fit method='tmle' with a fixed basis | 7 |
| point-bin-bin | ipw | api_redirection | method 'ipw' cannot estimate LearnedRuleValue: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, | 7 |
| point-bin-bin | ipw | api_redirection | method 'ipw' cannot estimate OptimalRuleValue: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, | 7 |
| point-bin-bin | ipw | api_redirection | method 'ipw' cannot estimate ModifiedTreatmentPolicy: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fit | 7 |
| point-bin-bin | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ATE: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 7 |
| point-bin-bin | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ATT: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 7 |
| point-bin-bin | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ATC: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 7 |
| point-bin-bin | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate RiskRatio: sequential g-computation, sequential IPW and the parametric g-formula are the baseli | 7 |
| point-bin-bin | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate OddsRatio: sequential g-computation, sequential IPW and the parametric g-formula are the baseli | 7 |
| point-bin-bin | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate CounterfactualMean: sequential g-computation, sequential IPW and the parametric g-formula are t | 7 |
| point-bin-bin | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate NaturalCourseMean: sequential g-computation, sequential IPW and the parametric g-formula are th | 7 |
| point-bin-bin | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate PopulationAttributableRisk: sequential g-computation, sequential IPW and the parametric g-formu | 7 |
| point-bin-bin | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate PopulationAttributableFraction: sequential g-computation, sequential IPW and the parametric g-f | 7 |
| point-bin-bin | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ConditionalContrast: sequential g-computation, sequential IPW and the parametric g-formula are  | 7 |
| point-bin-bin | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate LearnedRuleValue: sequential g-computation, sequential IPW and the parametric g-formula are the | 7 |
| point-bin-bin | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate OptimalRuleValue: sequential g-computation, sequential IPW and the parametric g-formula are the | 7 |
| point-bin-bin | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ModifiedTreatmentPolicy: sequential g-computation, sequential IPW and the parametric g-formula  | 7 |
| point-bin-bin | riesz_tmle | implementation_gap | the default dictionary for stage 0 (paper stage 1) has 327681 columns at this training size, above the 4,096 the minimum-distance solver acc | 20 |
| point-bin-bin | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate ATT: the ATT and ATC divide by an estimated arm share, and the Riesz engine has no ratio or conditional- | 7 |
| point-bin-bin | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate ATC: the ATT and ATC divide by an estimated arm share, and the Riesz engine has no ratio or conditional- | 7 |
| point-bin-bin | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate NaturalCourseMean: a natural-course or attributable target composes the observed mean with counterfactua | 7 |
| point-bin-bin | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate PopulationAttributableRisk: a natural-course or attributable target composes the observed mean with coun | 7 |
| point-bin-bin | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate PopulationAttributableFraction: a natural-course or attributable target composes the observed mean with  | 7 |
| point-bin-bin | riesz_tmle | api_redirection | method 'riesz_tmle' cannot estimate ConditionalContrast: riesz_tmle has no projection target for a conditional contrast. A conditional contr | 7 |
| point-bin-bin | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate LearnedRuleValue: the value of a rule learned from the data is a data-adaptive parameter, and the Riesz  | 7 |
| point-bin-bin | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate OptimalRuleValue: the value of a rule learned from the data is a data-adaptive parameter, and the Riesz  | 7 |
| point-bin-bin | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate ModifiedTreatmentPolicy: this policy is outside the Riesz engine's initial catalog: a longitudinal node, | 7 |
| point-bin-bin | riesz_tmle | inference_gap | a direct representer is a cross-fitted minimum-distance fit (Chernozhukov, Newey and Singh 2022, equation (3.7)); an in-sample fit has no ra | 4 |
| point-bin-bin | riesz_tmle | implementation_gap | the full-refit bootstrap is not evidenced for the Riesz engine. R2 in docs/roadmap.md tracks this. Use the influence-curve interval, the def | 4 |
| point-bin-bin | sdr | api_redirection | method 'sdr' cannot estimate ATE: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional fits tm | 7 |
| point-bin-bin | sdr | api_redirection | method 'sdr' cannot estimate ATT: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional fits tm | 7 |
| point-bin-bin | sdr | api_redirection | method 'sdr' cannot estimate ATC: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional fits tm | 7 |
| point-bin-bin | sdr | api_redirection | method 'sdr' cannot estimate RiskRatio: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional f | 7 |
| point-bin-bin | sdr | api_redirection | method 'sdr' cannot estimate OddsRatio: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional f | 7 |
| point-bin-bin | sdr | api_redirection | method 'sdr' cannot estimate CounterfactualMean: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment fun | 7 |
| point-bin-bin | sdr | api_redirection | method 'sdr' cannot estimate NaturalCourseMean: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment func | 7 |
| point-bin-bin | sdr | api_redirection | method 'sdr' cannot estimate PopulationAttributableRisk: the SDR estimator is the sequential regression of a longitudinal fit. A point-treat | 7 |
| point-bin-bin | sdr | api_redirection | method 'sdr' cannot estimate PopulationAttributableFraction: the SDR estimator is the sequential regression of a longitudinal fit. A point-t | 7 |
| point-bin-bin | sdr | api_redirection | method 'sdr' cannot estimate ConditionalContrast: sdr has no projection target for a conditional contrast. A conditional contrast is fitted  | 7 |
| point-bin-bin | sdr | api_redirection | method 'sdr' cannot estimate LearnedRuleValue: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment funct | 7 |
| point-bin-bin | sdr | api_redirection | method 'sdr' cannot estimate OptimalRuleValue: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment funct | 7 |
| point-bin-bin | sdr | api_redirection | method 'sdr' cannot estimate ModifiedTreatmentPolicy: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatmen | 7 |
| point-bin-bin | tmle | invalid_declaration | policy '+0.5' maps 600 rows of treatment 'A' to values that are not levels of the node (first: 0.5). A policy on a categorical node must map | 7 |
| point-bin-bin | tmle | inference_gap | the learned-rule value refuses the full-refit bootstrap (n_bootstrap=20). Each resample relearns the rules, so each draw has a different tar | 2 |
| point-bin-bounded | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate ATT: AdaptiveIPTW reports arm means, the means of known regimes, the natural-course mean, and the tar | 8 |
| point-bin-bounded | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate ConditionalContrast: adaptive_iptw has no projection target for a conditional contrast. A conditional | 8 |
| point-bin-bounded | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate LearnedRuleValue: AdaptiveIPTW estimates arm means, the means of known regimes, the natural-course me | 8 |
| point-bin-bounded | adaptive_iptw | invalid_declaration | AdaptiveIPTW fits no outcome regression, so q_bounds= does not apply. Remove it. | 4 |
| point-bin-bounded | adaptive_iptw | inference_gap | AdaptiveIPTW reports a Wald interval from its influence curve only when the treatment mechanism is known. No registered study measures a boo | 4 |
| point-bin-bounded | adaptive_iptw | invalid_declaration | AdaptiveIPTW fits no outcome regression, so fluctuation= does not apply. Remove it. | 4 |
| point-bin-bounded | atmle | invalid_declaration | method 'atmle' cannot estimate ATE: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 8 |
| point-bin-bounded | atmle | invalid_declaration | method 'atmle' cannot estimate ATT: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 8 |
| point-bin-bounded | atmle | invalid_declaration | method 'atmle' cannot estimate CounterfactualMean: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 8 |
| point-bin-bounded | atmle | invalid_declaration | method 'atmle' cannot estimate NaturalCourseMean: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 8 |
| point-bin-bounded | atmle | invalid_declaration | method 'atmle' cannot estimate PopulationAttributableRisk: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 8 |
| point-bin-bounded | atmle | api_redirection | method 'atmle' cannot estimate ConditionalContrast: atmle has no projection target for a conditional contrast. A conditional contrast is fit | 8 |
| point-bin-bounded | atmle | invalid_declaration | method 'atmle' cannot estimate LearnedRuleValue: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 8 |
| point-bin-bounded | collaborative_tmle | invalid_declaration | a cross-fitted fit of a continuous outcome (Y, family='gaussian') needs a declared q_bounds. With q_bounds=None the outcome scale is taken f | 12 |
| point-bin-bounded | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate ATT: no collaborative score is evidenced for this functional. F5 in docs/roadmap.md tracks this. | 8 |
| point-bin-bounded | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate NaturalCourseMean: no collaborative score is evidenced for this functional. X62 in docs/roadmap. | 8 |
| point-bin-bounded | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate PopulationAttributableRisk: no collaborative score is evidenced for this functional. X62 in docs | 8 |
| point-bin-bounded | collaborative_tmle | implementation_gap | Only the per-arm outcome-adaptive C-TMLE (strategy='oat', oat_design='per_arm') fits a projection, as a point estimate. A selector path choo | 8 |
| point-bin-bounded | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate LearnedRuleValue: no collaborative or doubly robust learned-rule result was reviewed. F27 in doc | 8 |
| point-bin-bounded | drtmle | invalid_declaration | a cross-fitted fit of a continuous outcome (Y, family='gaussian') needs a declared q_bounds. With q_bounds=None the outcome scale is taken f | 18 |
| point-bin-bounded | drtmle | implementation_gap | method 'drtmle' cannot estimate ATT: no reduced-dimension correction is evidenced for this functional. F5 in docs/roadmap.md tracks this. Fi | 8 |
| point-bin-bounded | drtmle | implementation_gap | method 'drtmle' cannot estimate NaturalCourseMean: no reduced-dimension correction is evidenced for this functional. X62 in docs/roadmap.md  | 8 |
| point-bin-bounded | drtmle | implementation_gap | method 'drtmle' cannot estimate PopulationAttributableRisk: no reduced-dimension correction is evidenced for this functional. X62 in docs/ro | 8 |
| point-bin-bounded | drtmle | implementation_gap | method 'drtmle' cannot estimate LearnedRuleValue: no collaborative or doubly robust learned-rule result was reviewed. F27 in docs/roadmap.md | 8 |
| point-bin-bounded | ep | different_estimand | method 'ep' cannot estimate ATE: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 8 |
| point-bin-bounded | ep | different_estimand | method 'ep' cannot estimate ATT: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 8 |
| point-bin-bounded | ep | different_estimand | method 'ep' cannot estimate CounterfactualMean: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 8 |
| point-bin-bounded | ep | different_estimand | method 'ep' cannot estimate NaturalCourseMean: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 8 |
| point-bin-bounded | ep | different_estimand | method 'ep' cannot estimate PopulationAttributableRisk: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 8 |
| point-bin-bounded | ep | different_estimand | method 'ep' cannot estimate LearnedRuleValue: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 8 |
| point-bin-bounded | ep | invalid_declaration | a cross-fitted fit of a continuous outcome (Y, family='gaussian') needs a declared q_bounds. With q_bounds=None the outcome scale is taken f | 2 |
| point-bin-bounded | ep | inference_gap | The EP learner reports the conditional effect curve without confidence intervals. Its source (van der Laan, Carone and Luedtke, arXiv:2402.0 | 2 |
| point-bin-bounded | ep | invalid_declaration | EPMethod does not read cross_fit=False: the debiasing regression pools every row with its own out-of-fold nuisances from one split, and fits | 1 |
| point-bin-bounded | ep | invalid_declaration | EPMethod does not read fluctuation: the EP learner fits no fluctuation, so these settings would change nothing. Remove these settings, or de | 1 |
| point-bin-bounded | ep | invalid_declaration | EPMethod does not read repeats above 1: the debiasing regression pools every row with its own out-of-fold nuisances from one split, and fits | 1 |
| point-bin-bounded | gcomp | api_redirection | method 'gcomp' cannot estimate ATE: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longitudina | 8 |
| point-bin-bounded | gcomp | api_redirection | method 'gcomp' cannot estimate ATT: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longitudina | 8 |
| point-bin-bounded | gcomp | api_redirection | method 'gcomp' cannot estimate CounterfactualMean: sequential g-computation, sequential IPW and the parametric g-formula are the baselines o | 8 |
| point-bin-bounded | gcomp | api_redirection | method 'gcomp' cannot estimate NaturalCourseMean: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 8 |
| point-bin-bounded | gcomp | api_redirection | method 'gcomp' cannot estimate PopulationAttributableRisk: sequential g-computation, sequential IPW and the parametric g-formula are the bas | 8 |
| point-bin-bounded | gcomp | api_redirection | method 'gcomp' cannot estimate ConditionalContrast: sequential g-computation, sequential IPW and the parametric g-formula are the baselines  | 8 |
| point-bin-bounded | gcomp | api_redirection | method 'gcomp' cannot estimate LearnedRuleValue: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of  | 8 |
| point-bin-bounded | ipsi | api_redirection | method 'ipsi' cannot estimate ATE: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a one-node | 8 |
| point-bin-bounded | ipsi | api_redirection | method 'ipsi' cannot estimate ATT: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a one-node | 8 |
| point-bin-bounded | ipsi | api_redirection | method 'ipsi' cannot estimate CounterfactualMean: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or  | 8 |
| point-bin-bounded | ipsi | api_redirection | method 'ipsi' cannot estimate NaturalCourseMean: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or p | 8 |
| point-bin-bounded | ipsi | api_redirection | method 'ipsi' cannot estimate PopulationAttributableRisk: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[.. | 8 |
| point-bin-bounded | ipsi | api_redirection | method 'ipsi' cannot estimate ConditionalContrast: ipsi has no projection target for a conditional contrast. A conditional contrast is fitte | 8 |
| point-bin-bounded | ipsi | api_redirection | method 'ipsi' cannot estimate LearnedRuleValue: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pa | 8 |
| point-bin-bounded | ipw | api_redirection | method 'ipw' cannot estimate ATE: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle or co | 8 |
| point-bin-bounded | ipw | api_redirection | method 'ipw' cannot estimate ATT: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle or co | 8 |
| point-bin-bounded | ipw | api_redirection | method 'ipw' cannot estimate CounterfactualMean: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tml | 8 |
| point-bin-bounded | ipw | api_redirection | method 'ipw' cannot estimate NaturalCourseMean: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle | 8 |
| point-bin-bounded | ipw | api_redirection | method 'ipw' cannot estimate PopulationAttributableRisk: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional  | 8 |
| point-bin-bounded | ipw | api_redirection | method 'ipw' cannot estimate ConditionalContrast: sequential IPW is the baseline of a longitudinal fit. Fit method='tmle' with a fixed basis | 8 |
| point-bin-bounded | ipw | api_redirection | method 'ipw' cannot estimate LearnedRuleValue: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, | 8 |
| point-bin-bounded | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ATE: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 8 |
| point-bin-bounded | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ATT: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 8 |
| point-bin-bounded | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate CounterfactualMean: sequential g-computation, sequential IPW and the parametric g-formula are t | 8 |
| point-bin-bounded | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate NaturalCourseMean: sequential g-computation, sequential IPW and the parametric g-formula are th | 8 |
| point-bin-bounded | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate PopulationAttributableRisk: sequential g-computation, sequential IPW and the parametric g-formu | 8 |
| point-bin-bounded | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ConditionalContrast: sequential g-computation, sequential IPW and the parametric g-formula are  | 8 |
| point-bin-bounded | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate LearnedRuleValue: sequential g-computation, sequential IPW and the parametric g-formula are the | 8 |
| point-bin-bounded | riesz_tmle | invalid_declaration | a cross-fitted fit of a continuous outcome (Y, family='gaussian') needs a declared q_bounds. With q_bounds=None the outcome scale is taken f | 10 |
| point-bin-bounded | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate ATT: the ATT and ATC divide by an estimated arm share, and the Riesz engine has no ratio or conditional- | 8 |
| point-bin-bounded | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate NaturalCourseMean: a natural-course or attributable target composes the observed mean with counterfactua | 8 |
| point-bin-bounded | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate PopulationAttributableRisk: a natural-course or attributable target composes the observed mean with coun | 8 |
| point-bin-bounded | riesz_tmle | api_redirection | method 'riesz_tmle' cannot estimate ConditionalContrast: riesz_tmle has no projection target for a conditional contrast. A conditional contr | 8 |
| point-bin-bounded | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate LearnedRuleValue: the value of a rule learned from the data is a data-adaptive parameter, and the Riesz  | 8 |
| point-bin-bounded | riesz_tmle | inference_gap | a direct representer is a cross-fitted minimum-distance fit (Chernozhukov, Newey and Singh 2022, equation (3.7)); an in-sample fit has no ra | 2 |
| point-bin-bounded | riesz_tmle | implementation_gap | the default dictionary for stage 0 (paper stage 1) has 327681 columns at this training size, above the 4,096 the minimum-distance solver acc | 2 |
| point-bin-bounded | riesz_tmle | implementation_gap | the full-refit bootstrap is not evidenced for the Riesz engine. R2 in docs/roadmap.md tracks this. Use the influence-curve interval, the def | 2 |
| point-bin-bounded | sdr | api_redirection | method 'sdr' cannot estimate ATE: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional fits tm | 8 |
| point-bin-bounded | sdr | api_redirection | method 'sdr' cannot estimate ATT: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional fits tm | 8 |
| point-bin-bounded | sdr | api_redirection | method 'sdr' cannot estimate CounterfactualMean: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment fun | 8 |
| point-bin-bounded | sdr | api_redirection | method 'sdr' cannot estimate NaturalCourseMean: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment func | 8 |
| point-bin-bounded | sdr | api_redirection | method 'sdr' cannot estimate PopulationAttributableRisk: the SDR estimator is the sequential regression of a longitudinal fit. A point-treat | 8 |
| point-bin-bounded | sdr | api_redirection | method 'sdr' cannot estimate ConditionalContrast: sdr has no projection target for a conditional contrast. A conditional contrast is fitted  | 8 |
| point-bin-bounded | sdr | api_redirection | method 'sdr' cannot estimate LearnedRuleValue: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment funct | 8 |
| point-bin-bounded | tmle | invalid_declaration | a cross-fitted fit of a continuous outcome (Y, family='gaussian') needs a declared q_bounds. With q_bounds=None the outcome scale is taken f | 41 |
| point-bin-bounded | tmle | inference_gap | the learned-rule value refuses the full-refit bootstrap (n_bootstrap=20). Each resample relearns the rules, so each draw has a different tar | 1 |
| point-bin-cont | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate ATT: AdaptiveIPTW reports arm means, the means of known regimes, the natural-course mean, and the tar | 8 |
| point-bin-cont | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate ConditionalContrast: adaptive_iptw has no projection target for a conditional contrast. A conditional | 8 |
| point-bin-cont | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate LearnedRuleValue: AdaptiveIPTW estimates arm means, the means of known regimes, the natural-course me | 8 |
| point-bin-cont | adaptive_iptw | invalid_declaration | AdaptiveIPTW fits no outcome regression, so q_bounds= does not apply. Remove it. | 4 |
| point-bin-cont | adaptive_iptw | inference_gap | AdaptiveIPTW reports a Wald interval from its influence curve only when the treatment mechanism is known. No registered study measures a boo | 4 |
| point-bin-cont | adaptive_iptw | invalid_declaration | AdaptiveIPTW fits no outcome regression, so fluctuation= does not apply. Remove it. | 4 |
| point-bin-cont | atmle | invalid_declaration | method 'atmle' cannot estimate ATE: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 8 |
| point-bin-cont | atmle | invalid_declaration | method 'atmle' cannot estimate ATT: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 8 |
| point-bin-cont | atmle | invalid_declaration | method 'atmle' cannot estimate CounterfactualMean: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 8 |
| point-bin-cont | atmle | invalid_declaration | method 'atmle' cannot estimate NaturalCourseMean: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 8 |
| point-bin-cont | atmle | invalid_declaration | method 'atmle' cannot estimate PopulationAttributableRisk: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 8 |
| point-bin-cont | atmle | api_redirection | method 'atmle' cannot estimate ConditionalContrast: atmle has no projection target for a conditional contrast. A conditional contrast is fit | 8 |
| point-bin-cont | atmle | invalid_declaration | method 'atmle' cannot estimate LearnedRuleValue: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 8 |
| point-bin-cont | collaborative_tmle | invalid_declaration | a cross-fitted fit of a continuous outcome (Y, family='gaussian') needs a declared q_bounds. With q_bounds=None the outcome scale is taken f | 12 |
| point-bin-cont | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate ATT: no collaborative score is evidenced for this functional. F5 in docs/roadmap.md tracks this. | 8 |
| point-bin-cont | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate NaturalCourseMean: no collaborative score is evidenced for this functional. X62 in docs/roadmap. | 8 |
| point-bin-cont | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate PopulationAttributableRisk: no collaborative score is evidenced for this functional. X62 in docs | 8 |
| point-bin-cont | collaborative_tmle | implementation_gap | Only the per-arm outcome-adaptive C-TMLE (strategy='oat', oat_design='per_arm') fits a projection, as a point estimate. A selector path choo | 8 |
| point-bin-cont | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate LearnedRuleValue: no collaborative or doubly robust learned-rule result was reviewed. F27 in doc | 8 |
| point-bin-cont | drtmle | invalid_declaration | a cross-fitted fit of a continuous outcome (Y, family='gaussian') needs a declared q_bounds. With q_bounds=None the outcome scale is taken f | 18 |
| point-bin-cont | drtmle | implementation_gap | method 'drtmle' cannot estimate ATT: no reduced-dimension correction is evidenced for this functional. F5 in docs/roadmap.md tracks this. Fi | 8 |
| point-bin-cont | drtmle | implementation_gap | method 'drtmle' cannot estimate NaturalCourseMean: no reduced-dimension correction is evidenced for this functional. X62 in docs/roadmap.md  | 8 |
| point-bin-cont | drtmle | implementation_gap | method 'drtmle' cannot estimate PopulationAttributableRisk: no reduced-dimension correction is evidenced for this functional. X62 in docs/ro | 8 |
| point-bin-cont | drtmle | implementation_gap | method 'drtmle' cannot estimate LearnedRuleValue: no collaborative or doubly robust learned-rule result was reviewed. F27 in docs/roadmap.md | 8 |
| point-bin-cont | ep | different_estimand | method 'ep' cannot estimate ATE: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 8 |
| point-bin-cont | ep | different_estimand | method 'ep' cannot estimate ATT: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 8 |
| point-bin-cont | ep | different_estimand | method 'ep' cannot estimate CounterfactualMean: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 8 |
| point-bin-cont | ep | different_estimand | method 'ep' cannot estimate NaturalCourseMean: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 8 |
| point-bin-cont | ep | different_estimand | method 'ep' cannot estimate PopulationAttributableRisk: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 8 |
| point-bin-cont | ep | different_estimand | method 'ep' cannot estimate LearnedRuleValue: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 8 |
| point-bin-cont | ep | invalid_declaration | a cross-fitted fit of a continuous outcome (Y, family='gaussian') needs a declared q_bounds. With q_bounds=None the outcome scale is taken f | 2 |
| point-bin-cont | ep | inference_gap | The EP learner reports the conditional effect curve without confidence intervals. Its source (van der Laan, Carone and Luedtke, arXiv:2402.0 | 2 |
| point-bin-cont | ep | invalid_declaration | EPMethod does not read cross_fit=False: the debiasing regression pools every row with its own out-of-fold nuisances from one split, and fits | 1 |
| point-bin-cont | ep | invalid_declaration | EPMethod does not read fluctuation: the EP learner fits no fluctuation, so these settings would change nothing. Remove these settings, or de | 1 |
| point-bin-cont | ep | invalid_declaration | EPMethod does not read repeats above 1: the debiasing regression pools every row with its own out-of-fold nuisances from one split, and fits | 1 |
| point-bin-cont | gcomp | api_redirection | method 'gcomp' cannot estimate ATE: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longitudina | 8 |
| point-bin-cont | gcomp | api_redirection | method 'gcomp' cannot estimate ATT: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longitudina | 8 |
| point-bin-cont | gcomp | api_redirection | method 'gcomp' cannot estimate CounterfactualMean: sequential g-computation, sequential IPW and the parametric g-formula are the baselines o | 8 |
| point-bin-cont | gcomp | api_redirection | method 'gcomp' cannot estimate NaturalCourseMean: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 8 |
| point-bin-cont | gcomp | api_redirection | method 'gcomp' cannot estimate PopulationAttributableRisk: sequential g-computation, sequential IPW and the parametric g-formula are the bas | 8 |
| point-bin-cont | gcomp | api_redirection | method 'gcomp' cannot estimate ConditionalContrast: sequential g-computation, sequential IPW and the parametric g-formula are the baselines  | 8 |
| point-bin-cont | gcomp | api_redirection | method 'gcomp' cannot estimate LearnedRuleValue: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of  | 8 |
| point-bin-cont | ipsi | api_redirection | method 'ipsi' cannot estimate ATE: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a one-node | 8 |
| point-bin-cont | ipsi | api_redirection | method 'ipsi' cannot estimate ATT: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a one-node | 8 |
| point-bin-cont | ipsi | api_redirection | method 'ipsi' cannot estimate CounterfactualMean: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or  | 8 |
| point-bin-cont | ipsi | api_redirection | method 'ipsi' cannot estimate NaturalCourseMean: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or p | 8 |
| point-bin-cont | ipsi | api_redirection | method 'ipsi' cannot estimate PopulationAttributableRisk: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[.. | 8 |
| point-bin-cont | ipsi | api_redirection | method 'ipsi' cannot estimate ConditionalContrast: ipsi has no projection target for a conditional contrast. A conditional contrast is fitte | 8 |
| point-bin-cont | ipsi | api_redirection | method 'ipsi' cannot estimate LearnedRuleValue: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pa | 8 |
| point-bin-cont | ipw | api_redirection | method 'ipw' cannot estimate ATE: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle or co | 8 |
| point-bin-cont | ipw | api_redirection | method 'ipw' cannot estimate ATT: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle or co | 8 |
| point-bin-cont | ipw | api_redirection | method 'ipw' cannot estimate CounterfactualMean: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tml | 8 |
| point-bin-cont | ipw | api_redirection | method 'ipw' cannot estimate NaturalCourseMean: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle | 8 |
| point-bin-cont | ipw | api_redirection | method 'ipw' cannot estimate PopulationAttributableRisk: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional  | 8 |
| point-bin-cont | ipw | api_redirection | method 'ipw' cannot estimate ConditionalContrast: sequential IPW is the baseline of a longitudinal fit. Fit method='tmle' with a fixed basis | 8 |
| point-bin-cont | ipw | api_redirection | method 'ipw' cannot estimate LearnedRuleValue: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, | 8 |
| point-bin-cont | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ATE: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 8 |
| point-bin-cont | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ATT: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 8 |
| point-bin-cont | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate CounterfactualMean: sequential g-computation, sequential IPW and the parametric g-formula are t | 8 |
| point-bin-cont | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate NaturalCourseMean: sequential g-computation, sequential IPW and the parametric g-formula are th | 8 |
| point-bin-cont | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate PopulationAttributableRisk: sequential g-computation, sequential IPW and the parametric g-formu | 8 |
| point-bin-cont | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ConditionalContrast: sequential g-computation, sequential IPW and the parametric g-formula are  | 8 |
| point-bin-cont | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate LearnedRuleValue: sequential g-computation, sequential IPW and the parametric g-formula are the | 8 |
| point-bin-cont | riesz_tmle | invalid_declaration | a cross-fitted fit of a continuous outcome (Y, family='gaussian') needs a declared q_bounds. With q_bounds=None the outcome scale is taken f | 10 |
| point-bin-cont | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate ATT: the ATT and ATC divide by an estimated arm share, and the Riesz engine has no ratio or conditional- | 8 |
| point-bin-cont | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate NaturalCourseMean: a natural-course or attributable target composes the observed mean with counterfactua | 8 |
| point-bin-cont | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate PopulationAttributableRisk: a natural-course or attributable target composes the observed mean with coun | 8 |
| point-bin-cont | riesz_tmle | api_redirection | method 'riesz_tmle' cannot estimate ConditionalContrast: riesz_tmle has no projection target for a conditional contrast. A conditional contr | 8 |
| point-bin-cont | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate LearnedRuleValue: the value of a rule learned from the data is a data-adaptive parameter, and the Riesz  | 8 |
| point-bin-cont | riesz_tmle | inference_gap | a direct representer is a cross-fitted minimum-distance fit (Chernozhukov, Newey and Singh 2022, equation (3.7)); an in-sample fit has no ra | 2 |
| point-bin-cont | riesz_tmle | implementation_gap | the default dictionary for stage 0 (paper stage 1) has 327681 columns at this training size, above the 4,096 the minimum-distance solver acc | 2 |
| point-bin-cont | riesz_tmle | implementation_gap | the full-refit bootstrap is not evidenced for the Riesz engine. R2 in docs/roadmap.md tracks this. Use the influence-curve interval, the def | 2 |
| point-bin-cont | sdr | api_redirection | method 'sdr' cannot estimate ATE: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional fits tm | 8 |
| point-bin-cont | sdr | api_redirection | method 'sdr' cannot estimate ATT: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional fits tm | 8 |
| point-bin-cont | sdr | api_redirection | method 'sdr' cannot estimate CounterfactualMean: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment fun | 8 |
| point-bin-cont | sdr | api_redirection | method 'sdr' cannot estimate NaturalCourseMean: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment func | 8 |
| point-bin-cont | sdr | api_redirection | method 'sdr' cannot estimate PopulationAttributableRisk: the SDR estimator is the sequential regression of a longitudinal fit. A point-treat | 8 |
| point-bin-cont | sdr | api_redirection | method 'sdr' cannot estimate ConditionalContrast: sdr has no projection target for a conditional contrast. A conditional contrast is fitted  | 8 |
| point-bin-cont | sdr | api_redirection | method 'sdr' cannot estimate LearnedRuleValue: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment funct | 8 |
| point-bin-cont | tmle | invalid_declaration | a cross-fitted fit of a continuous outcome (Y, family='gaussian') needs a declared q_bounds. With q_bounds=None the outcome scale is taken f | 41 |
| point-bin-cont | tmle | inference_gap | the learned-rule value refuses the full-refit bootstrap (n_bootstrap=20). Each resample relearns the rules, so each draw has a different tar | 1 |
| point-case-control | adaptive_iptw | implementation_gap | The two-phase and case-control corrections need the estimator's full-data influence curve as the design weight times the curve at the tilted | 20 |
| point-case-control | adaptive_iptw | inference_gap | AdaptiveIPTW reports a Wald interval from its influence curve only when the treatment mechanism is known. No registered study measures a boo | 4 |
| point-case-control | adaptive_iptw | invalid_declaration | AdaptiveIPTW fits no outcome regression, so fluctuation= does not apply. Remove it. | 4 |
| point-case-control | atmle | invalid_declaration | method 'atmle' cannot estimate ATE: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-case-control | atmle | invalid_declaration | method 'atmle' cannot estimate RiskRatio: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-case-control | atmle | invalid_declaration | method 'atmle' cannot estimate OddsRatio: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-case-control | atmle | invalid_declaration | method 'atmle' cannot estimate CounterfactualMean: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-case-control | collaborative_tmle | implementation_gap | The two-phase and case-control corrections need the estimator's full-data influence curve as the design weight times the curve at the tilted | 28 |
| point-case-control | drtmle | implementation_gap | The two-phase and case-control corrections need the estimator's full-data influence curve as the design weight times the curve at the tilted | 28 |
| point-case-control | ep | different_estimand | method 'ep' cannot estimate ATE: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-case-control | ep | different_estimand | method 'ep' cannot estimate RiskRatio: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-case-control | ep | different_estimand | method 'ep' cannot estimate OddsRatio: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-case-control | ep | different_estimand | method 'ep' cannot estimate CounterfactualMean: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-case-control | gcomp | api_redirection | method 'gcomp' cannot estimate ATE: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longitudina | 7 |
| point-case-control | gcomp | api_redirection | method 'gcomp' cannot estimate RiskRatio: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longi | 7 |
| point-case-control | gcomp | api_redirection | method 'gcomp' cannot estimate OddsRatio: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longi | 7 |
| point-case-control | gcomp | api_redirection | method 'gcomp' cannot estimate CounterfactualMean: sequential g-computation, sequential IPW and the parametric g-formula are the baselines o | 7 |
| point-case-control | ipsi | api_redirection | method 'ipsi' cannot estimate ATE: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a one-node | 7 |
| point-case-control | ipsi | api_redirection | method 'ipsi' cannot estimate RiskRatio: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a on | 7 |
| point-case-control | ipsi | api_redirection | method 'ipsi' cannot estimate OddsRatio: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a on | 7 |
| point-case-control | ipsi | api_redirection | method 'ipsi' cannot estimate CounterfactualMean: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or  | 7 |
| point-case-control | ipw | api_redirection | method 'ipw' cannot estimate ATE: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle or co | 7 |
| point-case-control | ipw | api_redirection | method 'ipw' cannot estimate RiskRatio: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle | 7 |
| point-case-control | ipw | api_redirection | method 'ipw' cannot estimate OddsRatio: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle | 7 |
| point-case-control | ipw | api_redirection | method 'ipw' cannot estimate CounterfactualMean: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tml | 7 |
| point-case-control | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ATE: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 7 |
| point-case-control | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate RiskRatio: sequential g-computation, sequential IPW and the parametric g-formula are the baseli | 7 |
| point-case-control | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate OddsRatio: sequential g-computation, sequential IPW and the parametric g-formula are the baseli | 7 |
| point-case-control | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate CounterfactualMean: sequential g-computation, sequential IPW and the parametric g-formula are t | 7 |
| point-case-control | riesz_tmle | implementation_gap | The two-phase and case-control corrections need the estimator's full-data influence curve as the design weight times the curve at the tilted | 20 |
| point-case-control | riesz_tmle | inference_gap | a direct representer is a cross-fitted minimum-distance fit (Chernozhukov, Newey and Singh 2022, equation (3.7)); an in-sample fit has no ra | 4 |
| point-case-control | riesz_tmle | implementation_gap | the full-refit bootstrap is not evidenced for the Riesz engine. R2 in docs/roadmap.md tracks this. Use the influence-curve interval, the def | 4 |
| point-case-control | sdr | api_redirection | method 'sdr' cannot estimate ATE: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional fits tm | 7 |
| point-case-control | sdr | api_redirection | method 'sdr' cannot estimate RiskRatio: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional f | 7 |
| point-case-control | sdr | api_redirection | method 'sdr' cannot estimate OddsRatio: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional f | 7 |
| point-case-control | sdr | api_redirection | method 'sdr' cannot estimate CounterfactualMean: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment fun | 7 |
| point-case-control | tmle | implementation_gap | The shipped bootstrap resamples rows with fixed weights; a two-phase replicate must redraw cohort units and refit the sampling model and bot | 4 |
| point-case-control | tmle | implementation_gap | This option's curve is not the normalised weight times a curve at the tilted law (fold-normalised weights, a median or mean over splits, or  | 4 |
| point-cluster | adaptive_iptw | inference_gap | AdaptiveIPTW reports a Wald interval from its influence curve only when the treatment mechanism is known. No registered study measures a boo | 7 |
| point-cluster | adaptive_iptw | invalid_declaration | AdaptiveIPTW fits no outcome regression, so fluctuation= does not apply. Remove it. | 7 |
| point-cluster | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate ATT: AdaptiveIPTW reports arm means, the means of known regimes, the natural-course mean, and the tar | 7 |
| point-cluster | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate ATC: AdaptiveIPTW reports arm means, the means of known regimes, the natural-course mean, and the tar | 7 |
| point-cluster | atmle | invalid_declaration | method 'atmle' cannot estimate ATE: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-cluster | atmle | invalid_declaration | method 'atmle' cannot estimate ATT: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-cluster | atmle | invalid_declaration | method 'atmle' cannot estimate ATC: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-cluster | atmle | invalid_declaration | method 'atmle' cannot estimate RiskRatio: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-cluster | atmle | invalid_declaration | method 'atmle' cannot estimate OddsRatio: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-cluster | atmle | invalid_declaration | method 'atmle' cannot estimate CounterfactualMean: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-cluster | atmle | invalid_declaration | method 'atmle' cannot estimate NaturalCourseMean: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-cluster | atmle | invalid_declaration | method 'atmle' cannot estimate PopulationAttributableRisk: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-cluster | atmle | invalid_declaration | method 'atmle' cannot estimate PopulationAttributableFraction: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-cluster | collaborative_tmle | implementation_gap | C-TMLE has no clustered result. The search draws selection folds and, inside each of them, nested folds, and no reviewed result covers a gro | 28 |
| point-cluster | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate ATT: no collaborative score is evidenced for this functional. F5 in docs/roadmap.md tracks this. | 7 |
| point-cluster | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate ATC: no collaborative score is evidenced for this functional. F5 in docs/roadmap.md tracks this. | 7 |
| point-cluster | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate NaturalCourseMean: no collaborative score is evidenced for this functional. X62 in docs/roadmap. | 7 |
| point-cluster | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate PopulationAttributableRisk: no collaborative score is evidenced for this functional. X62 in docs | 7 |
| point-cluster | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate PopulationAttributableFraction: no collaborative score is evidenced for this functional. X62 in  | 7 |
| point-cluster | drtmle | implementation_gap | method 'drtmle' cannot estimate ATT: no reduced-dimension correction is evidenced for this functional. F5 in docs/roadmap.md tracks this. Fi | 7 |
| point-cluster | drtmle | implementation_gap | method 'drtmle' cannot estimate ATC: no reduced-dimension correction is evidenced for this functional. F5 in docs/roadmap.md tracks this. Fi | 7 |
| point-cluster | drtmle | implementation_gap | method 'drtmle' cannot estimate NaturalCourseMean: no reduced-dimension correction is evidenced for this functional. X62 in docs/roadmap.md  | 7 |
| point-cluster | drtmle | implementation_gap | method 'drtmle' cannot estimate PopulationAttributableRisk: no reduced-dimension correction is evidenced for this functional. X62 in docs/ro | 7 |
| point-cluster | drtmle | implementation_gap | method 'drtmle' cannot estimate PopulationAttributableFraction: no reduced-dimension correction is evidenced for this functional. X62 in doc | 7 |
| point-cluster | ep | different_estimand | method 'ep' cannot estimate ATE: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-cluster | ep | different_estimand | method 'ep' cannot estimate ATT: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-cluster | ep | different_estimand | method 'ep' cannot estimate ATC: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-cluster | ep | different_estimand | method 'ep' cannot estimate RiskRatio: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-cluster | ep | different_estimand | method 'ep' cannot estimate OddsRatio: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-cluster | ep | different_estimand | method 'ep' cannot estimate CounterfactualMean: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-cluster | ep | different_estimand | method 'ep' cannot estimate NaturalCourseMean: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-cluster | ep | different_estimand | method 'ep' cannot estimate PopulationAttributableRisk: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-cluster | ep | different_estimand | method 'ep' cannot estimate PopulationAttributableFraction: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-cluster | gcomp | api_redirection | method 'gcomp' cannot estimate ATE: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longitudina | 7 |
| point-cluster | gcomp | api_redirection | method 'gcomp' cannot estimate ATT: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longitudina | 7 |
| point-cluster | gcomp | api_redirection | method 'gcomp' cannot estimate ATC: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longitudina | 7 |
| point-cluster | gcomp | api_redirection | method 'gcomp' cannot estimate RiskRatio: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longi | 7 |
| point-cluster | gcomp | api_redirection | method 'gcomp' cannot estimate OddsRatio: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longi | 7 |
| point-cluster | gcomp | api_redirection | method 'gcomp' cannot estimate CounterfactualMean: sequential g-computation, sequential IPW and the parametric g-formula are the baselines o | 7 |
| point-cluster | gcomp | api_redirection | method 'gcomp' cannot estimate NaturalCourseMean: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 7 |
| point-cluster | gcomp | api_redirection | method 'gcomp' cannot estimate PopulationAttributableRisk: sequential g-computation, sequential IPW and the parametric g-formula are the bas | 7 |
| point-cluster | gcomp | api_redirection | method 'gcomp' cannot estimate PopulationAttributableFraction: sequential g-computation, sequential IPW and the parametric g-formula are the | 7 |
| point-cluster | ipsi | api_redirection | method 'ipsi' cannot estimate ATE: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a one-node | 7 |
| point-cluster | ipsi | api_redirection | method 'ipsi' cannot estimate ATT: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a one-node | 7 |
| point-cluster | ipsi | api_redirection | method 'ipsi' cannot estimate ATC: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a one-node | 7 |
| point-cluster | ipsi | api_redirection | method 'ipsi' cannot estimate RiskRatio: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a on | 7 |
| point-cluster | ipsi | api_redirection | method 'ipsi' cannot estimate OddsRatio: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a on | 7 |
| point-cluster | ipsi | api_redirection | method 'ipsi' cannot estimate CounterfactualMean: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or  | 7 |
| point-cluster | ipsi | api_redirection | method 'ipsi' cannot estimate NaturalCourseMean: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or p | 7 |
| point-cluster | ipsi | api_redirection | method 'ipsi' cannot estimate PopulationAttributableRisk: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[.. | 7 |
| point-cluster | ipsi | api_redirection | method 'ipsi' cannot estimate PopulationAttributableFraction: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental | 7 |
| point-cluster | ipw | api_redirection | method 'ipw' cannot estimate ATE: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle or co | 7 |
| point-cluster | ipw | api_redirection | method 'ipw' cannot estimate ATT: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle or co | 7 |
| point-cluster | ipw | api_redirection | method 'ipw' cannot estimate ATC: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle or co | 7 |
| point-cluster | ipw | api_redirection | method 'ipw' cannot estimate RiskRatio: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle | 7 |
| point-cluster | ipw | api_redirection | method 'ipw' cannot estimate OddsRatio: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle | 7 |
| point-cluster | ipw | api_redirection | method 'ipw' cannot estimate CounterfactualMean: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tml | 7 |
| point-cluster | ipw | api_redirection | method 'ipw' cannot estimate NaturalCourseMean: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle | 7 |
| point-cluster | ipw | api_redirection | method 'ipw' cannot estimate PopulationAttributableRisk: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional  | 7 |
| point-cluster | ipw | api_redirection | method 'ipw' cannot estimate PopulationAttributableFraction: sequential IPW is the baseline of a longitudinal fit. A point-treatment functio | 7 |
| point-cluster | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ATE: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 7 |
| point-cluster | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ATT: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 7 |
| point-cluster | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ATC: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 7 |
| point-cluster | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate RiskRatio: sequential g-computation, sequential IPW and the parametric g-formula are the baseli | 7 |
| point-cluster | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate OddsRatio: sequential g-computation, sequential IPW and the parametric g-formula are the baseli | 7 |
| point-cluster | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate CounterfactualMean: sequential g-computation, sequential IPW and the parametric g-formula are t | 7 |
| point-cluster | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate NaturalCourseMean: sequential g-computation, sequential IPW and the parametric g-formula are th | 7 |
| point-cluster | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate PopulationAttributableRisk: sequential g-computation, sequential IPW and the parametric g-formu | 7 |
| point-cluster | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate PopulationAttributableFraction: sequential g-computation, sequential IPW and the parametric g-f | 7 |
| point-cluster | riesz_tmle | implementation_gap | the default dictionary for stage 0 (paper stage 1) has 327681 columns at this training size, above the 4,096 the minimum-distance solver acc | 20 |
| point-cluster | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate ATT: the ATT and ATC divide by an estimated arm share, and the Riesz engine has no ratio or conditional- | 7 |
| point-cluster | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate ATC: the ATT and ATC divide by an estimated arm share, and the Riesz engine has no ratio or conditional- | 7 |
| point-cluster | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate NaturalCourseMean: a natural-course or attributable target composes the observed mean with counterfactua | 7 |
| point-cluster | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate PopulationAttributableRisk: a natural-course or attributable target composes the observed mean with coun | 7 |
| point-cluster | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate PopulationAttributableFraction: a natural-course or attributable target composes the observed mean with  | 7 |
| point-cluster | riesz_tmle | inference_gap | a direct representer is a cross-fitted minimum-distance fit (Chernozhukov, Newey and Singh 2022, equation (3.7)); an in-sample fit has no ra | 4 |
| point-cluster | riesz_tmle | implementation_gap | the full-refit bootstrap is not evidenced for the Riesz engine. R2 in docs/roadmap.md tracks this. Use the influence-curve interval, the def | 4 |
| point-cluster | sdr | api_redirection | method 'sdr' cannot estimate ATE: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional fits tm | 7 |
| point-cluster | sdr | api_redirection | method 'sdr' cannot estimate ATT: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional fits tm | 7 |
| point-cluster | sdr | api_redirection | method 'sdr' cannot estimate ATC: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional fits tm | 7 |
| point-cluster | sdr | api_redirection | method 'sdr' cannot estimate RiskRatio: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional f | 7 |
| point-cluster | sdr | api_redirection | method 'sdr' cannot estimate OddsRatio: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional f | 7 |
| point-cluster | sdr | api_redirection | method 'sdr' cannot estimate CounterfactualMean: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment fun | 7 |
| point-cluster | sdr | api_redirection | method 'sdr' cannot estimate NaturalCourseMean: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment func | 7 |
| point-cluster | sdr | api_redirection | method 'sdr' cannot estimate PopulationAttributableRisk: the SDR estimator is the sequential regression of a longitudinal fit. A point-treat | 7 |
| point-cluster | sdr | api_redirection | method 'sdr' cannot estimate PopulationAttributableFraction: the SDR estimator is the sequential regression of a longitudinal fit. A point-t | 7 |
| point-dose-bin | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate ModifiedTreatmentPolicy: AdaptiveIPTW weights each row by the probability of its own treatment arm, s | 7 |
| point-dose-bin | adaptive_iptw | invalid_declaration | method 'adaptive_iptw' cannot estimate DoseResponseCurve: AdaptiveIPTW weights each row by the probability of its own treatment arm, and a c | 7 |
| point-dose-bin | atmle | invalid_declaration | method 'atmle' cannot estimate ModifiedTreatmentPolicy: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-dose-bin | atmle | invalid_declaration | method 'atmle' cannot estimate DoseResponseCurve: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-dose-bin | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate ModifiedTreatmentPolicy: no collaborative score is evidenced for this functional. F5 in docs/roa | 7 |
| point-dose-bin | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate DoseResponseCurve: no collaborative or reduced-dimension score is derived for the kernel-smoothe | 7 |
| point-dose-bin | drtmle | implementation_gap | method 'drtmle' cannot estimate ModifiedTreatmentPolicy: no reduced-dimension correction is evidenced for this functional. F5 in docs/roadma | 7 |
| point-dose-bin | drtmle | implementation_gap | method 'drtmle' cannot estimate DoseResponseCurve: no collaborative or reduced-dimension score is derived for the kernel-smoothed dose-respo | 7 |
| point-dose-bin | ep | different_estimand | method 'ep' cannot estimate ModifiedTreatmentPolicy: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-dose-bin | ep | different_estimand | method 'ep' cannot estimate DoseResponseCurve: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-dose-bin | gcomp | api_redirection | method 'gcomp' cannot estimate ModifiedTreatmentPolicy: sequential g-computation, sequential IPW and the parametric g-formula are the baseli | 7 |
| point-dose-bin | gcomp | api_redirection | method 'gcomp' cannot estimate DoseResponseCurve: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 7 |
| point-dose-bin | ipsi | api_redirection | method 'ipsi' cannot estimate ModifiedTreatmentPolicy: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]) | 7 |
| point-dose-bin | ipsi | api_redirection | method 'ipsi' cannot estimate DoseResponseCurve: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or p | 7 |
| point-dose-bin | ipw | api_redirection | method 'ipw' cannot estimate ModifiedTreatmentPolicy: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fit | 7 |
| point-dose-bin | ipw | api_redirection | method 'ipw' cannot estimate DoseResponseCurve: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle | 7 |
| point-dose-bin | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ModifiedTreatmentPolicy: sequential g-computation, sequential IPW and the parametric g-formula  | 7 |
| point-dose-bin | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate DoseResponseCurve: sequential g-computation, sequential IPW and the parametric g-formula are th | 7 |
| point-dose-bin | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate DoseResponseCurve: the kernel-smoothed dose-response curve is not a functional of the Riesz engine's ini | 7 |
| point-dose-bin | riesz_tmle | implementation_gap | the default dictionary for stage 0 (paper stage 1) has 1310721 columns at this training size, above the 4,096 the minimum-distance solver ac | 5 |
| point-dose-bin | riesz_tmle | inference_gap | a direct representer is a cross-fitted minimum-distance fit (Chernozhukov, Newey and Singh 2022, equation (3.7)); an in-sample fit has no ra | 1 |
| point-dose-bin | riesz_tmle | implementation_gap | the full-refit bootstrap is not evidenced for the Riesz engine. R2 in docs/roadmap.md tracks this. Use the influence-curve interval, the def | 1 |
| point-dose-bin | sdr | api_redirection | method 'sdr' cannot estimate ModifiedTreatmentPolicy: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatmen | 7 |
| point-dose-bin | sdr | api_redirection | method 'sdr' cannot estimate DoseResponseCurve: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment func | 7 |
| point-dose-bin | tmle | implementation_gap | the dose-response curve does not yet take inference.n_bootstrap: the curve reports influence-curve intervals and a multiplier band, and no b | 1 |
| point-dose-bin | tmle | implementation_gap | the dose-response curve does not yet take cross_fitting.repeats: a median over repeated splits of each pair's CV-TMLE is not implemented. X9 | 1 |
| point-missing-y | adaptive_iptw | inference_gap | AdaptiveIPTW reports a Wald interval from its influence curve only when the treatment mechanism is known. No registered study measures a boo | 7 |
| point-missing-y | adaptive_iptw | invalid_declaration | AdaptiveIPTW fits no outcome regression, so fluctuation= does not apply. Remove it. | 7 |
| point-missing-y | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate ATT: AdaptiveIPTW reports arm means, the means of known regimes, the natural-course mean, and the tar | 7 |
| point-missing-y | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate ATC: AdaptiveIPTW reports arm means, the means of known regimes, the natural-course mean, and the tar | 7 |
| point-missing-y | atmle | invalid_declaration | method 'atmle' cannot estimate ATE: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-missing-y | atmle | invalid_declaration | method 'atmle' cannot estimate ATT: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-missing-y | atmle | invalid_declaration | method 'atmle' cannot estimate ATC: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-missing-y | atmle | invalid_declaration | method 'atmle' cannot estimate RiskRatio: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-missing-y | atmle | invalid_declaration | method 'atmle' cannot estimate OddsRatio: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-missing-y | atmle | invalid_declaration | method 'atmle' cannot estimate CounterfactualMean: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-missing-y | atmle | invalid_declaration | method 'atmle' cannot estimate NaturalCourseMean: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-missing-y | atmle | invalid_declaration | method 'atmle' cannot estimate PopulationAttributableRisk: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-missing-y | atmle | invalid_declaration | method 'atmle' cannot estimate PopulationAttributableFraction: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-missing-y | collaborative_tmle | implementation_gap | Cross-fitted TMLE of arm-indexed means and contrasts with missing outcomes supports one audited stacked CV-TMLE contract. The selector strat | 24 |
| point-missing-y | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate ATT: no collaborative score is evidenced for this functional. F5 in docs/roadmap.md tracks this. | 7 |
| point-missing-y | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate ATC: no collaborative score is evidenced for this functional. F5 in docs/roadmap.md tracks this. | 7 |
| point-missing-y | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate NaturalCourseMean: no collaborative score is evidenced for this functional. X51 in docs/roadmap. | 7 |
| point-missing-y | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate PopulationAttributableRisk: no collaborative score is evidenced for this functional. X51 in docs | 7 |
| point-missing-y | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate PopulationAttributableFraction: no collaborative score is evidenced for this functional. X51 in  | 7 |
| point-missing-y | drtmle | implementation_gap | the published missing-outcome DR-TMLE theorem uses Donsker conditions and does not establish its cross-validated extension. F21 in docs/road | 24 |
| point-missing-y | drtmle | implementation_gap | method 'drtmle' cannot estimate ATT: no reduced-dimension correction is evidenced for this functional. F5 in docs/roadmap.md tracks this. Fi | 7 |
| point-missing-y | drtmle | implementation_gap | method 'drtmle' cannot estimate ATC: no reduced-dimension correction is evidenced for this functional. F5 in docs/roadmap.md tracks this. Fi | 7 |
| point-missing-y | drtmle | implementation_gap | method 'drtmle' cannot estimate NaturalCourseMean: no reduced-dimension correction is evidenced for this functional. X50 in docs/roadmap.md  | 7 |
| point-missing-y | drtmle | implementation_gap | method 'drtmle' cannot estimate PopulationAttributableRisk: no reduced-dimension correction is evidenced for this functional. X50 in docs/ro | 7 |
| point-missing-y | drtmle | implementation_gap | method 'drtmle' cannot estimate PopulationAttributableFraction: no reduced-dimension correction is evidenced for this functional. X50 in doc | 7 |
| point-missing-y | ep | different_estimand | method 'ep' cannot estimate ATE: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-missing-y | ep | different_estimand | method 'ep' cannot estimate ATT: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-missing-y | ep | different_estimand | method 'ep' cannot estimate ATC: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-missing-y | ep | different_estimand | method 'ep' cannot estimate RiskRatio: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-missing-y | ep | different_estimand | method 'ep' cannot estimate OddsRatio: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-missing-y | ep | different_estimand | method 'ep' cannot estimate CounterfactualMean: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-missing-y | ep | different_estimand | method 'ep' cannot estimate NaturalCourseMean: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-missing-y | ep | different_estimand | method 'ep' cannot estimate PopulationAttributableRisk: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-missing-y | ep | different_estimand | method 'ep' cannot estimate PopulationAttributableFraction: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-missing-y | gcomp | api_redirection | method 'gcomp' cannot estimate ATE: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longitudina | 7 |
| point-missing-y | gcomp | api_redirection | method 'gcomp' cannot estimate ATT: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longitudina | 7 |
| point-missing-y | gcomp | api_redirection | method 'gcomp' cannot estimate ATC: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longitudina | 7 |
| point-missing-y | gcomp | api_redirection | method 'gcomp' cannot estimate RiskRatio: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longi | 7 |
| point-missing-y | gcomp | api_redirection | method 'gcomp' cannot estimate OddsRatio: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longi | 7 |
| point-missing-y | gcomp | api_redirection | method 'gcomp' cannot estimate CounterfactualMean: sequential g-computation, sequential IPW and the parametric g-formula are the baselines o | 7 |
| point-missing-y | gcomp | api_redirection | method 'gcomp' cannot estimate NaturalCourseMean: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 7 |
| point-missing-y | gcomp | api_redirection | method 'gcomp' cannot estimate PopulationAttributableRisk: sequential g-computation, sequential IPW and the parametric g-formula are the bas | 7 |
| point-missing-y | gcomp | api_redirection | method 'gcomp' cannot estimate PopulationAttributableFraction: sequential g-computation, sequential IPW and the parametric g-formula are the | 7 |
| point-missing-y | ipsi | api_redirection | method 'ipsi' cannot estimate ATE: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a one-node | 7 |
| point-missing-y | ipsi | api_redirection | method 'ipsi' cannot estimate ATT: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a one-node | 7 |
| point-missing-y | ipsi | api_redirection | method 'ipsi' cannot estimate ATC: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a one-node | 7 |
| point-missing-y | ipsi | api_redirection | method 'ipsi' cannot estimate RiskRatio: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a on | 7 |
| point-missing-y | ipsi | api_redirection | method 'ipsi' cannot estimate OddsRatio: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a on | 7 |
| point-missing-y | ipsi | api_redirection | method 'ipsi' cannot estimate CounterfactualMean: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or  | 7 |
| point-missing-y | ipsi | api_redirection | method 'ipsi' cannot estimate NaturalCourseMean: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or p | 7 |
| point-missing-y | ipsi | api_redirection | method 'ipsi' cannot estimate PopulationAttributableRisk: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[.. | 7 |
| point-missing-y | ipsi | api_redirection | method 'ipsi' cannot estimate PopulationAttributableFraction: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental | 7 |
| point-missing-y | ipw | api_redirection | method 'ipw' cannot estimate ATE: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle or co | 7 |
| point-missing-y | ipw | api_redirection | method 'ipw' cannot estimate ATT: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle or co | 7 |
| point-missing-y | ipw | api_redirection | method 'ipw' cannot estimate ATC: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle or co | 7 |
| point-missing-y | ipw | api_redirection | method 'ipw' cannot estimate RiskRatio: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle | 7 |
| point-missing-y | ipw | api_redirection | method 'ipw' cannot estimate OddsRatio: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle | 7 |
| point-missing-y | ipw | api_redirection | method 'ipw' cannot estimate CounterfactualMean: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tml | 7 |
| point-missing-y | ipw | api_redirection | method 'ipw' cannot estimate NaturalCourseMean: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle | 7 |
| point-missing-y | ipw | api_redirection | method 'ipw' cannot estimate PopulationAttributableRisk: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional  | 7 |
| point-missing-y | ipw | api_redirection | method 'ipw' cannot estimate PopulationAttributableFraction: sequential IPW is the baseline of a longitudinal fit. A point-treatment functio | 7 |
| point-missing-y | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ATE: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 7 |
| point-missing-y | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ATT: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 7 |
| point-missing-y | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ATC: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 7 |
| point-missing-y | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate RiskRatio: sequential g-computation, sequential IPW and the parametric g-formula are the baseli | 7 |
| point-missing-y | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate OddsRatio: sequential g-computation, sequential IPW and the parametric g-formula are the baseli | 7 |
| point-missing-y | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate CounterfactualMean: sequential g-computation, sequential IPW and the parametric g-formula are t | 7 |
| point-missing-y | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate NaturalCourseMean: sequential g-computation, sequential IPW and the parametric g-formula are th | 7 |
| point-missing-y | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate PopulationAttributableRisk: sequential g-computation, sequential IPW and the parametric g-formu | 7 |
| point-missing-y | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate PopulationAttributableFraction: sequential g-computation, sequential IPW and the parametric g-f | 7 |
| point-missing-y | riesz_tmle | implementation_gap | the default dictionary for stage 0 (paper stage 1) has 327681 columns at this training size, above the 4,096 the minimum-distance solver acc | 20 |
| point-missing-y | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate ATT: the ATT and ATC divide by an estimated arm share, and the Riesz engine has no ratio or conditional- | 7 |
| point-missing-y | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate ATC: the ATT and ATC divide by an estimated arm share, and the Riesz engine has no ratio or conditional- | 7 |
| point-missing-y | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate NaturalCourseMean: a natural-course or attributable target composes the observed mean with counterfactua | 7 |
| point-missing-y | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate PopulationAttributableRisk: a natural-course or attributable target composes the observed mean with coun | 7 |
| point-missing-y | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate PopulationAttributableFraction: a natural-course or attributable target composes the observed mean with  | 7 |
| point-missing-y | riesz_tmle | inference_gap | a direct representer is a cross-fitted minimum-distance fit (Chernozhukov, Newey and Singh 2022, equation (3.7)); an in-sample fit has no ra | 4 |
| point-missing-y | riesz_tmle | implementation_gap | the full-refit bootstrap is not evidenced for the Riesz engine. R2 in docs/roadmap.md tracks this. Use the influence-curve interval, the def | 4 |
| point-missing-y | sdr | api_redirection | method 'sdr' cannot estimate ATE: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional fits tm | 7 |
| point-missing-y | sdr | api_redirection | method 'sdr' cannot estimate ATT: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional fits tm | 7 |
| point-missing-y | sdr | api_redirection | method 'sdr' cannot estimate ATC: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional fits tm | 7 |
| point-missing-y | sdr | api_redirection | method 'sdr' cannot estimate RiskRatio: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional f | 7 |
| point-missing-y | sdr | api_redirection | method 'sdr' cannot estimate OddsRatio: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional f | 7 |
| point-missing-y | sdr | api_redirection | method 'sdr' cannot estimate CounterfactualMean: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment fun | 7 |
| point-missing-y | sdr | api_redirection | method 'sdr' cannot estimate NaturalCourseMean: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment func | 7 |
| point-missing-y | sdr | api_redirection | method 'sdr' cannot estimate PopulationAttributableRisk: the SDR estimator is the sequential regression of a longitudinal fit. A point-treat | 7 |
| point-missing-y | sdr | api_redirection | method 'sdr' cannot estimate PopulationAttributableFraction: the SDR estimator is the sequential regression of a longitudinal fit. A point-t | 7 |
| point-multi-bin | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate ATT: AdaptiveIPTW reports arm means, the means of known regimes, the natural-course mean, and the tar | 7 |
| point-multi-bin | adaptive_iptw | inference_gap | AdaptiveIPTW reports a Wald interval from its influence curve only when the treatment mechanism is known. No registered study measures a boo | 4 |
| point-multi-bin | adaptive_iptw | invalid_declaration | AdaptiveIPTW fits no outcome regression, so fluctuation= does not apply. Remove it. | 4 |
| point-multi-bin | atmle | invalid_declaration | method 'atmle' cannot estimate ATE: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-multi-bin | atmle | invalid_declaration | method 'atmle' cannot estimate CounterfactualMean: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-multi-bin | atmle | invalid_declaration | method 'atmle' cannot estimate RiskRatio: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-multi-bin | atmle | invalid_declaration | method 'atmle' cannot estimate NaturalCourseMean: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-multi-bin | atmle | invalid_declaration | method 'atmle' cannot estimate ATT: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-multi-bin | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate NaturalCourseMean: no collaborative score is evidenced for this functional. X62 in docs/roadmap. | 7 |
| point-multi-bin | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate ATT: no collaborative score is evidenced for this functional. F5 in docs/roadmap.md tracks this. | 7 |
| point-multi-bin | drtmle | implementation_gap | method 'drtmle' cannot estimate NaturalCourseMean: no reduced-dimension correction is evidenced for this functional. X62 in docs/roadmap.md  | 7 |
| point-multi-bin | drtmle | implementation_gap | method 'drtmle' cannot estimate ATT: no reduced-dimension correction is evidenced for this functional. F5 in docs/roadmap.md tracks this. Fi | 7 |
| point-multi-bin | ep | different_estimand | method 'ep' cannot estimate ATE: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-multi-bin | ep | different_estimand | method 'ep' cannot estimate CounterfactualMean: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-multi-bin | ep | different_estimand | method 'ep' cannot estimate RiskRatio: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-multi-bin | ep | different_estimand | method 'ep' cannot estimate NaturalCourseMean: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-multi-bin | ep | different_estimand | method 'ep' cannot estimate ATT: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-multi-bin | gcomp | api_redirection | method 'gcomp' cannot estimate ATE: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longitudina | 7 |
| point-multi-bin | gcomp | api_redirection | method 'gcomp' cannot estimate CounterfactualMean: sequential g-computation, sequential IPW and the parametric g-formula are the baselines o | 7 |
| point-multi-bin | gcomp | api_redirection | method 'gcomp' cannot estimate RiskRatio: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longi | 7 |
| point-multi-bin | gcomp | api_redirection | method 'gcomp' cannot estimate NaturalCourseMean: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 7 |
| point-multi-bin | gcomp | api_redirection | method 'gcomp' cannot estimate ATT: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longitudina | 7 |
| point-multi-bin | ipsi | api_redirection | method 'ipsi' cannot estimate ATE: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a one-node | 7 |
| point-multi-bin | ipsi | api_redirection | method 'ipsi' cannot estimate CounterfactualMean: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or  | 7 |
| point-multi-bin | ipsi | api_redirection | method 'ipsi' cannot estimate RiskRatio: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a on | 7 |
| point-multi-bin | ipsi | api_redirection | method 'ipsi' cannot estimate NaturalCourseMean: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or p | 7 |
| point-multi-bin | ipsi | api_redirection | method 'ipsi' cannot estimate ATT: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a one-node | 7 |
| point-multi-bin | ipw | api_redirection | method 'ipw' cannot estimate ATE: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle or co | 7 |
| point-multi-bin | ipw | api_redirection | method 'ipw' cannot estimate CounterfactualMean: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tml | 7 |
| point-multi-bin | ipw | api_redirection | method 'ipw' cannot estimate RiskRatio: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle | 7 |
| point-multi-bin | ipw | api_redirection | method 'ipw' cannot estimate NaturalCourseMean: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle | 7 |
| point-multi-bin | ipw | api_redirection | method 'ipw' cannot estimate ATT: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle or co | 7 |
| point-multi-bin | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ATE: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 7 |
| point-multi-bin | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate CounterfactualMean: sequential g-computation, sequential IPW and the parametric g-formula are t | 7 |
| point-multi-bin | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate RiskRatio: sequential g-computation, sequential IPW and the parametric g-formula are the baseli | 7 |
| point-multi-bin | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate NaturalCourseMean: sequential g-computation, sequential IPW and the parametric g-formula are th | 7 |
| point-multi-bin | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ATT: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 7 |
| point-multi-bin | riesz_tmle | implementation_gap | the default dictionary for stage 0 (paper stage 1) has 327681 columns at this training size, above the 4,096 the minimum-distance solver acc | 15 |
| point-multi-bin | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate NaturalCourseMean: a natural-course or attributable target composes the observed mean with counterfactua | 7 |
| point-multi-bin | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate ATT: the ATT and ATC divide by an estimated arm share, and the Riesz engine has no ratio or conditional- | 7 |
| point-multi-bin | riesz_tmle | inference_gap | a direct representer is a cross-fitted minimum-distance fit (Chernozhukov, Newey and Singh 2022, equation (3.7)); an in-sample fit has no ra | 3 |
| point-multi-bin | riesz_tmle | implementation_gap | the full-refit bootstrap is not evidenced for the Riesz engine. R2 in docs/roadmap.md tracks this. Use the influence-curve interval, the def | 3 |
| point-multi-bin | sdr | api_redirection | method 'sdr' cannot estimate ATE: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional fits tm | 7 |
| point-multi-bin | sdr | api_redirection | method 'sdr' cannot estimate CounterfactualMean: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment fun | 7 |
| point-multi-bin | sdr | api_redirection | method 'sdr' cannot estimate RiskRatio: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional f | 7 |
| point-multi-bin | sdr | api_redirection | method 'sdr' cannot estimate NaturalCourseMean: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment func | 7 |
| point-multi-bin | sdr | api_redirection | method 'sdr' cannot estimate ATT: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional fits tm | 7 |
| point-trial-external | adaptive_iptw | different_estimand | method 'adaptive_iptw' cannot estimate TrialATE: this method reads the pooled rows as one population, and a trial pooled with external data  | 14 |
| point-trial-external | atmle | invalid_declaration | The adaptive CV-TMLE selects and targets each fold's working models on the other folds, so it needs folds; cross-fitting is off. Use CrossFi | 2 |
| point-trial-external | atmle | invalid_declaration | adaptive TMLE reports one influence-curve interval and draws no bootstrap or simultaneous band; inference.simultaneous does not apply. Remov | 2 |
| point-trial-external | atmle | invalid_declaration | adaptive TMLE reports one influence-curve interval and draws no bootstrap or simultaneous band; inference.n_bootstrap does not apply. Remove | 2 |
| point-trial-external | atmle | invalid_declaration | adaptive TMLE fits no outcome fluctuation; targeting.fluctuation does not apply. Remove it. | 2 |
| point-trial-external | atmle | inference_gap | No source combines adaptive working-model fits across repeated splits; a median of fits with different working models has no derived varianc | 2 |
| point-trial-external | atmle | invalid_declaration | the adaptive TMLE engine fits the folds serially; runtime.n_jobs does not apply. Remove it. | 2 |
| point-trial-external | collaborative_tmle | different_estimand | method 'collaborative_tmle' cannot estimate TrialATE: this method reads the pooled rows as one population, and a trial pooled with external  | 14 |
| point-trial-external | drtmle | different_estimand | method 'drtmle' cannot estimate TrialATE: this method reads the pooled rows as one population, and a trial pooled with external data identif | 14 |
| point-trial-external | ep | different_estimand | method 'ep' cannot estimate TrialATE: this method reads the pooled rows as one population, and a trial pooled with external data identifies  | 14 |
| point-trial-external | gcomp | different_estimand | method 'gcomp' cannot estimate TrialATE: this method reads the pooled rows as one population, and a trial pooled with external data identifi | 14 |
| point-trial-external | ipsi | different_estimand | method 'ipsi' cannot estimate TrialATE: this method reads the pooled rows as one population, and a trial pooled with external data identifie | 14 |
| point-trial-external | ipw | different_estimand | method 'ipw' cannot estimate TrialATE: this method reads the pooled rows as one population, and a trial pooled with external data identifies | 14 |
| point-trial-external | parametric_gformula | different_estimand | method 'parametric_gformula' cannot estimate TrialATE: this method reads the pooled rows as one population, and a trial pooled with external | 14 |
| point-trial-external | riesz_tmle | different_estimand | method 'riesz_tmle' cannot estimate TrialATE: this method reads the pooled rows as one population, and a trial pooled with external data ide | 14 |
| point-trial-external | sdr | different_estimand | method 'sdr' cannot estimate TrialATE: this method reads the pooled rows as one population, and a trial pooled with external data identifies | 14 |
| point-trial-external | tmle | different_estimand | method 'tmle' cannot estimate TrialATE: this method reads the pooled rows as one population, and a trial pooled with external data identifie | 14 |
| point-weak-overlap | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate ATT: AdaptiveIPTW reports arm means, the means of known regimes, the natural-course mean, and the tar | 7 |
| point-weak-overlap | adaptive_iptw | inference_gap | AdaptiveIPTW reports a Wald interval from its influence curve only when the treatment mechanism is known. No registered study measures a boo | 1 |
| point-weak-overlap | adaptive_iptw | invalid_declaration | AdaptiveIPTW fits no outcome regression, so fluctuation= does not apply. Remove it. | 1 |
| point-weak-overlap | atmle | invalid_declaration | method 'atmle' cannot estimate ATE: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-weak-overlap | atmle | invalid_declaration | method 'atmle' cannot estimate ATT: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-weak-overlap | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate ATT: no collaborative score is evidenced for this functional. F5 in docs/roadmap.md tracks this. | 7 |
| point-weak-overlap | drtmle | implementation_gap | method 'drtmle' cannot estimate ATT: no reduced-dimension correction is evidenced for this functional. F5 in docs/roadmap.md tracks this. Fi | 7 |
| point-weak-overlap | ep | different_estimand | method 'ep' cannot estimate ATE: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-weak-overlap | ep | different_estimand | method 'ep' cannot estimate ATT: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-weak-overlap | gcomp | api_redirection | method 'gcomp' cannot estimate ATE: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longitudina | 7 |
| point-weak-overlap | gcomp | api_redirection | method 'gcomp' cannot estimate ATT: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longitudina | 7 |
| point-weak-overlap | ipsi | api_redirection | method 'ipsi' cannot estimate ATE: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a one-node | 7 |
| point-weak-overlap | ipsi | api_redirection | method 'ipsi' cannot estimate ATT: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a one-node | 7 |
| point-weak-overlap | ipw | api_redirection | method 'ipw' cannot estimate ATE: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle or co | 7 |
| point-weak-overlap | ipw | api_redirection | method 'ipw' cannot estimate ATT: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle or co | 7 |
| point-weak-overlap | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ATE: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 7 |
| point-weak-overlap | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ATT: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 7 |
| point-weak-overlap | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate ATT: the ATT and ATC divide by an estimated arm share, and the Riesz engine has no ratio or conditional- | 7 |
| point-weak-overlap | riesz_tmle | implementation_gap | the default dictionary for stage 0 (paper stage 1) has 327681 columns at this training size, above the 4,096 the minimum-distance solver acc | 5 |
| point-weak-overlap | riesz_tmle | inference_gap | a direct representer is a cross-fitted minimum-distance fit (Chernozhukov, Newey and Singh 2022, equation (3.7)); an in-sample fit has no ra | 1 |
| point-weak-overlap | riesz_tmle | implementation_gap | the full-refit bootstrap is not evidenced for the Riesz engine. R2 in docs/roadmap.md tracks this. Use the influence-curve interval, the def | 1 |
| point-weak-overlap | sdr | api_redirection | method 'sdr' cannot estimate ATE: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional fits tm | 7 |
| point-weak-overlap | sdr | api_redirection | method 'sdr' cannot estimate ATT: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional fits tm | 7 |
| point-weights | adaptive_iptw | inference_gap | AdaptiveIPTW reports a Wald interval from its influence curve only when the treatment mechanism is known. No registered study measures a boo | 7 |
| point-weights | adaptive_iptw | invalid_declaration | AdaptiveIPTW fits no outcome regression, so fluctuation= does not apply. Remove it. | 7 |
| point-weights | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate ATT: AdaptiveIPTW reports arm means, the means of known regimes, the natural-course mean, and the tar | 7 |
| point-weights | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate ATC: AdaptiveIPTW reports arm means, the means of known regimes, the natural-course mean, and the tar | 7 |
| point-weights | atmle | invalid_declaration | method 'atmle' cannot estimate ATE: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-weights | atmle | invalid_declaration | method 'atmle' cannot estimate ATT: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-weights | atmle | invalid_declaration | method 'atmle' cannot estimate ATC: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-weights | atmle | invalid_declaration | method 'atmle' cannot estimate RiskRatio: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-weights | atmle | invalid_declaration | method 'atmle' cannot estimate OddsRatio: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-weights | atmle | invalid_declaration | method 'atmle' cannot estimate CounterfactualMean: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-weights | atmle | invalid_declaration | method 'atmle' cannot estimate NaturalCourseMean: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-weights | atmle | invalid_declaration | method 'atmle' cannot estimate PopulationAttributableRisk: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-weights | atmle | invalid_declaration | method 'atmle' cannot estimate PopulationAttributableFraction: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| point-weights | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate ATT: no collaborative score is evidenced for this functional. F5 in docs/roadmap.md tracks this. | 7 |
| point-weights | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate ATC: no collaborative score is evidenced for this functional. F5 in docs/roadmap.md tracks this. | 7 |
| point-weights | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate NaturalCourseMean: no collaborative score is evidenced for this functional. X62 in docs/roadmap. | 7 |
| point-weights | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate PopulationAttributableRisk: no collaborative score is evidenced for this functional. X62 in docs | 7 |
| point-weights | collaborative_tmle | implementation_gap | method 'collaborative_tmle' cannot estimate PopulationAttributableFraction: no collaborative score is evidenced for this functional. X62 in  | 7 |
| point-weights | drtmle | implementation_gap | method 'drtmle' cannot estimate ATT: no reduced-dimension correction is evidenced for this functional. F5 in docs/roadmap.md tracks this. Fi | 7 |
| point-weights | drtmle | implementation_gap | method 'drtmle' cannot estimate ATC: no reduced-dimension correction is evidenced for this functional. F5 in docs/roadmap.md tracks this. Fi | 7 |
| point-weights | drtmle | implementation_gap | method 'drtmle' cannot estimate NaturalCourseMean: no reduced-dimension correction is evidenced for this functional. X62 in docs/roadmap.md  | 7 |
| point-weights | drtmle | implementation_gap | method 'drtmle' cannot estimate PopulationAttributableRisk: no reduced-dimension correction is evidenced for this functional. X62 in docs/ro | 7 |
| point-weights | drtmle | implementation_gap | method 'drtmle' cannot estimate PopulationAttributableFraction: no reduced-dimension correction is evidenced for this functional. X62 in doc | 7 |
| point-weights | ep | different_estimand | method 'ep' cannot estimate ATE: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-weights | ep | different_estimand | method 'ep' cannot estimate ATT: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-weights | ep | different_estimand | method 'ep' cannot estimate ATC: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-weights | ep | different_estimand | method 'ep' cannot estimate RiskRatio: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-weights | ep | different_estimand | method 'ep' cannot estimate OddsRatio: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-weights | ep | different_estimand | method 'ep' cannot estimate CounterfactualMean: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-weights | ep | different_estimand | method 'ep' cannot estimate NaturalCourseMean: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-weights | ep | different_estimand | method 'ep' cannot estimate PopulationAttributableRisk: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-weights | ep | different_estimand | method 'ep' cannot estimate PopulationAttributableFraction: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| point-weights | gcomp | api_redirection | method 'gcomp' cannot estimate ATE: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longitudina | 7 |
| point-weights | gcomp | api_redirection | method 'gcomp' cannot estimate ATT: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longitudina | 7 |
| point-weights | gcomp | api_redirection | method 'gcomp' cannot estimate ATC: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longitudina | 7 |
| point-weights | gcomp | api_redirection | method 'gcomp' cannot estimate RiskRatio: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longi | 7 |
| point-weights | gcomp | api_redirection | method 'gcomp' cannot estimate OddsRatio: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of a longi | 7 |
| point-weights | gcomp | api_redirection | method 'gcomp' cannot estimate CounterfactualMean: sequential g-computation, sequential IPW and the parametric g-formula are the baselines o | 7 |
| point-weights | gcomp | api_redirection | method 'gcomp' cannot estimate NaturalCourseMean: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 7 |
| point-weights | gcomp | api_redirection | method 'gcomp' cannot estimate PopulationAttributableRisk: sequential g-computation, sequential IPW and the parametric g-formula are the bas | 7 |
| point-weights | gcomp | api_redirection | method 'gcomp' cannot estimate PopulationAttributableFraction: sequential g-computation, sequential IPW and the parametric g-formula are the | 7 |
| point-weights | ipsi | api_redirection | method 'ipsi' cannot estimate ATE: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a one-node | 7 |
| point-weights | ipsi | api_redirection | method 'ipsi' cannot estimate ATT: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a one-node | 7 |
| point-weights | ipsi | api_redirection | method 'ipsi' cannot estimate ATC: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a one-node | 7 |
| point-weights | ipsi | api_redirection | method 'ipsi' cannot estimate RiskRatio: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a on | 7 |
| point-weights | ipsi | api_redirection | method 'ipsi' cannot estimate OddsRatio: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a on | 7 |
| point-weights | ipsi | api_redirection | method 'ipsi' cannot estimate CounterfactualMean: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or  | 7 |
| point-weights | ipsi | api_redirection | method 'ipsi' cannot estimate NaturalCourseMean: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or p | 7 |
| point-weights | ipsi | api_redirection | method 'ipsi' cannot estimate PopulationAttributableRisk: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[.. | 7 |
| point-weights | ipsi | api_redirection | method 'ipsi' cannot estimate PopulationAttributableFraction: IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental | 7 |
| point-weights | ipw | api_redirection | method 'ipw' cannot estimate ATE: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle or co | 7 |
| point-weights | ipw | api_redirection | method 'ipw' cannot estimate ATT: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle or co | 7 |
| point-weights | ipw | api_redirection | method 'ipw' cannot estimate ATC: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle or co | 7 |
| point-weights | ipw | api_redirection | method 'ipw' cannot estimate RiskRatio: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle | 7 |
| point-weights | ipw | api_redirection | method 'ipw' cannot estimate OddsRatio: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle, drtmle | 7 |
| point-weights | ipw | api_redirection | method 'ipw' cannot estimate CounterfactualMean: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tml | 7 |
| point-weights | ipw | api_redirection | method 'ipw' cannot estimate NaturalCourseMean: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional fits tmle | 7 |
| point-weights | ipw | api_redirection | method 'ipw' cannot estimate PopulationAttributableRisk: sequential IPW is the baseline of a longitudinal fit. A point-treatment functional  | 7 |
| point-weights | ipw | api_redirection | method 'ipw' cannot estimate PopulationAttributableFraction: sequential IPW is the baseline of a longitudinal fit. A point-treatment functio | 7 |
| point-weights | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ATE: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 7 |
| point-weights | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ATT: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 7 |
| point-weights | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate ATC: sequential g-computation, sequential IPW and the parametric g-formula are the baselines of | 7 |
| point-weights | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate RiskRatio: sequential g-computation, sequential IPW and the parametric g-formula are the baseli | 7 |
| point-weights | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate OddsRatio: sequential g-computation, sequential IPW and the parametric g-formula are the baseli | 7 |
| point-weights | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate CounterfactualMean: sequential g-computation, sequential IPW and the parametric g-formula are t | 7 |
| point-weights | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate NaturalCourseMean: sequential g-computation, sequential IPW and the parametric g-formula are th | 7 |
| point-weights | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate PopulationAttributableRisk: sequential g-computation, sequential IPW and the parametric g-formu | 7 |
| point-weights | parametric_gformula | api_redirection | method 'parametric_gformula' cannot estimate PopulationAttributableFraction: sequential g-computation, sequential IPW and the parametric g-f | 7 |
| point-weights | riesz_tmle | implementation_gap | the default dictionary for stage 0 (paper stage 1) has 327681 columns at this training size, above the 4,096 the minimum-distance solver acc | 20 |
| point-weights | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate ATT: the ATT and ATC divide by an estimated arm share, and the Riesz engine has no ratio or conditional- | 7 |
| point-weights | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate ATC: the ATT and ATC divide by an estimated arm share, and the Riesz engine has no ratio or conditional- | 7 |
| point-weights | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate NaturalCourseMean: a natural-course or attributable target composes the observed mean with counterfactua | 7 |
| point-weights | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate PopulationAttributableRisk: a natural-course or attributable target composes the observed mean with coun | 7 |
| point-weights | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate PopulationAttributableFraction: a natural-course or attributable target composes the observed mean with  | 7 |
| point-weights | riesz_tmle | inference_gap | a direct representer is a cross-fitted minimum-distance fit (Chernozhukov, Newey and Singh 2022, equation (3.7)); an in-sample fit has no ra | 4 |
| point-weights | riesz_tmle | implementation_gap | the full-refit bootstrap is not evidenced for the Riesz engine. R2 in docs/roadmap.md tracks this. Use the influence-curve interval, the def | 4 |
| point-weights | sdr | api_redirection | method 'sdr' cannot estimate ATE: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional fits tm | 7 |
| point-weights | sdr | api_redirection | method 'sdr' cannot estimate ATT: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional fits tm | 7 |
| point-weights | sdr | api_redirection | method 'sdr' cannot estimate ATC: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional fits tm | 7 |
| point-weights | sdr | api_redirection | method 'sdr' cannot estimate RiskRatio: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional f | 7 |
| point-weights | sdr | api_redirection | method 'sdr' cannot estimate OddsRatio: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment functional f | 7 |
| point-weights | sdr | api_redirection | method 'sdr' cannot estimate CounterfactualMean: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment fun | 7 |
| point-weights | sdr | api_redirection | method 'sdr' cannot estimate NaturalCourseMean: the SDR estimator is the sequential regression of a longitudinal fit. A point-treatment func | 7 |
| point-weights | sdr | api_redirection | method 'sdr' cannot estimate PopulationAttributableRisk: the SDR estimator is the sequential regression of a longitudinal fit. A point-treat | 7 |
| point-weights | sdr | api_redirection | method 'sdr' cannot estimate PopulationAttributableFraction: the SDR estimator is the sequential regression of a longitudinal fit. A point-t | 7 |
| surv-category | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate RegimeContrast: Adaptive IPTW has no longitudinal derivation. Use SequentialIPW (method='ipw'). | 7 |
| surv-category | atmle | invalid_declaration | method 'atmle' cannot estimate RegimeContrast: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| surv-category | collaborative_tmle | api_redirection | SurvivalCTMLE fits its candidate mechanisms as the main-term logistic models of the source, so it takes no treatment_learner=, censoring_lea | 3 |
| surv-category | collaborative_tmle | inference_gap | SurvivalCTMLE draws no bootstrap and no repeated split. The source offers a bootstrap but gives no evidence for it, and no result supports a | 2 |
| surv-category | collaborative_tmle | inference_gap | SurvivalCTMLE builds no simultaneous band. A band is a joint confidence statement, and no result supports a confidence statement after the c | 1 |
| surv-category | collaborative_tmle | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 1 |
| surv-category | drtmle | api_redirection | SurvivalDRTMLE fluctuates the event hazard, as Díaz (2019) does, so survival_model is 'hazard' and there is no pseudo-outcome learner. Fit L | 6 |
| surv-category | drtmle | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 1 |
| surv-category | ep | different_estimand | method 'ep' cannot estimate RegimeContrast: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| surv-category | gcomp | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 1 |
| surv-category | gcomp | invalid_declaration | repeats combines independent cross-fitting splits, and enabled=False makes no split to draw or repeat. Enable cross-fitting or set repeats=1 | 1 |
| surv-category | ipsi | api_redirection | method 'ipsi' cannot estimate RegimeContrast: IPSI fits one treatment decision per node, and this design holds one baseline decision over ev | 7 |
| surv-category | ipw | invalid_declaration | SequentialIPW fits no outcome regression, so outcome_learner= has nothing to fit. The estimate reads the treatment and censoring mechanisms  | 5 |
| surv-category | ipw | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 1 |
| surv-category | ipw | invalid_declaration | repeats combines independent cross-fitting splits, and enabled=False makes no split to draw or repeat. Enable cross-fitting or set repeats=1 | 1 |
| surv-category | parametric_gformula | invalid_declaration | the parametric g-formula fits no sequential pseudo-outcome regression, so pseudo_learner= has nothing to fit. The estimate reads the covaria | 5 |
| surv-category | parametric_gformula | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 1 |
| surv-category | parametric_gformula | invalid_declaration | repeats combines independent cross-fitting splits, and enabled=False makes no split to draw or repeat. Enable cross-fitting or set repeats=1 | 1 |
| surv-category | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate RegimeContrast: a survival, competing-risk, horizon or separable target needs an at-risk and event audit | 7 |
| surv-category | sdr | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 1 |
| surv-category | tmle | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 1 |
| surv-codes | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate RegimeContrast: Adaptive IPTW has no longitudinal derivation. Use SequentialIPW (method='ipw'). | 7 |
| surv-codes | adaptive_iptw | api_redirection | method 'adaptive_iptw' cannot estimate RegimeMean: Adaptive IPTW has no longitudinal derivation. Use SequentialIPW (method='ipw'). | 7 |
| surv-codes | atmle | invalid_declaration | method 'atmle' cannot estimate RegimeContrast: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| surv-codes | atmle | invalid_declaration | method 'atmle' cannot estimate RegimeMean: adaptive TMLE needs trial membership; declare TrialWithExternalData(source=). | 7 |
| surv-codes | collaborative_tmle | api_redirection | SurvivalCTMLE fits its candidate mechanisms as the main-term logistic models of the source, so it takes no treatment_learner=, censoring_lea | 6 |
| surv-codes | collaborative_tmle | inference_gap | SurvivalCTMLE draws no bootstrap and no repeated split. The source offers a bootstrap but gives no evidence for it, and no result supports a | 4 |
| surv-codes | collaborative_tmle | inference_gap | SurvivalCTMLE builds no simultaneous band. A band is a joint confidence statement, and no result supports a confidence statement after the c | 2 |
| surv-codes | collaborative_tmle | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 2 |
| surv-codes | drtmle | api_redirection | SurvivalDRTMLE fluctuates the event hazard, as Díaz (2019) does, so survival_model is 'hazard' and there is no pseudo-outcome learner. Fit L | 12 |
| surv-codes | drtmle | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 2 |
| surv-codes | ep | different_estimand | method 'ep' cannot estimate RegimeContrast: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| surv-codes | ep | different_estimand | method 'ep' cannot estimate RegimeMean: EP estimates a ConditionalContrast. Fit method='tmle' for this estimand. | 7 |
| surv-codes | gcomp | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 2 |
| surv-codes | gcomp | invalid_declaration | repeats combines independent cross-fitting splits, and enabled=False makes no split to draw or repeat. Enable cross-fitting or set repeats=1 | 2 |
| surv-codes | ipsi | api_redirection | method 'ipsi' cannot estimate RegimeContrast: IPSI fits one treatment decision per node, and this design holds one baseline decision over ev | 7 |
| surv-codes | ipsi | api_redirection | method 'ipsi' cannot estimate RegimeMean: IPSI fits one treatment decision per node, and this design holds one baseline decision over every  | 7 |
| surv-codes | ipw | invalid_declaration | SequentialIPW fits no outcome regression, so outcome_learner= has nothing to fit. The estimate reads the treatment and censoring mechanisms  | 10 |
| surv-codes | ipw | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 2 |
| surv-codes | ipw | invalid_declaration | repeats combines independent cross-fitting splits, and enabled=False makes no split to draw or repeat. Enable cross-fitting or set repeats=1 | 2 |
| surv-codes | parametric_gformula | invalid_declaration | the parametric g-formula fits no sequential pseudo-outcome regression, so pseudo_learner= has nothing to fit. The estimate reads the covaria | 10 |
| surv-codes | parametric_gformula | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 2 |
| surv-codes | parametric_gformula | invalid_declaration | repeats combines independent cross-fitting splits, and enabled=False makes no split to draw or repeat. Enable cross-fitting or set repeats=1 | 2 |
| surv-codes | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate RegimeContrast: a survival, competing-risk, horizon or separable target needs an at-risk and event audit | 7 |
| surv-codes | riesz_tmle | implementation_gap | method 'riesz_tmle' cannot estimate RegimeMean: a survival, competing-risk, horizon or separable target needs an at-risk and event audit of  | 7 |
| surv-codes | sdr | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 2 |
| surv-codes | tmle | invalid_declaration | longitudinal TMLE cannot apply point-treatment option(s): ['fluctuation']. Remove them or use a PointTreatment design. | 2 |

