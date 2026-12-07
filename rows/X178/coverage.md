# X178 coverage

Pinned cleverly-tmle `main` 4e57880a. Each item: pass, a finding id, pending (with what it waits
on), or not applicable with the reason. Promise ids are in [promises.md](promises.md); probes in
[probes/](probes/). Findings live in the plan's
[findings folder](../../external-review/library-audit-2026-12-06/findings/README.md).

## C1 Promise inventory

Pass: [promises.md](promises.md), 28 promises, each with its check. Tutorials: the roster assigns
none to X178; the assessment tutorials listed in `docs/user-guide/assessment.md` belong to the
family rows that own their fits.

## C2 Correctness against the promise

| item | kind | verdict |
| --- | --- | --- |
| influence-curve score row equals the mean of the reported curve (P12) | exact | pass (`p08`) |
| fluctuation score rows in the outcome's units against `tolerance * se / sqrt(n)` (P11) | exact | X178-F3 |
| `influence()` Kish count, skewness, kurtosis, relative SD of the variance (P14) | exact | pass (`p08`, rtol 1e-9) |
| `nuisance_models()` stored out-of-fold propensity, calibration slope, AUC, Brier, log loss (P15) | exact | pass (`p08`; the slope's SE is the sandwich with an n/(n-1) factor, 1.00017 at n = 3,000, a convention) |
| `CoverageStudy` coverage, bias, root-n bias, Monte Carlo SD, SE ratio, RMSE from the records (P22) | exact | pass (`p05`, rtol 1e-12) |
| the assessment cache returns the answer to the arguments asked (P19) | exact | X178-F1 |
| cache eviction keeps answers that fit learners (P20) | exact | X178-F2 (the DR-TMLE E-value is filed evictable) |
| seeded combined refits repeat; `random_state` reseeds; an unseeded fit records its drawn seed (P7) | exact | pass (`p07`) |
| `corrections()` identity and correction rows on `DRTMLE` (P13) | exact | pass by the existing witness `TestTheReportedCurveIsCentredWhereTheBoundBinds` (`tests/unit/test_drtmle_fit.py`) and `p03` statuses (`passed` on `point-drtmle`, `not_applicable` elsewhere) |
| oracle identities, TMLE against one-step, Monte Carlo smoke | asymptotic | not applicable: X178 owns no estimator; the check instruments are exact functions of a fit |
| nonzero witness for a term that vanishes at the truth | exact | `p02` (a one-step solve that leaves a score, for F3); `p04` (a control with a planted effect, for F1) |

## C3 Input edge cases

| item | verdict |
| --- | --- |
| pandas `Series` and NumPy arguments to cached operations | X178-F1 |
| outcome units far from 1 (span 1.4e-5 to 1.4e6) | X178-F3 |
| a coverage study with failing draws; a checkpoint holding another object | X178-F5, X178-F6 |
| unknown operation, non-mapping `arguments`, unknown refute test, an argument to an argument-free check | pass (named `KeyError`, `TypeError`, `ValueError`, `p07`) |
| the rest of the C3 list (dtypes, NaN, categories, times, weights) | not applicable: data ingestion is X147, estimators their rows; the checks read fitted results |

## C4 Errors and refusals

| item | verdict |
| --- | --- |
| `assess()` refuses arguments to `score_equations`, accepts an empty mapping | pass (`p07`) |
| a refusal after invocation becomes `unavailable` and keeps its arguments | pass (`p07`: an estimand the fit never reported) |
| `tuning()` with no tuned cap refuses `invalid_declaration` | pass (`p07`) |
| non-TMLE fits refuse the inverse-weight test with the redirection (decisions 2026-11-30) | pass (adaptive IPTW, `p09`) |
| SDR `score_equations` reads `not_applicable` with the redirection | pass (`p03`) |

## C5 Support-label honesty

Not applicable as labels: the checks carry no support label. The capability table of each family
is rebuilt from the declarations by `tests/unit/test_assessment_coverage_table.py`; the declared
cost of the DR-TMLE E-value is wrong (X178-F2).

## C6 Scale

| item | verdict |
| --- | --- |
| R0 (100k x 100, L0): `support` 0.06 s, `nuisance_models` 5.4 s, `score_equations` 0.002 s, `influence` 0.01 s, `validate` 5.6 s, `run_all` 5.5 s, `assess()` 5.5 s, `assess(include_retargets=True)` 6.0 s; fit 7.8 s wall | pass (threshold max(60 s, 0.5 x fit)) |
| R1 (100k x 100, CatBoost): `support` 0.07 s, `nuisance_models` 5.2 s, `score_equations` 0.003 s, `influence` 0.01 s, `validate` 5.0 s, `run_all` 5.6 s, `assess()` 5.9 s, `assess(include_retargets=True)` 6.3 s; fit 175 s wall (169 s learner, 6 s overhead) | pass. The DR-TMLE E-value refits are outside this route (X178-F2) |
| `assess()` with no flags fits no learner, every harness composition | X178-F2 (DR-TMLE); pass elsewhere (`p03`) |

## C7 API consistency

| item | verdict |
| --- | --- |
| `report(name)` on every combined report | X178-F4 |
| global state after `assess(include_refits=True)`: NumPy RNG, warning filters, open figures | pass (`p07`) |
| `correction_check`, `CorrectionCheck`, `summarize_replications` are exported but absent from the API autosummary | recorded for the minors PR (docs) |
