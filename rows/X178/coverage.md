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
| the assessment cache returns the answer to the arguments asked (P19) | exact | X178-F1; a hit returns the stored mutable object, X178-F7 |
| cache eviction keeps answers that fit learners (P20) | exact | X178-F2 (the DR-TMLE E-value is filed evictable) |
| seeded combined refits repeat; `random_state` reseeds; an unseeded fit records its drawn seed (P7) | exact | pass (`p07`) |
| `corrections()` identity and correction rows on `DRTMLE` (P13) | exact | pass by the existing witness `TestTheReportedCurveIsCentredWhereTheBoundBinds` (`tests/unit/test_drtmle_fit.py`) and `p03` statuses (`passed` on `point-drtmle`, `not_applicable` elsewhere) |
| oracle identities, TMLE against one-step, Monte Carlo smoke | asymptotic | not applicable: X178 owns no estimator; the check instruments are exact functions of a fit |
| path agreement: `assess()` before and after `save()` then `load()` | exact | pass (`p10`: check, status and detail columns equal) |
| path agreement: `assess(include_refits=True)` refute table under `n_jobs=1` and `n_jobs=4` | exact | pass (`p10`) |
| path agreement: `keep_learners`, `max_memory_bytes` | exact | not applicable: the no-flag checks read stored predictions and fit nothing; `keep_learners` and the point memory guard are X148's and X150's (X148 coverage: point fits refuse `max_memory_bytes`) |
| invariances (row order, column order, dtypes) | exact | not applicable here: the checks are functions of the fit's stored arrays, so an invariance of the fit carries over; the fits' invariances are the family rows'. String arms and dotted, spaced column names run through `assess()` (`p10`) |
| the influence-curve Kish count under weights and clusters (cluster sums) | exact | pass (`p10`: weighted 325.5, 150 clusters 52.4, hand equal) |
| P3, P4, P9 statuses, tables and the capability table | exact | pass: read on every harness composition (`p03`, summaries and frames raise nothing); the table rebuild and the battery reader are the existing tests `test_assessment_coverage_table.py`, `test_post_fit_assessment_battery.py`, `_battery_reader.py`, read at 4e57880a |
| P2 each deferred row names the flag or argument that runs it | exact | pass (`p07`: each of the six deferred rows names the call and the flag or argument, `include_retargets=True`, `include_refits=True`, `checks`, `covariates`, `grid`) |
| P21 a derived result starts with an empty cache; the cache saves with the result | exact | pass by the existing tests `tests/unit/test_assessment_cache*.py` (read); save keeps answers (`p10` round trip) |
| P26 verdict wording names undercoverage beyond 3 MC SE | exact | pass (`p05`: a study at coverage 0.65 of 40 draws reads as undercovering; `simulation_reading` read against its docstring) |
| P27 a selector-path collaborative study measures the plug-in diagnostic | exact | pass by the existing test `tests/unit/test_simulation_summary.py` (mixed witness, mutation and uniform control), read |
| nonzero witness for a term that vanishes at the truth | exact | `p02` (a one-step solve that leaves a score, for F3); `p04` (a control with a planted effect, for F1) |

## C3 Input edge cases

| item | verdict |
| --- | --- |
| pandas `Series` and NumPy arguments to cached operations | X178-F1 |
| sampling weights; 150 clusters of 10; 1 % treated; perfect separation; a near-constant binary outcome (3 events in 1,500); string arm labels; dotted and spaced column names | pass (`p10`): every check runs and summarizes; 1 % treated and separation read `overlap: warning`, separation also `models: warning`; the near-constant outcome reads `equations solved: failed`, a true failure (the fluctuation stopped on `separation_suspected`, score 5.0e-4 against a bar of 5.1e-8, `p17`); no warning raised by `assess()` in any case |
| outcome units far from 1 (span 1.4e-5 to 1.4e6) | X178-F3 |
| a coverage study with failing draws; a checkpoint holding another object | X178-F5, X178-F6 |
| unknown operation, non-mapping `arguments`, unknown refute test, an argument to an argument-free check | pass (named `KeyError`, `TypeError`, `ValueError`, `p07`) |
| the rest of the C3 list (NaN, categories, times, panels) | not applicable: ingestion is X147's and the estimators' rows'; a check reads the fitted arrays, which these cases change only through the fit |

## C4 Errors and refusals

