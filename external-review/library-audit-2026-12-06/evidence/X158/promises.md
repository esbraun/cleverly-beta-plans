# X158 promises (C1)

Pinned cleverly-tmle main `4e57880a`. Sources: `docs/technical-reference/dose-response.md` (TR-D),
`docs/technical-reference/msm-projections.md` (TR-M), the docstrings of `DoseResponse`,
`DoseResponseTMLE`, `DoseResponseCurve`, `MSMProjection`, `MSM`, `working_model_means`,
`dose_response_support` (DS), `_support_rows.py` rows T15 to T18 (SR), the tutorials
`docs/examples/dose-response.ipynb` and `docs/examples/msm-projections.ipynb` (roster: dose-response,
msm-projections). The longitudinal MSM promises (TR-M "The longitudinal projection", regimen MSMs)
were audited by X163 (its P18, p07: doc numbers, 200-rep smoke, design refusals); this row does not
repeat them and adds only what X163 did not run (C6 of the continuous dose, below).

Probes live in `probes/` (run from that folder with the cleverly venv; `common.py` holds the law).

## Dose-response curve (`DoseResponseTMLE`, `DoseResponseCurve`)

| id | promise | source | check |
| --- | --- | --- | --- |
| D1 | doc example runs and prints the frame with `bandwidth, dose, psi, band_lower, band_upper` | TR-D | p01 |
| D2 | the target is the local-linear equivalent-kernel smoothed curve on the declared interval D; weights integrate to one with zero first moment | TR-D Estimand | unit tests cited in TR-D; p05 truths computed by independent quadrature of `DoseResponse.weight` |
| D3 | interval needs both nuisances consistent; with the outcome regression right the remainder is zero | TR-D remainder | p05 (oracle Q smoke) |
| D4 | each pair: Wald interval from its cross-fitted curve; one simultaneous band over all pairs by the max-t multiplier bootstrap | TR-D estimator 5 | p05 (band joint coverage), p07 (band summary) |
| D5 | `quadrature_shift` recorded; a note and `DataWarning` above 0.05 SE | TR-D | p03 (tiny bandwidth), p04 |
| D6 | refusals before any learner: D outside the observed dose range; quadrature above 4 GiB; fewer than 20 distinct doses; clusters, replicates, missing outcome, two-phase, atoms, known mechanism, discrete or vector treatment | TR-D compositions | p03 (learner-fit counter), p09 |
| D7 | refusal after the nuisance fit naming the pair when the fitted density is zero where a weight is nonzero, or a fluctuation does not solve | TR-D | unit tests (`test_an_unsolved_fluctuation...`); not reached by p03 |
| D8 | `treatment_support=`: covering support changes nothing; cutting support refuses naming the pairs | TR-D | unit tests cited; p09 |
| D9 | study route equals the direct fit bit for bit | TR-D Study route | p02 |
| D10 | study route reads the listed `TMLEMethod` fields and refuses the others before any learner | TR-D Study route table | p09 |
| D11 | `pair_support` fields `rows, kish, min_density, max_covariate, below_floor`; a pair below the Kish floor reads `experimental` (`low_dose_support_plugin`) and warns | TR-D Support | p01, p03 |
| D12 | labels: binary/logistic/no strata supported (pairs and band); strata: pairs supported, band experimental; continuous/linear with q_bounds: pairs supported, band experimental; in-sample, weights, treatment-mechanism subset, other combos experimental; band needs Mammen, normal reference, at least 10,000 draws | TR-D Support label, DS | p03, p10 |
| D13 | the label does not read the learners, the sample size, the pairs or the law; `limits` say so | TR-D | p01 (limits column) |
| D14 | strata: each stratum's curve is `E{int w Q | V=v}` from one nuisance fit, named `[V=v]` | TR-D Compositions | p05 strata smoke |
| D15 | assessment: `support()`, `score_equations()`, `nuisance_models()`, `influence()` restate stored numbers, no refit; corrections and truncation_curve not applicable; refute and sensitivity refusals name X82 / X66 | TR-D Assessing | p07 |
| D16 | `keep_learners` changes no number; `max_memory_bytes` sets the budget only; `random_state` repeats | docstring | p02 |
| D17 | `summary()` prints pairs and band; full form adds assumptions | TR-D Study route | p01 |
| D18 | `save()` / `cleverly.load()` round trip | TR-D, results contract | p02 |
| D19 | `planned_fits` counts the fits and raises the fit's refusals | plan C4 | p03 |
| D20 | `fluctuation="logistic"` keeps the estimate in the outcome's range at interior pairs; the linear submodel can leave it | TR-D Estimand table | p04 |
| D21 | `DoseResponse` validates its declaration (increasing finite doses, distinct positive bandwidths, finite support, known kernel) | docstring | p03 |

## Point MSM projections (`MSMProjection`, `MSM`, `working_model_means`)

| id | promise | source | check |
| --- | --- | --- | --- |
| M1 | the coefficient is the projection of the counterfactual surface on the declared working model and weight, under identity, log and logit links | TR-M algorithm | p06 (continuous dose), p11 (arms) |
| M2 | a saturated model reproduces the per-arm report exactly | TR-M | unit tests; p11 |
| M3 | on a continuous dose the estimand is the integral over `[d_1, d_K]` (since cleverly-tmle #1122; at 4e57880a it was a trapezoid sum over the grid `doses=`, X158-F2), evaluated on a composite Gauss-Legendre rule with a doubling check; the fluctuation is the weighted one (covariate `h phi`, weights `1/g`, since #1151, X158-F6) | TR-M, `MSM` docstring | p06; `tests/unit/test_continuous_msm_integral.py` |
| M4 | identity link: a correct mechanism drives the remainder to exactly zero; a correct outcome regression gives zero under every link | TR-M "Under a link" | p06 (wrong Q, consistent density) |
| M5 | refusals: undeclared design or weight, estimated design or weight, array weight, continuous dose with missing outcome or intermediate, continuous dose with declared support or atoms, `MSM.linear` on non-numeric labels | TR-M tables | p11 |
| M6 | `working_model_means` reads the model back at each level with a link-scale interval; refuses continuous, modifier designs and median-of-draws fits | docstring | p11 |
| M7 | stratified MSM: one pooled fluctuation, stratum rank checked before any learner | TR-M Baseline strata | unit tests; p11 |
| M8 | `support` assessment unavailable on a continuous dose; simulated common cause runs on continuous coefficients | TR-M Assessing | p11 |
| M9 | labels: T18 (point-msm, continuous outcome), T15/T16/T17 (stratified MSMs, including the continuous dose under identity and logit links with strata) | SR | p10 |
