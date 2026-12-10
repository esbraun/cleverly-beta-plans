# X168 coverage (plan sections 2 and 3)

Pinned cleverly-tmle `main` 7fec4e78. Verdicts: **pass**, a finding id, **n/a** with the reason, or
**pending** with what it waits on. Probes are in `probes/`; each prints its own evidence.
Exact checks hold to numerical tolerance; asymptotic ones use the plan's smoke alarm rule.

## C1 Promise inventory

| item | verdict |
| --- | --- |
| inventory of the surface's promises | pass: [promises.md](promises.md) |
| support rows and implementation-matrix lines read | pass: G14 to G18 and the hazard rows (`_support_rows.py:5205` on); X182 owns the automated cross-check |
| tutorial `longitudinal-survival.ipynb` | pass: slow tier `pytest tests/unit/test_documentation_runtime.py -k longitudinal_survival -m slow` passed (47 s); the numbers in cells 19, 22, 25 and 31 match the stored outputs and every stated interval contains its stated truth |

## C2 Correctness against the promise

| item | verdict |
| --- | --- |
| known truth on the shipped laws | pass: p01 (non-unit grid, both routes, z within 2.5), p05 (two causes, every z within 0.9) |
| exact identities with oracle-grade nuisances | pass: p09, saturated cell-mean learners in sample make every route the nonparametric g-formula. Iterated mean and hazard one step equal the hand stratified Kaplan-Meier and Aalen-Johansen estimates to 1e-14, for one cause, two causes and `eliminate=["death"]`. p12: hazard equals iterated mean to 1e-9 with a covariate after baseline (held treatment), a treatment at three nodes (iterative and one step), three nodes with a covariate after baseline, and two causes. p13: pooled cause hazards and pooled censoring equal node-wise fits exactly; p13b: a main-terms pooled fit moves the estimate (the option is live). p16: a shift policy on a 6-level dose equals the hand plug-in to 2e-7 (solver tolerance) |
| TMLE against one-step ladder | pending: X145's harness and its statistical review |
| RMST, RMTL, ratios agree with the curve | pass: p01, p05, p10 (exact by integration of the reported curve, non-unit grid, stored equals derived; RMST + sum of RMTL = tau) |
| invariances: row order (in sample), non-default index, dtypes, labels, dotted names | pass: p02, p18 (bit-identical) |
| invariances: reference swap | pass: p20 (estimates sum to 0.0, intervals mirror exactly) |
| invariances: row order under cross-fitting | not run as exact: needs folds keyed to unit ids through a fold plan (X146's surface); default folds move the estimate by 1e-3, as expected (p06, report only) |
| invariances: backends | pass: p18 (polars, `pyarrow.Table`, Arrow-backed pandas give bit-identical estimates and return the input backend) |
| path agreement: `random_state`, `n_jobs`, `keep_learners`, save/load, `to_frame` against `curve` | pass: p06 (exact) |
| path agreement: `max_memory_bytes` | pass for the documented behaviour: LTMLE has no chunked path; a budget under the prediction refuses before fitting with the prediction stated (p06). Guard accuracy against measured peak is C6 |
| known mechanisms never replaced by a learner | pass: p13 (declared treatment and retention probabilities: estimate identical under two learners; a partial declaration lets the learner fill the rest) |
| weights | pass: p08, p17 (weights of one and of two equal unweighted exactly; integer weights equal duplicated rows to 1e-15 with saturated learners) |
| replicates | pass: p17b (library JK1 SE within 2% of a hand refit jackknife); the IC SE differs from JK1 by sampling noise of 20 replicates |
| clusters | pass: p08 (singletons equal the unclustered SE; one cluster refused) |
| nonzero witness for terms that vanish at the truth | pass: p13b (pooling), p09 with `eliminate=` (the prevented cause's ordering within a node changes the hand answer, and the fit matches the documented order) |
| drift-corrected survival TMLE (`drift.py`): correctness witness | pass: check 5 of `tests/unit/test_survival_drtmle.py:485-553` (second-order drift identity, a level-set-breaking nonzero witness, five deliberate mutations each turning it first order) rerun at 7fec4e78, 11 passed with the exact-law and guard tests; plus p08 refusals and p20's `DriftRecord` (every reduction fitted, scores below threshold, converged with a right and a wrong event learner) |
| drift-corrected survival TMLE: repeated-sampling behaviour | n/a here, owned by the registered `survival-dr-tmle` study (G51), which covers declared mechanisms with the hazard model wrong (`docs/technical-reference/index.md:54`); this row's smoke (correct mechanisms) cannot tell the correction from a no-op, and a new witness would be a declared study (plan section 6) |
| Monte Carlo smoke | pass: p11, 200 replicates each at n 1,000 and 2,000 over 10 configurations (iterated mean, hazard one step, one and two causes, and `DRTMLEMethod`, all cross-fitted with logistic and linear learners): no alarm. Table: [probes/p11_results.md](probes/p11_results.md) |

## C3 Input edge cases

| item | verdict |
| --- | --- |
| n below the fold count, few treated in a fold | pass: p15 (n 12 with 10 folds fits with `SparseInfluenceWarning`; 3 treated warns `PositivityWarning`); n 3 refused (p02) |
| 1% treated, perfect separation | 1% treated (28 units): fits, `supported`, only `SparseInfluenceWarning`, fitted probabilities above the 0.01 bound (p20): pass. Perfect separation: X163-F4 (also seen) |
| constant, duplicated, collinear covariates; p > n | pass: p02, p18 |
| NaN, `pd.NA`, inf in covariates, treatment, time, event | pass: p02 (each refused, column named) |
| string covariate | X163-F1 |
| 1,000-level category; pandas categorical | X163-F1 (also seen): p18 fits, but a categorical of numeric-string labels is read as numbers (an ordinal reading) where the point family one-hot encodes |
| object, bool, string, nullable treatment labels | pass: p02, p18 |
| polars, Arrow, `pyarrow.Table` | pass: p18 |
| non-string and dotted column names | pass: p02 |
| ties, zero and negative times, no events, no events in an arm | pass: p02 (zero and negative refused; no events refused naming the cause; an arm with no event gives the documented risk 0 with no interval; the contrast also loses its interval, as `longitudinal-tmle.md:1171` states; the user-guide row omits it: X168-F3) |
| censoring between grid times, before the first grid time, after the last | pass: p02 (refused, refused, accepted) |
| weights zero, negative, extreme | pass: p08 (negative refused; concentrated weights warn with the effective size) |
| clusters of one and a single cluster | pass: p08 |
| bounded outcome at its bounds, panel ids | n/a: the event indicator is the outcome; `TimeToEvent` has one row per unit |

## C4 Errors and refusals

| item | verdict |
| --- | --- |
| hazard and isotonic refusals H4 to H14, H28, H29 | pass (p14): each refuses before fitting with the documented type, and `planned_fits` raises the same type. H13 on the study route: X168-F1 |
| `eliminate=`, `DRTMLEMethod` scope refusals (competing causes, three arms, restricted means) | pass: p08 |
| input refusals | pass: p02 |
| composition fuzzer output for this surface | pending: X145 |
| warning counts on the reference workload | pass: zero warnings on CatBoost fits, iterated mean and hazard, cross-fitted and in sample (p21; n 5,000, 8 intervals, 22 covariates) |

## C5 Support-label honesty

| item | verdict |
| --- | --- |
| labels follow the rows on the probed fits | pass: in-sample and cross-fitted, iterated mean and hazard, one and two causes (p01, p02, p05, p11). Note: the documented default (cross-fitted, four grid times) reads experimental because G17 registers five nodes; an in-sample fit with administrative censoring only reads experimental ("differing on missing") while the censored fit reads `supported`. Both under-claim, so neither is a finding |
| label under a positivity failure | X163-F4 (iterated mean), X168-F4 (hazard) |
| X145's automated cross-check | pending: X145 and X182 |
| B2 path with CatBoost | pass: in-sample CatBoost fits read `experimental` and the summary says so (p21); cross-fitted ones also read `experimental` here, an under-claim from the node count (G17 registers five nodes) |

## C6 Scale

L0 ladders and pooled cells done in-thread; CatBoost cells (R1, R2, threads, default) by a runner
([scale/R1-results.md](scale/R1-results.md)). Tables: [scale/L0-results.md](scale/L0-results.md); evidence for X137:
[audit-evidence-X168.md](../X137/audit-evidence-X168.md).

| item | verdict |
| --- | --- |
| R0 at 20 intervals, iterated mean and hazard one step | done: overhead 171.6 s and 169.9 s with L0; peak above data 13.0 and 14.5 designs: X168-F5 |
| n and p ladders | overhead exponent in n 1.20 and 1.12, in p 0.89 and 0.29 (under 1.3 and 1.5); memory: X168-F5 (about 8.5 and 11.4 GB above data extrapolated at 1M x 100) |
| pooled hazard stacks | 7.08 GiB (iterated mean) and 9.80 GiB (hazard) at R0, over 3 GB: X168-F5 |
| `planned_fits` against counted calls | pass: equal on every cell (1,200, 400, 1,020, 30) |
| memory guard's prediction against measured peak | node-wise 1.03 and 0.52 of the prediction; pooled 5.1 and 3.2, the prediction ignores pooling: X168-F6 |
| overhead against max(2 min, half the R1 learner time) | pass: R0 overhead 171.6 s (iterated mean) and 169.9 s (hazard) against 1,767 s and 818 s (R1 learner time 3,533 s and 1,635 s). CatBoost cells' own overhead: R1 136 s and 138 s, R2 911 s and 286 s |
| default configuration's R1 wall-time class (4 cores) | iterated mean (the default model) slow: 61 min at R1, 2.9 h at R2 (p 300); hazard usable at R1 (30 min), slow at R2 (1.3 h). None unusable, so no `time` finding |
| R1, R2 memory | R1 1.46 and 1.88 GB peak RSS, R2 2.37 and 2.87 GB: under 3 GB. Design copies over 8 (17.6 at R1 hazard) are X168-F5 |
| threads | `thread_limit(4)` 3,600 s, the same as the default; `n_jobs=4` with single-threaded CatBoost 3,922 s and 2.72 GB, no gain over serial. Information for X136 ([evidence](../X136/audit-evidence-X168.md)) |
| default learners | timed out at 5 h with no fit finished; recorded, not judged (X138's: [evidence](../X138/audit-evidence-X168.md)) |
| two causes at scale | n/a: the harness family has one cause; two causes are checked exactly at small n (p05, p09, p12) |
| `SurvivalDRTMLE` at R0 and ladders | overhead passes: 316.6 s at R0 against about 818 s (hazard one step's R1 learner time for the same 400 fits), n exponent 0.99, p 0.31. Memory: 20.4 designs above data at R0, about 15 GB extrapolated at 1M x 100, unguarded: X168-F7. `planned_fits` equals counted fits (400) |

## C7 API consistency

| item | verdict |
| --- | --- |
| argument names across siblings | pass with note: `TimeToEvent(baseline=)` against `PointTreatment(adjustment=)` is the documented longitudinal vocabulary |
| result surface (`curve`, `to_frame`, `summary`, `ratio`, `rmst`, `rmtl`, `incidence_total`) | pass: p05, p06, p10 |
| refusal text names the user's keywords | X168-F1 |
| global state (NumPy RNG, warning filters, matplotlib rcParams and open figures) | pass: p15, p20 (`plotting.curve` and `overlap(censoring=True)` on a survival fit return a figure, leave rcParams unchanged and no stray figure; drawing correctness is X180's and X181's) |
| dataset argument validation | X168-F2; fixed with X183 in cleverly-tmle #1116 |

## T9 Survival

| item | verdict |
| --- | --- |
| curves in [0, 1], start at zero | pass: every probed curve |
| monotone where promised (hazard one step) | pass: p19 (0 of 60 curves dip on a law with near-zero hazard at two nodes; the iterated-mean curves did not dip either, so this law is no witness for `isotonic=True`, which the registered isotonic-binding study covers) |
| cause-specific risks sum to at most one | pass: p05 (`incidence_total` `excess` 0) |
| RMST, RMTL, ratios agree with the curve | pass (C2 row) |
| ties, administrative censoring at the horizon, no events in an arm | pass: p02; the user-guide row on the contrast beside an arm with no event: X168-F3 |
| late entry | n/a: no page promises delayed or left-truncated entry on the discrete-time surface |
| declared grid times and interpolation | pass: an event between grid times counts at the next grid time (p02) |
| tens of thousands of distinct event times | n/a here: binned onto the grid; X170 owns continuous time |