| item | verdict |
| --- | --- |
| `assess()` refuses arguments to `score_equations`, accepts an empty mapping | pass (`p07`) |
| a refusal after invocation becomes `unavailable` and keeps its arguments | pass (`p07`: an estimand the fit never reported) |
| `tuning()` with no tuned cap refuses `invalid_declaration` | pass (`p07`) |
| non-TMLE fits refuse the inverse-weight test with the redirection (decisions 2026-11-30) | pass (adaptive IPTW, `p09`) |
| SDR `score_equations` reads `not_applicable` with the redirection | pass (`p03`) |
| the composition fuzzer's output for this surface | read: X145's fuzzer records only whether each facade's `capabilities` ran (it calls no check), and none raised on any composition (`harness/observations.md` names no assessment item); the checks themselves are swept by `p03` |
| warnings counted | pass: `assess()` raised no warning on any `p10` case (counted with `catch_warnings`, 1,500 rows); the R0 and R1 cells do not record warnings, so the reference size is not counted |
| `planned_refits` agrees with `assess` deferrals | not applicable: `planned_refits` counts `refute()`'s refits, X172's |

## C5 Support-label honesty

Not applicable as labels: the checks carry no support label of their own. The `nuisance_models` note restates the fit's inference status ("This fit reports no confidence interval ..." on adaptive IPTW, `p09`), which matched the estimate's status on every harness composition read in `p03`. The capability table of each family
is rebuilt from the declarations by `tests/unit/test_assessment_coverage_table.py`; the declared
cost of the DR-TMLE E-value is wrong (X178-F2).

## C6 Scale

| item | verdict |
| --- | --- |
| R0 (100k x 100, L0): `support` 0.06 s, `nuisance_models` 5.4 s, `score_equations` 0.002 s, `influence` 0.01 s, `validate` 5.6 s, `run_all` 5.5 s, `assess()` 5.5 s, `assess(include_retargets=True)` 6.0 s; fit 7.8 s wall | pass (threshold max(60 s, 0.5 x fit)) |
| R1 (100k x 100, CatBoost): `support` 0.07 s, `nuisance_models` 5.2 s, `score_equations` 0.003 s, `influence` 0.01 s, `validate` 5.0 s, `run_all` 5.6 s, `assess()` 5.9 s, `assess(include_retargets=True)` 6.3 s; fit 175 s wall (169 s learner, 6 s overhead) | pass. The DR-TMLE E-value refits are outside this route (X178-F2) |
| `assess()` with no flags fits no learner, every harness composition | X178-F2 (DR-TMLE: about 65 min of CatBoost refits at n = 100,000 by the findings review's timing); pass elsewhere (`p03`) |
| n ladder, L0, p = 100, warm median of 3 (`p11`): `nuisance_models` 0.64, 1.6, 5.2, 15.6 s at 10k, 30k, 100k, 300k; `validate` and `assess()` the same within 0.3 s; `support` 0.007 to 0.17 s | pass: local slopes 0.84 to 1.0 (bar 1.3); extrapolated to 1M about 52 s (output in `cells/p11-ladder.txt`) |
| p ladder | not applicable: the checks read stored predictions (one column per model), so their cost does not grow with p; R0 and R1 at p = 100 agree |
| memory | pass on RSS growth, not peak: the process RSS after each check exceeds the RSS before it by at most 15.6 MB at R0 and R1 (`cells/ops-R0.json`, `cells/ops-R1.json`); the cells' whole-run peak, fit included, is 1.19 GB at R0 and 1.46 GB at R1, below 3 GB. A check's own transient peak was not sampled |
| R2 | not applicable: no check grows with p |

## C7 API consistency

| item | verdict |
| --- | --- |
| `report(name)` on every combined report | X178-F4 |
| global state after `assess(include_refits=True)`: NumPy RNG, warning filters, open figures | pass (`p07`) |
| `correction_check`, `CorrectionCheck`, `summarize_replications` are exported but absent from the API autosummary | nit, fixed in the minors PR with F4 to F7 (no finding file: plan section 1 nit, docs) |

## T12 items owned elsewhere

`learners()` (X130, "a fail or nothing"), inverse-weight calibration (X132), censored PIT (X131)
and the density checks belong to X179 (`symbol-map.md`, `## X179`). This row checked only that
the inverse-weight test refuses a non-TMLE fit with the redirection (`p09`) and that
`nuisance_models()` carries its reading.

## Findings review

Review 1 (Opus, fresh subagent, 12-07): all six findings confirmed; F1 wording narrowed (the
Series trigger, the unreproduced repr paths reworded as code reading), F2 given its CatBoost
cost, F3 given the mechanism and reduced rows and its reach, F5 reclassed `label`, F6's promise
basis corrected (the raw error is the minor; the version is an improvement); new X178-F7. Its
coverage gaps are closed above (C2 path agreement, C3 edge inputs, C4 fuzzer and warnings, C5,
C6 R1, ladder and memory, T12 owners).
