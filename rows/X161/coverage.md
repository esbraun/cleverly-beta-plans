# X161 coverage

Every item of the plan's common checklist (C1 to C7) and of T6 that falls in this row's surface
(learned and optimal rule values and contrasts, `interventions/learned.py`,
`interventions/_rule_learners.py`, `LearnedRuleSplit`, `LearnedRuleRecord`, `RegimeSet`,
`RegimeSupport`, `Rule`, and point deterministic and dynamic regimes), with its verdict: pass, a
finding id, pending, or not applicable with the reason. Pinned cleverly-tmle commit `7f92b9e2`.
Probes are in [probes/](probes/); promises are numbered in [promises.md](promises.md). The probe
law (`probes/base.py`, `synth`) has logistic outcome and treatment models with a blip of `W1`, so
the logistic learners with interactions are correctly specified.

## C1 Promise inventory

| item | verdict |
| --- | --- |
| promises listed with a check each | pass: [promises.md](promises.md), P1 to P28 |
| tutorial `treatment-rules` | pass: `scripts/execute_notebook.py --check` reproduces every stored output |
| support rows (T19, T24, T37-T47, T51, T57, T58) | pass: read against the labels in C5 |

## C2 Correctness against the promise

| item | verdict |
| --- | --- |
| known truth, Monte Carlo smoke (200 reps, n = 2,000, 10 folds): fold-evaluated and stacked plug-in value against the data-adaptive truth computed independently (each fold's model refitted by hand, evaluated on a 200,000-row truth draw); `OptimalRuleValue` with known g against Psi_d0; the contrast with `Static(1)` | pass (p08, `probes/out/p08_smoke.txt`): coverage 0.950, 0.950, 0.950 and 0.975 (MC SE 0.015); every bias inside 0.6 MC SE; SE/SD 0.99, 0.99, 0.99, 1.06. No alarm |
| rule-fold separation (exact; T6) | pass (p02): each stored fold rule equals the rule of the outcome model refitted by hand on that fold's training rows (0 disagreements on 1,000 rows x 5 folds); the realized rule is each row's own-fold column; flipping fold 0's validation outcomes leaves fold 0's rule unchanged on every row for `plug_in`, `blip`, `weighted_classification` and `ep` under both reports, and moves the other folds' rules (664 to 1,059 cells) |
| clustered folds move whole clusters | pass (p07b): 0 of 100 clusters split across folds |
| degenerate rules (T6): always-treat and never-treat | pass (p03): with a blip of +2 (-2) on the logit scale every fold rule treats everyone (no one); the learned value equals `Static(1)` (`Static(0)`) exactly and the contrast is 0 with SE 0, under both reports and for the plug-in and blip rules. The stacked contrast's correlated-MOVER interval is +-0.0017 rather than a point at SE 0 (asymmetric logit intervals at correlation 1); it contains 0, so no finding |
| always-treat value near E[Y(1)] (asymptotic) | pass (p03): 0.8437 with CI 0.8245 to 0.8612 against truth 0.8290 |
| exact tie | pass (p03): an outcome learner that ignores A gives blip 0 at every row; every fold rule assigns the lower arm code, and the value equals `Static(0)` exactly |
| oracle-nuisance identities and the TMLE vs one-step ladder | not applicable: X145's ladder is built for the arm-indexed point TMLE and has no learned-rule route. The exact identities this target has (fold rules, reduction to `Static` at a degenerate rule, engine and study identity) are checked above and in P8 |
| invariances (exact): column order, adjustment order, string arms, string index, `float32`, arm relabelling, covariate affine map | pass (p06, p06b): exact or within 1e-10 with converged learners (an unconverged lbfgs left a 9e-4 difference that vanishes at a tight tolerance) |
| invariance: row order | not applicable: a row permutation needs folds keyed to unit ids, and `SplitPlan` refuses a hand-built plan by design (no provenance) |
| path agreement: study API and engine; contrast; `save`/`load`; `summary()`; `to_frame()`; `n_jobs=4`; `keep_learners=True`; repeat with a fixed seed | pass (p06): all exact |
| path agreement: `max_memory_bytes` | not applicable: a point fit refuses `max_memory_bytes=` (documented, `methods.py`) |
| frozen-rule replay | X161-F5 (blocker): exact on the fit's own frame; a reordered frame replays silently with a wrong value, `supported` (p11) |
| nonzero witness for each vanishing term | pass: the degenerate-rule and tie cases (p03) and the fold-flip witness (p02) each make a mask or block matter; the library's unit witnesses (named in TR) cover the clever covariate, the fold weights and the stratum shares |

## C3 Input edge cases

| item | verdict |
| --- | --- |
| n below the fold count; tiny n | pass (p05, p05b): n = 4 refuses (`DataError`, at least 10); n = 12 with 5 folds leaves the score unsolved and reads experimental with that reason |
| 1% treated, near violations | pass (p05): fits with `PositivityWarning` |
| constant and duplicated covariates; p > n | pass (p05): `DataWarning`; p = 402 > n = 300 fits with a wide SE and `PositivityWarning` |
| NaN and inf in covariates and treatment | pass (p05): `DataError` naming the column |
| string, boolean, integer treatment labels | pass (p05, p06): identical to the numeric fit |
| categorical, `Int64`, `float32`, dotted and spaced column names, non-default index | pass (p05, p06) |
| polars, `pyarrow.Table`, Arrow-backed pandas | pass (p05): identical estimates |
| constant and all-zero outcome | pass (p05): `DataError` naming the missing class |
| continuous outcome without `q_bounds` under cross-fitting | pass (p05): refused, as documented (C1) |
| zero and negative weights | pass (p05): zero weights fit; a negative weight is a `DataError` |
| clusters of size one; one giant cluster | pass (p05): size one gives the row fit; a giant cluster reads experimental (`unequal_clusters`) |
| a non-0/1 intermediate (`intermediate=`) | X152-F2 (found by X152, root cause `data/causal_data.py:1057`): a learned-rule `intermediate=` with levels other than 0 and 1 is recoded by sorted level. Its fix comes from main through X152; no separate X161 fix |

## C4 Errors and refusals

| item | verdict |
| --- | --- |
| refusal table rows 1 to 10 | pass (p04, p04b): each refuses with `CapabilityError` or `DataError` before any learner (0 fits counted by a spy) and `planned_fits` raises the same |
| `LearnedRule` declaration refusals; EP modifier, domain and optimal-modifier refusals; one fold; in-sample with repeats; empty or clashing comparators | pass (p04) |
| `Rule` declarations and bad returns (levels, NaN, length, probabilities) | pass (p07): each names the levels or the length. A rule reading a column that is not a covariate raises the user's own `KeyError`, which is the callable's error (the frame holds only covariates) |
| refusal text of the bootstrap row | X161-F4 (minor) |
| X145 fuzzer output for this surface | pass ([probes/fuzz_rules.py](probes/fuzz_rules.py): the fuzzer's `run_case` restricted to the learned-rule estimands, n = 600, at `7f92b9e2`; 519 records over point-bin-bin, bin-cont, multi-bin, cluster, weights and missing-y): no crash; 31 TMLE fits (every option set but repeated splits on clusters); 485 refusals, all `CapabilityError` with a `Refusal` reason (api_redirection 258, implementation_gap 130, invalid_declaration 48, different_estimand 43, inference_gap 6), the 11 non-TMLE methods refusing every learned-rule composition; missing outcomes refused at identify with its remedy. The one 'available but refused' line is the continuous outcome's `q_bounds` refusal, shared by every cross-fitted point fit (not this surface). The contrasts refused at identify only because the fuzzer passes `against=0` (a harness spelling; p04 and p06 fit them). In-process runs log no learner calls, so refusal-before-work rests on p01 (0 fits on every refusal row) |
| warnings fire once and only when their condition holds | pass (p01, p05): `InSampleLearnerWarning` only for an adaptive in-sample learner; no warning on the default supported fits |

## C5 Support-label honesty

| item | verdict |
| --- | --- |
| each composition's label against its support row and the TR | pass (p01, p01b): 37 compositions, every label matches the TR and its row (T24, T42.rows, T42.weighted, T43, T39.blip, T39.weighted_classification, T51, T46, T51.optimal, T57.known_regimes, T44.fold_evaluated, T44.stacked, T38.split_mean, T37.weighted, T37.fold_targeted, T37.clustered, T41.binary, T47) and every other case reads experimental |
| UG against the labels | X161-F2 (minor, docs): three arms, the declared EP curve, and the optimal compositions |
| T57 optimal compositions and T58 comparators | pass (p12): T57.strata, T57.in_sample, T57.intermediate, T57.weighted; T58.stochastic, T58.natural_course and T58.combined under both reports, with the combined fit equal to the single-comparator fit exactly |
| point regimes | pass (p07b): in sample reads T19; cross-fitted reads experimental, as the matrix's in-sample study implies |
| below 40 clusters | pass (p01): 30 clusters reads experimental (`T37.few_cluster`) |
| summary text agrees with the label | pass (p00, p03b): the summary states the target; labels are in `to_frame()` |

## C6 Scale

| item | verdict |
| --- | --- |
| R0 overhead (L0, 100k x 100), plug-in rule, both reports, contrast | pass: 7.1 to 7.3 s ([scale/R0-table.md](scale/R0-table.md)) |
| R0 rule learners | pass: blip 23.5 s, weighted classification 23.0 s, EP 100.5 s of overhead (620 fits) |
| n exponent (10k to 300k) and p exponent (20 to 300), plug-in | pass: overhead slopes 1.03 (largest rung; 1.15 overall) and 0.99 |
| peak memory | X161-F1 (major): about 3 designs above the input against the ATE's 1 (one extra per arm), extrapolating to 8.2 to 8.4 GB at 1M x 100 at two arms; same with a study intermediate at one level (p13). At R1 (CatBoost) 4.05 designs (plug-in) and 4.14 (in-sample) against the ATE's 2.0 (X150-F8), about 11.5 GB at 1M x 100 |
| `planned_fits` against counted fits | pass: equal on every cell (20, 2, 130, 620) |
| predicted rows | recorded, not judged: the plug-in rule predicts every fold's model at every row and arm (24n rows against the ATE's 4n), cheap at L0; at R1 the plug-in fit's 6.5 s overhead against 1.8 s in sample includes them, under 5% of the wall time |
| R1 (CatBoost) wall time and usability class, plug-in and in-sample | pass, usable ([scale/R1-table-a.md](scale/R1-table-a.md)): plug-in 130.8 s (124.3 s learner, 6.5 s overhead), in-sample 15.9 s; `planned_fits` equals counted fits (20, 2) |
| R1 threads cells | pass: `thread_limit=4` 138.1 s, 1.72 GB, no change in memory (4.02 designs) |
| R1 `n_jobs=4` | X161-F1 (major) with X150-F8: 4.61 GB peak, 14.93 designs above the input (the ATE: 10.5 in X150-F8), over the 8-design and 3 GB lines at R1 itself, for 139.1 s against 130.8 s with one job |
| R1 rule learners (blip, EP) | pass, usable ([scale/R1-table-b.md](scale/R1-table-b.md)): blip 812.0 s (789.0 s learner, 23.0 s overhead, 1.46 GB peak, 1.26 designs above the input); EP rule 3138.4 s warm, 3220 s cold (3054.6 s learner, 83.8 s overhead, 1.56 GB, 1.00 designs), under the 1 h line but close to it, all learner time; `planned_fits` equals counted fits (130, 620) |
| X136 evidence | [rows/X136/audit-evidence-X161.md](../X136/audit-evidence-X161.md) |

## C7 API consistency

| item | verdict |
| --- | --- |
| global state: NumPy global RNG, warning filters, thread pools, rcParams | pass (p10) |
| result surface: `covariance`, `ratio`, `plot`, `assess`, `summary`, `to_frame` | pass (p10); `contrast()` takes a sequence of names (X148's surface) |
| argument names against siblings (`random_state`, folds, `ModelSpec`, `keep_learners`) | pass: the learned-rule estimands take the shared `TMLEMethod`; `LearnedRule` keywords (`loss`, `learner`, `modifiers`, `sieve`) match the EP and `Modifiers` vocabulary |

## T6

| item | verdict |
| --- | --- |
| rule learned on folds separate from those that evaluate it (exact, read the fold record) | pass (C2, p02) |
| always-treat value estimates the treated mean; never- and always-firing rules give the documented answer | pass (C2, p03) |

## Findings review

[findings-review-1.md](findings-review-1.md): F1-F4 confirmed; required items applied; F5 filed.
