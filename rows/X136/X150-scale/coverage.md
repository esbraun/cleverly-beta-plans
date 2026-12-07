# X150 coverage

Pinned cleverly-tmle `main` 7fec4e78. Each item: pass, a finding id, pending (with what it waits
on), or not applicable with the reason. Promise ids are in [promises.md](promises.md); probes in
[probes/](probes/README.md). Findings live in the plan's
[findings folder](../../external-review/library-audit-2026-12-06/findings/README.md).

## C1 Promise inventory

Pass: [promises.md](promises.md), 47 promises, each with its check. Tutorials: pending (P42 to
P44, see the last section).

## C2 Correctness against the promise

| item | kind | verdict |
| --- | --- | --- |
| each target's estimand with oracle nuisances: mean, ATE (both references), RR, OR, ATT, ATC, in sample (p02, p04) | exact | pass, 1e-9 against a hand TMLE |
| three arms: every target, in sample and stacked (p11) | exact | pass |
| ATT/ATC: plug-in over the conditioning arm, efficient score solved, one-column hand TMLE (p04); weighted (p15); fold-evaluated (p21) | exact | pass |
| ratio intervals on the log scale and containing the point (p04, p11, p14) | exact | pass |
| `g_bounds` tuple and scalar that bind (p15); `"auto"` = 5/(sqrt(n) log n) for means and 0.025 for ATT (p24) | exact | pass |
| continuous outcome with `q_bounds`: logistic fluctuation on the scaled outcome (p15) | exact | pass. Note: learners are trained on the scaled outcome, as the quickstart's Details says |
| probability weights: weighted score and weighted plug-in, ATE and ATT (p15) | exact | pass |
| baseline strata: one block per stratum, marginal = share mixture (p15) | exact | pass |
| stacked, fold-targeted and fold-evaluated CV-TMLE with oracle nuisances (p05, p21) | exact | pass |
| folds disjoint and covering (p05) | exact | pass |
| `repeats` median rule and split-adjusted variance, R = 3, 4, 5, ATE, RR, OR (p13) | exact | pass |
| `one_step` against `iterative`: means, ATE, ATT, ATC, RR, weighted (p10, p21) | exact | pass (1e-10) |
| `target_weights` against the clever covariate (p10) | exact | pass: same equation, estimates differ at 6e-4 as two submodels should |
| path agreement: seed repeat, `n_jobs=4`, `keep_learners`, study API vs `TMLE`, attributes vs `to_frame`, `save`/`load` (p10) | exact | pass |
| path agreement: `max_memory_bytes` | exact | not applicable: point fits refuse it (no guard, X136 chokepoint) |
| invariances: arm relabelling (string, bool, Int64, float), non-default index, float32, dotted/space/unicode names, nullable dtypes (p07) | exact | pass (identical numbers) |
| invariances: row and column order | exact | not run with explicit folds keyed to unit ids; the oracle checks cannot see fold bookkeeping. Covered instead by the findings review's spy learner: across pooled, fold, `cv_evaluation` and `repeats=3`, no predict call touched a row of its own training fold (n = 2,000) |
| folds respect clusters (T1) | exact | pass (findings review: 400 clusters of 5, none split across folds) |
| frame mutation (default, weights, cluster, strata, `outcome_by_arm`) (p24) | exact | pass: the user's frame is unchanged |
| weights and clusters change the variance against a hand computation; per-estimand few-cluster floors | exact | not applicable here: X151 owns weights, clusters and the floors (roster); only the weighted score and plug-in were checked (p15) |
| nonzero witness for terms that vanish at the truth | exact | pass: every oracle check uses a law where both arm columns, the ATT odds term and the stratum blocks are nonzero (`p04`, `p15`); the stopping-rule, step-bound and treatment-covariate witnesses are pinned by the tests the TR names |
| TMLE against one-step correctness ladder | asymptotic | pending X145's harness |
| Monte Carlo smoke, 200 reps, n = 2,000: logistic learners stacked and in sample (all seven targets); CatBoost 100 iterations stacked; continuous with `q_bounds`; three arms in sample (p18, p19) | asymptotic | pass, no alarm (coverage 0.93 to 0.985, bias within 4 MC SE or below 0.1 SD) |
| smoke, clustered with one dominant cluster (p23) | asymptotic | alarm X150-F5 (declared study, X151) |

## C3 Input edge cases

