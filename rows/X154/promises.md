# X154 promise inventory (C1)

Pinned cleverly-tmle `main` 4e57880a. One line per promise, with the check that tests it
(probe in `probes/`, fuzzer record, or an existing unit test read as evidence). Sources:
`docs/technical-reference/adaptive-tmle.md` (TR-A), `adaptive-iptw.md` (TR-I),
`docs/user-guide/trial-with-external-data.md` (UG-T), `methods-learners.md` (UG-M), the
docstrings of `AdaptiveTMLEMethod`, `AdaptiveIPTWMethod` and `AdaptiveTMLEResult`, the support
rows (`_support_rows.py::_adaptive_iptw_rows`; `atmle` has none) and the tutorial
`docs/examples/trial-with-external-data.ipynb`.

## Adaptive TMLE (`AdaptiveTMLEMethod`, `TrialWithExternalData`, `TrialATE`)

| id | promise | source | check |
| --- | --- | --- | --- |
| A1 | `TrialATE(population="pooled")` estimates Psi = E_W[tau_1(W)] over all rows; `"trial"` estimates Psi_2 over the trial rows | TR-A Data and estimands | C2 known truth on `_atmle_laws` (p05); unit `test_atmle_exact.py` |
| A2 | every estimate carries status `working_model_projection` and label experimental | TR-A Inference status | fuzzer + p05 |
| A3 | the interval covers Psi_w at the selected working models | TR-A Inference status | study A (registered); smoke only, no verdict move |
| A4 | default dictionary: linear, 5 hinge knots, all pairwise products; screened by k_min; pivoted QR | TR-A The dictionary | p02 width count; C6 |
| A5 | "The default stays small for stability at the sizes of the registered study" | TR-A dictionary | C6 ladder (studies used 1-3 covariates) |
| A6 | each refusal in the Refusals table is raised before any learner fits | TR-A Refusals; docstring "refused before any fit" | fuzzer `point-trial-external` (learner_fits = 0), `test_atmle_refusals.py` spy |
| A7 | `effect.estimate()` with no method picks `atmle` on a trial design, with the default library; that library "takes minutes at a few thousand rows" | UG-T | C6 default-library cell |
| A8 | `form="cv"` needs >= 3 folds and cross-fitting on; `repeats > 1` refused; unread settings refused by name | docstring, TR-A | fuzzer (in_sample, bootstrap, simultaneous, two_jobs, repeated_splits all refused at 0 fits) |
| A9 | DataError: an arm with all outcomes missing, a null in the source column, no trial or no external row, a one-arm trial | TR-A Refusals | p03 edge cases |
| A10 | warns when external treated rows <= max(20, 1%) of external rows; warns on A3 mass below 0.01 (pooled only) | TR-A, UG-T | p03 |
| A11 | `AdaptiveTMLEResult` supports estimate, estimates, to_frame, summary, covariance, influence_curves, contrast, save, load; support/score/nuisance/corrections reports | TR-A Result surface | p04 surface probe |
| A12 | `score_equations` refuses an explicit `tolerance=` | TR-A Result surface | p04 |
| A13 | sensitivity, refutation and truncation curve refuse before point-treatment code runs (`_trial_family`) | TR-A, `_trial_family.py` | `test_atmle_workflow.py`; p04 spot check |
| A14 | `result.diagnostics.learners()` holds the selected working model fixed | TR-A Validation issues | p04 (runs, refits counted) |
| A15 | the stopping rule |P_n D| <= sd(D)/(sqrt(n) log n) or 50 passes, with ConvergenceWarning at 50 | TR-A | p05 score report |
| A16 | outer folds stratified by S (and S x Y for binary Y) | TR-A differences table | p04 fold check |
| A17 | a fixed `random_state` repeats bit for bit; row order invariance with explicit folds | plan C2 | p06 invariances |
| A18 | the fit does not mutate the user's frame | plan C3 | p03 |
| A19 | `planned_fits` states the fit count before it runs | plan C4/C6 | C6 cells (counted vs planned) |

## Adaptive-propensity IPTW (`AdaptiveIPTWMethod`, `AdaptiveIPTW`)

| id | promise | source | check |
| --- | --- | --- | --- |
| I1 | point estimate for every supported fit; SE/CI/p-value only with a declared complete-data mechanism; otherwise status `estimated_mechanism_plugin` and `std_error` raises CapabilityError | TR-I, UG-M | fuzzer (all fits plugin), p07 |
| I2 | cross-fitted fit adds K(K-1)/2 mechanism fits per estimated factor ("45 at n_folds=10") | TR-I S5 | p07 counted fits; UG-M says "each ordered pair ... 90 fits" (conflict, see findings) |
| I3 | `n_folds=2` cross-fitted is refused (R21) | TR-I | p07 |
| I4 | support label: estimated mechanism + selecting reduced learner reads experimental; known mechanism + fixed-basis reduced learner on a support row reads supported | TR-I, support rows | fuzzer support records, p07 |
| I5 | repeated fit refuses covariance(), contrast(), ratio(); simultaneous band with >1 estimate refused before learners when it would report intervals | TR-I Repeated splits | p07 |
| I6 | non-TMLE: the X130 learner tools refuse with API_REDIRECTION to a TMLE method | decisions 2026-11-30 | p07 |
| I7 | `rr`, `or`, `paf` raise DataError when a needed mean leaves its domain; default report drops it with DataWarning | TR-I | p07 |
| I8 | default library fit takes 30 to 120 s | TR-I, UG-M | C6 default-library cell |
| I9 | longitudinal designs refuse with redirection to SequentialIPW | fuzzer refusal text | fuzzer long-codes (refused, api_redirection) |
| I10 | on `TrialWithExternalData`, refused as reading pooled rows as one population | TR-A Refusals | fuzzer point-trial-external |
