# Composition fuzzer

1848 records, 1848 attempted fits: crash 21, fit 278, refused 1548, timeout 1

Labels of fitted estimates: experimental 262, supported 16

## Listed for the rows (the fuzzer judges nothing)

### refused under default options although available_methods says available (28)

- 16 x `CapabilityError` at `cleverly/estimators/two_phase.py:276 _raise`: The two-phase and case-control corrections need the estimator's full-data influence curve as the design weight times the (e.g. point-case-control / ate / adaptive_iptw / default)
- 8 x `CapabilityError` at `cleverly/riesz/direct.py:242 plan_dictionaries`: the default dictionary for stage 0 (paper stage 1) has 327681 columns at this training size, above the 4,096 the minimum (e.g. point-cluster / ate / riesz_tmle / default)
- 4 x `CapabilityError` at `cleverly/estimators/ctmle.py:4267 _resolve_estimands_for_data`: C-TMLE has no clustered result. The search draws selection folds and, inside each of them, nested folds, and no reviewed (e.g. point-cluster / ate / collaborative_tmle / default)

### planned_fits and estimate disagree (40)

- 40 x `None` at `None`: the default dictionary for stage 0 (paper stage 1) has 327681 columns at this training size, above the 4,096 the minimum (e.g. point-cluster / ate / riesz_tmle / default)

### retried without learners the method refused (harness's learner set) (60)

- 60 x `MethodConfigurationError` at `treatment_learner`: a direct representer fits no treatment, censoring or missingness model, so the declared learner would be ignored. Drop t (e.g. point-cluster / ate / riesz_tmle / default)

### timeout (1)

- `{'case': 'point-weights', 'estimand': 'ate', 'method': 'collaborative_tmle', 'options': 'bootstrap'}`

### crash in estimate (21)

- 7 x `ValueError` at `cleverly/estimators/ctmle.py:4375 _check_estimands`: selection_estimand='ate' is not among the requested estimands ['rr']; the selection has to be made for an estimand you a (e.g. point-weights / rr / collaborative_tmle / default)
- 7 x `ValueError` at `cleverly/estimators/ctmle.py:4375 _check_estimands`: selection_estimand='ate' is not among the requested estimands ['or']; the selection has to be made for an estimand you a (e.g. point-weights / or / collaborative_tmle / default)
- 7 x `ValueError` at `cleverly/estimators/ctmle.py:4375 _check_estimands`: selection_estimand='ate' is not among the requested estimands ['ey1']; the selection has to be made for an estimand you  (e.g. point-weights / mean1 / collaborative_tmle / default)

### crash in planned_fits (21)

- 7 x `ValueError` at `cleverly/estimators/ctmle.py:4375 _check_estimands`: selection_estimand='ate' is not among the requested estimands ['rr']; the selection has to be made for an estimand you a (e.g. point-weights / rr / collaborative_tmle / default)
- 7 x `ValueError` at `cleverly/estimators/ctmle.py:4375 _check_estimands`: selection_estimand='ate' is not among the requested estimands ['or']; the selection has to be made for an estimand you a (e.g. point-weights / or / collaborative_tmle / default)
- 7 x `ValueError` at `cleverly/estimators/ctmle.py:4375 _check_estimands`: selection_estimand='ate' is not among the requested estimands ['ey1']; the selection has to be made for an estimand you  (e.g. point-weights / mean1 / collaborative_tmle / default)

### method never fitted in any case or option set (8)

- `{'method': 'atmle'}`
- `{'method': 'ep'}`
- `{'method': 'gcomp'}`
- `{'method': 'ipsi'}`
- `{'method': 'ipw'}`
- `{'method': 'parametric_gformula'}`
- `{'method': 'riesz_tmle'}`
- `{'method': 'sdr'}`

## Refusals (not findings; how much of each surface refused)

| case | method | reason | message | attempts |
| --- | --- | --- | --- | --- |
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

