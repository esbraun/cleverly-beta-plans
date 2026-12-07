# X155 promises (C1)

Pinned cleverly-tmle main `4e57880a`. Sources: `docs/technical-reference/riesz-tmle.md` (TR),
`docs/technical-reference/scope-and-refusals.md#riesz-representer-tmle` (SR),
`validation-methods.md#riesz-tmle-fits` (VM), support rows `RZ01`-`RZ05`
(`_support_rows.py:4598-4701, 8092-8150`), `RieszTMLEMethod` and `riesz/` docstrings. Each line:
promise, then the check (probe or test) and its kind (exact / asymptotic). Verdicts go to
`coverage.md`.

## Estimation (C2, T3)

| id | promise | check |
| --- | --- | --- |
| P1 | default representer is `DirectRiesz`; a direct fit fits no treatment, censoring or missingness model (TR "What this solves", "The direct representer") | p03: mechanism learners instrumented, zero calls; point and regimen (exact) |
| P2 | analytic covariate point fit equals `method="tmle"`; analytic weighted point fit equals `TMLE(target_weights=True)`; analytic weighted regimen fit equals `LTMLE` (TR "Catalog") | p03 exact, same folds and learners |
| P3 | direct agrees with analytic on a known law (scope extra focus) | p04 asymptotic, oracle-free GLM learners, MC smoke <= 200 reps, k = 3 |
| P4 | targeted curve has empirical mean zero to solver tolerance (TR "Targeting") | p03 exact, from stored stages |
| P5 | direct representer balance on the dictionary to the solver's tolerance (T3): KKT of the Lasso, `|G rho - M| <= r` | p05 exact |
| P6 | storage innermost first; `omega_observed`/`omega_plugin` products (TR "Estimands") | existing `test_riesz_exact.py`, `test_riesz_longitudinal.py`; p05 recomputes products |
| P7 | estimates on known law within MC error (C2 smoke; arm means, ATE, RR, OR, MTP, MAR mean, regimen mean and contrast) | p04 smoke |
| P8 | invariances: row order, column order, pandas index, dtypes, dotted names, arm relabel, symmetry ATE(a,b) = -ATE(b,a), ratio inverts (C2) | p06 exact with explicit folds |
| P9 | path agreement: `save`/`load`, `n_jobs`, `random_state` repeat, `max_memory_bytes`, summary/to_frame/attributes, `RieszResult.from_fit` (C2) | p06 exact |
| P10 | nonzero witnesses for vanishing terms (C2): MAR cell factor, censoring factor, cell indicator off-cell | existing tests listed in TR; read and cite |

## Dictionary (T3 extra focus)

| id | promise | check |
| --- | --- | --- |
| D1 | `p = 1 + L J^{d_c}`, `J(n) = max(4, floor(n^{1/5}))`, R-D4 refuses above 4,096 before any learner, plan and fit (TR table) | X155-F1 tests; p01; p07 the table's boundaries |
| D2 | dictionary kinds `sieve`/`sieve_unbounded`/`saturated`/`fixed` and their interval policy (TR "Dictionary kind") | p07: one of each, interval shown/experimental/withheld |
| D3 | a user dictionary: no size guard is promised; the solver "accepts" at most 4,096 columns (R-D4 text) | p02 (user tensor of 5.8M columns: raw `MemoryError`) |
| D4 | categorical history levels unseen in training get zero on crossed columns (`StageDictionary.evaluate`) | p07 exact |

## Refusals (C4)

| id | promise | check |
| --- | --- | --- |
| R1 | every SR row refuses before any learner with its code; `planned_fits` raises the same | p08: each trigger, refusing learners, plan and fit |
| R2 | `ProvidedRepresenter` refused at fit (R2), R-P1 without `alpha_star` | p08 |
| R3 | assessment operations per VM table refuse or run as stated | p09 |

## Labels (C5)

| id | promise | check |
| --- | --- | --- |
| L1 | `supported` only for RZ01-RZ05 configurations: cross-fitted, unweighted, unclustered, one draw, covariate submodel, default dictionary and tuning; appendix tuning, `sieve_unbounded`, `saturated` read experimental; `fixed` withholds | p10 label grid |
| L2 | `riesz_score_unsolved` withholds on an unsolved node (D19) | p10 (max_iter=1) |

## Scale (C6) and API (C7)

| id | promise | check |
| --- | --- | --- |
| S1 | R0/R1 cells; default direct refuses at p = 100 (R-D4), so the R0/R1 verdict cells run `AnalyticRepresenter` and a declared small dictionary | p11 harness cells; evidence to `rows/X141/audit-evidence-X155.md` |
| A1 | argument names and result surface match siblings; no global state change; warnings once | p12 |