| item | verdict |
| --- | --- |
| n below the fold count; n = 30 (p07) | pass (refuses below 10; fits at 30) |
| an arm absent from folds (4 treated rows), 1% treated, a third arm with 3 rows (p07) | pass (fits; three-arm reads experimental) |
| near-violation and perfect separation (p07, p09) | pass: fits, warns that 65% of rows sit at the limits, points to `truncation_curve()` |
| constant, duplicated covariates; p > n (p07) | pass |
| NaN, inf, `pd.NA` in covariates, treatment, outcome, weights (p07, p22) | pass (named `DataError`) |
| category seen once; 1,000-level categorical; numeric-as-string (p07) | pass: more than 50 levels refused with a named `DataError` (X147's data surface) |
| object, string, bool, pandas categorical, nullable `Int64`/`boolean` columns (p07) | pass |
| polars, Arrow-backed pandas, `pyarrow.Table` (p22) | pass (the `pyarrow.Table` line of the p22 log is the probe indexing a returned `pyarrow.Table`; psi 0.0909497 equals the pandas fit) |
| string and boolean treatment labels (p07) | pass |
| non-string column names (p07) | crash (raw `AttributeError`/`TypeError`): X147's surface (`utils/frames.py:181`), already reported to X147 by X163 (X163-F2); not filed again |
| constant categorical refused while a constant numeric covariate fits (p07) | inconsistency in X147's surface (`data/causal_data.py:2890`); reported in this file for X147 |
| bounded outcome at its bounds; all-zero, all-one outcome; one arm all events (p07, p08) | pass (fits, refuses, or withholds the interval with `constant_arm_cell_plugin`) |
| zero, negative, NaN, all-zero weights (p22) | pass |
| extreme weight (p22) | X150-F2 |
| clusters of size one; one giant cluster (p22, p23) | fits; X150-F5 alarm |
| times, panels | not applicable (no time-to-event or panel input on this surface) |

## C4 Errors and refusals

| item | verdict |
| --- | --- |
| each documented refusal of the options (p17): linear with a rule; known score without a mechanism; `cv_evaluation` with RR; stratified folds; `n_folds=1`; repeats in sample; bootstrap under a declared rule; jackknife without clusters; continuous without `q_bounds`; RR on a continuous outcome; unknown reference level | pass: named `CleverlyError`, before any learner, `planned_fits` refuses the same way |
| invalid option values | X150-F1 |
| repeats under the default band | X150-F3 |
| composition fuzzer output | pending X145 |
| warnings fire once and only when their condition holds | pass on p08, p09, p17 (each warning tied to its condition, once); the R0, R1 and R2 workers (warnings unfiltered) left an empty stderr log on the default ATE |

## C5 Support-label honesty

| item | verdict |
| --- | --- |
| cross-fitted LR and CatBoost read `T02` supported; in-sample CatBoost reads experimental (B2) (p20) | pass |
| `T52` in sample under `scaled_var`; stacked, or with `step_bound` under a rule, experimental (p20, p21) | pass |
| `T53`/`T54` supported for the ATE; ATT under either option experimental, as the TR says (p20) | pass |
| `one_step`, `target_weights`, linear fluctuation read experimental (no row) (p20) | pass |
| `screen_treatment` reads `T02` supported | pass under the nuisance-learner policy (Eric 2026-11-29, B2): the screen is part of the treatment-mechanism estimator, which the library does not certify; the TR states the remainder when a confounder is dropped |
| summary text agrees with the label (p20) | pass |
| a label stays `supported` when the targeting misses its tolerance (p17 `max_iter=0`) | X150-F6 |
| `step_bound=` or `iterate="best"` under the default rule read `supported` (p17) | pass: `_option_support.py` states that under `stopping="relative"` they keep the fit's support, since the walk still stops only at a solved score |
| X145 automated label cross-check | pending X145 (X182 owns the cross-check) |

## C6 Scale

X145 harness on cleverly-tmle `7fec4e78`, 4 cloud cores, 16 GB, run in this thread with no other
load (`loaded: false` on every record). Data: the harness point law, binary outcome unless noted
(100 covariates expand to 355 design columns). Figures are warm medians of 3 fits; L0 is the
cheap learner, L1 CatBoost (500 iterations, depth 6). Route `point_tmle` with the options of
`probes/scale/x150_routes.py`; specs in `probes/scale/`. Thresholds from plan section 4: library
overhead (wall minus learner time) major above max(2 min, 0.5 x the R1 learner time), peak above
the input major above 8 designs or 3 GB at R0/R1.

| cell | learner | wall s | learner s | overhead s | peak above data | fits (planned) | verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R0 default ATE, 100k x 100 | L0 | 7.2 | 1.0 | 6.1 | 0.63 GB (2.2 designs) | 20 (20) | pass |
| R1 default ATE, 100k x 100 | L1 | 191.0 | 183.8 | 7.2 | 0.57 GB (2.0) | 20 (20) | pass: usable, overhead 4% of learner time |
| R2 default ATE, 100k x 300 | L1 | 456.6 | 436.0 | 20.6 | 2.36 GB (2.8) | 20 (20) | pass |
| R1 three arms ATE | L1 | 290.8 | 277.7 | 14.0 | 0.65 GB (2.3) | 20 (20) | pass |
| R1 continuous ATE, `q_bounds` from the law | L1 | 182.8 | 174.8 | 7.9 | 0.54 GB (1.9) | 20 (20) | pass |
| R1 thread limit 4 | L1 | 193.4 | 186.4 | 7.0 | 0.54 GB (1.9) | 20 (20) | pass: the same as the default (CatBoost keeps 4 threads) |
| R1 `n_jobs=4`, CatBoost 1 thread each | L1 | 183.5 | 179.4 | 3.6 | 2.98 GB (10.5), PSS | 20 (20) | major: [X150-F8](../../external-review/library-audit-2026-12-06/findings/X150-F8.md), 4% faster for five times the memory |
| R0 three arms ATE | L0 | 14.4 | 1.9 | 12.5 | 0.35 GB (1.2) | 20 (20) | pass |
| R0 `ey` (two arm means and their band) | L0 | 14.5 | 1.1 | 13.4 | 0.32 GB (1.1) | 20 (20) | pass |
| R0 ATT | L0 | 8.7 | 1.0 | 7.6 | 0.32 GB (1.1) | 20 (20) | pass |
| R0 risk ratio | L0 | 9.6 | 1.2 | 8.4 | 0.63 GB (2.2) | 20 (20) | pass |
| R0 continuous ATE, `q_bounds` from the law | L0 | 8.6 | 0.8 | 7.8 | 0.59 GB (2.1) | 20 (20) | pass |
| R0 bounded ATE | L0 | 8.5 | 0.9 | 7.6 | 0.30 GB (1.0) | 20 (20) | pass |
| R0 weak overlap | L0 | 8.8 | 1.1 | 7.7 | 0.63 GB (2.2) | 20 (20) | pass |
| R0 `outcome_by_arm` | L0 | 8.3 | 1.0 | 7.3 | 0.34 GB (1.2) | 30 (30) | pass |
| R0 `screen_treatment` | L0 | 12.7 | 1.0 | 11.7 | 0.35 GB (1.2) | 20 (20) | pass |
| R0 fold targeting | L0 | 9.5 | 1.1 | 8.3 | 0.64 GB (2.3) | 20 (20) | pass |
| R0 fold evaluation | L0 | 8.5 | 1.1 | 7.5 | 0.37 GB (1.3) | 20 (20) | pass |
| R0 one-step | L0 | 9.0 | 1.1 | 7.9 | 0.39 GB (1.4) | 20 (20) | pass |
| R0 in sample | L0 | 2.2 | 0.1 | 2.1 | 0.31 GB (1.1) | 2 (2) | pass |
| R0 `repeats=3` (`simultaneous=False`) | L0 | 23.9 | 3.2 | 20.7 | 0.31 GB (1.1) | 60 (60) | pass: overhead scales with the repeats |

Ladders (L0, default ATE): n = 10k, 30k, 100k, 300k gives overhead 0.4, 1.4, 6.4, 23.3 s and
peak above data 2.0 to 2.2 designs; the overhead exponent in n is 1.20 (1.18 between the two
largest rungs), which puts 1M x 100 near 100 s and about 6 GB above data, inside both thresholds.
p = 20, 100, 300 at n = 100k gives 1.3, 7.1, 23.7 s (exponent 1.08) and 1.0 to 2.0 designs.
`planned_fits` equals the counted learner fits on every cell (`planned_vs_counted` 1.0).

Evidence for the scaling row: [audit-evidence-X150.md](../X136/audit-evidence-X150.md).

## C7 API consistency

| item | verdict |
| --- | --- |
| no global state change: NumPy global RNG (seeded and unseeded), warning filters, thread pools (p20; findings review) | pass |
| `TMLE.fit` returns `TMLEResultSet`, the study returns `TMLEResult` | pass: documented in the `TMLEResultSet` docstring (X148-F1 covers its missing `save()`) |
| direct `TMLE(alpha=...)` is the submodel bound and `alpha_sig=` the level, while `Inference(alpha=...)` is the level | note: library-wide engine convention (LTMLE, sequential baselines document `alpha_sig=` too); the leaky error that results is part of X150-F1 |
| argument names and defaults against siblings (`random_state`, folds, learners, `keep_learners`) | pass |

## Tutorials

| notebook | verdict |
| --- | --- |
| `point-treatment-tmle` | pass: every cell reproduced its stored non-image output (276 s) |
| `cross-fitting` | pass: every cell reproduced its stored non-image output (98 s) |
| `twins-causal-inference` | pass: re-executed in full (93 min) for the X150-F7 note; every other output reproduced |

## Findings review

A fresh reviewer (Opus, medium) reran every repro and read this file: F1 to F5 confirmed, no
duplicate. Remediation: F1 wording (only `submodel_alpha` fails after the learners); F2 now
records that the auto bound saturates near an effective n of 15; F6 filed for the label of an
unsolved fit; the spy-fold, cluster-fold, frame-mutation, unseeded-RNG and auto-bound checks
recorded above. Closed since the review: C6 (X145 harness, table above), the one-step ladder
and fuzzer (X145), and the twins tutorial (pass).
