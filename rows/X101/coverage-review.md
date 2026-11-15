# Refutation, validation and sensitivity coverage review (2026-11-14)

Eric asked (2026-11-14 05:22Z, via the coordinator) whether the refutation, validation and
sensitivity methods cover the recently merged estimators and options and the rows in flight.
Checked on cleverly-tmle main `709e2207`.

## Method

`assessment_capabilities` and both facades' `capabilities` were read on every kind in
`tests/unit/_capability_sweep_support.py:KINDS` (65 fits), and on fits the sweep lacks:
`SurvivalDRTMLE`, `SurvivalCTMLE`, the continuous-time survival TMLE (X91 part G), ATT, ATC,
risk ratio, and the known-mechanism ATT/ATC. Each row that read available was then called.

## Findings, ranked

| # | finding | evidence | disposition |
| ---: | --- | --- | --- |
| 1 | `ContinuousSurvivalResult` has no `diagnostics`, `sensitivity`, `validate()`, `assess()` or `assessment_family`. `refute`, `nuisance_diagnostics`, `score_check`, `positivity_report` and `truncation_curve` raise `AttributeError` (`estimator`, `data`, `nuisance`) instead of refusing. X6 PR C adds only `evalue` | probe on `tests/unit/test_continuous_survival.py:_sample(300)`, study route | X101 |
| 2 | `marginal_sensitivity_bounds` builds its limits with `reference_quantile(1 - level)` (`sensitivity/marginal.py:1186`), a normal quantile, while the fit reports a t reference (`estimate.reference_df`). On `make_clustered(360, cluster_size=30, seed=7)` (12 clusters, t with 10 df) the Γ = 1 limits are 0.493 ± 1.238 beside the fit's 0.493 ± 1.406. The omitted-variable bound already reads `reference_df` (`omitted_variable.py:2698`) | probe | Fix-15 |
| 3 | `marginal_bounds()` with no estimand resolves to the ATE of any two-arm fit (`marginal.py:809-811`). On an ATT fit (att 0.168) it bounds the ATE (0.155 at Γ = 1); on a risk-ratio fit it bounds the ATE too. The facade gate `_defaults_to_ambiguous_estimand` (`assessment.py:2052`) reads only an `estimand="ate"` default, so a `None` default resolved inside the function escapes it, and `assess()` prints the ATE bound in an ATT fit's report | probe | Fix-15 |
| 4 | Capability rows read `passed` where the call refuses: `diagnostics.truncation_curve` of `SurvivalDRTMLE` and `SurvivalCTMLE` (the call raises the X62 refusal from `longitudinal/estimator.py:9832-9839`; constants `drift.py:1254`, `collaborative.py:307`). The ATT and ATC E-value rows agree with their calls (refused on a binary outcome, run on a Gaussian one). The sweep has no survival DR-TMLE, survival C-TMLE, ATT, ATC, ratio, continuous-time, EP or adaptive-TMLE kind, so RM23's instrument never asks these rows | probe | Fix-15 |
| 5 | The adaptive TMLE of a trial with external data (X90) refuses every refutation and sensitivity row with an `inference_gap` and no roadmap id (`_trial_family.py:53`). The refit checks (a placebo within the trial, subset, a noise covariate, bootstrap) look like natural extensions; a bias-model sensitivity needs a source | declarations | X102, roadmap only, on demand |
| 6 | In-flight rows: X35's known-score ATT changes the ATT representer (bound rows must be re-derived or refused); X11 (j3, k2, f3), X77 and X70 (a, b1, c) need assessment rows and sweep kinds for their new fits; Fix-9 must route `truncation_curve` and the band placebo through the corrected ratio. P1 PR 3 already covers projection refutes and bounds | plans | relayed through the coordinator |
| 7 | Already tracked: longitudinal bounds and tilt (F16), survival DR/C-TMLE replays and truncation (X62 (f), (g)), structural bounds (F16, F13), E-values of ATT and regimes (F34) | roadmap | none |
