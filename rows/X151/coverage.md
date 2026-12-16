# X151 coverage

Verdict per checklist item of plan sections 2 (C1 to C7) and 3 (T1), for the X151 surface:
`cleverly.CaseControl`, `cleverly.ReplicateDesign` (and `cleverly.data.ReplicateDesign`),
`cleverly.WeightingWarning`, `cleverly.data.WeightSpec`; modules `estimators/two_phase.py`,
`data/weighting.py`, `data/_weight_summary.py`, `data/replicates.py`; and the point routes they
serve: observation weights, clusters and the few-cluster floors, two-phase samples (declared and
fitted sampling probability), case-control samples (design I, `prevalence_se`), replicate-weight
designs (BRR, Fay, JK1, JKn, bootstrap, linearized and refit). Pinned cleverly-tmle main
`7fec4e78`. Environment: cloud, 4 cores, Python 3.13 (`cleverly[dev]` plus CatBoost, psutil).
Probe outputs are in [probes/out/](probes/out/), rerun on a clean `7fec4e78` worktree on
2026-12-07. Promises are numbered K, W, P, Q, R in [promises.md](promises.md).

## C1 Promise inventory

| item | verdict |
| --- | --- |
| Promise list | pass: [promises.md](promises.md), each promise with its check (K1 to K4, W1 to W5, P1 to P6, Q1 to Q4, R1 to R6) |
| `sampling-weights` tutorial | pass: every cell reproduces its stored non-image output (re-executed 2026-12-06); text matches the outputs |
| `survey-nonresponse` tutorial | pass: same |
| Support rows `T06`, `T09` to `T11`, `T59`, `T-two-phase-tmle`, `T-case-control`, the cluster floors in `_inference_status.py` | read; checked in C5 |

## C2 Correctness against the promise

| item | verdict |
| --- | --- |
| Weights: all one equal no weights; psi and SE invariant to `w -> c w` (W1) | pass, exact (p03 a, b: 0.0 and 1e-16) |
| Weights: integer weights equal duplicated rows (psi); count-like warning (W2) | pass (p03 c): psi exact; SE ratio 1.53 against the warning's "roughly 1.42" |
| Weights: zero weights drop rows (W3) | pass (p03 d): psi exact, SE 8e-5 relative |
| Weights: SE is Var_n(IC)/n of the weighted curve (W4) | pass, exact (p03 e) |
| Weights: concentrated warning and Kish n (W5) | pass (p03 f) at Kish n 20; Kish n below 3 crashes: X150-F2 (X147-F6 row 2), not refiled |
| Clusters: in-sample psi unchanged by `cluster=` (K3) | pass, exact (p06: 0.0) |
| Clusters: variance at unequal sizes, dominant cluster (K1, K4) | [X151-F1](../../external-review/library-audit-2026-12-06/findings/X151-F1.md) (blocker, declared study S1) |
| Clusters: small-n and 40-cluster conservatism | [X151-F3](../../external-review/library-audit-2026-12-06/findings/X151-F3.md) (minor); [X151-F6](../../external-review/library-audit-2026-12-06/findings/X151-F6.md) (blocker since findings review 1: `ct_equal40` EY0 covers 0.925 (0.914, 0.936) on a wide SE) |
| Clusters: clustered ATT; row-sparse arm | [X151-F4](../../external-review/library-audit-2026-12-06/findings/X151-F4.md) (major), [X151-F5](../../external-review/library-audit-2026-12-06/findings/X151-F5.md) (blocker) |
| Two-phase: curve nonzero off phase two; SE^2 = Var_n(IC)/n (P2) | pass, exact (p04): every off-phase-two row nonzero; SE^2 equals Var_n(IC)/n to print precision, declared and fitted, in sample and cross-fitted |
| Two-phase: `extra["two_phase"]` keys (P3) | pass (p04): counts, route, bounds, bound share, tilt steps and scores, basis, R^2, first pass |
| Case-control design I variance n_y/(n_y-1) (Q2) | pass, exact (p04 plus `two_phase.py:1905-1948`): the stored curve is centred per outcome stratum and carries `s_y = sqrt(n_y/(n_y-1)) sqrt((n-1)/n)`, so Var_n/n of the stored curve is the design-I variance; p04's hand column applies `s_y` a second time, hence its 5.6e-4 relative gap |
| Case-control `prevalence_se` adds sigma^2 a0^2 (Q3) | pass, first order (p05): added variance 1.08e-8 against a refit derivative's 0.82e-8 |
| Replicates: BRR hand computation, JK1 equals PSU cluster variance (R1) | pass, exact to 2e-15, in sample and cross-fitted (p02) |
| Replicates: "the point estimate is unchanged" (R2) | in sample pass, exact (p02); cross-fitted with `strata=` the split changes (10 folds to 2): [X151-F9](../../external-review/library-audit-2026-12-06/findings/X151-F9.md) (docs) |
| Replicates: t reference on the design df (R3) | pass (p02: 16 for BRR at 16 strata, 31 for JK1 at 32 PSUs) |
| Replicates: type-structure check | [X151-F2](../../external-review/library-audit-2026-12-06/findings/X151-F2.md) (blocker, fixed in cleverly-tmle #1012; p08 and p09 still show it at `7fec4e78`) |
| Invariances: cluster id spelling (string, categorical, float, dotted name) | pass, exact (p08: identical psi and SE) |
| Invariances: row order, column order, index, dtypes | not run on this surface: ingestion is X147's |
| Known-truth ATE, ATT, ATC under case-control and two-phase (Monte Carlo smoke, k = 3) | pass (p11, 10 seeds of 20,000): mean z between -0.02 and +0.29, no \|z\| above 1.96; no alarm |
| TMLE against one-step ladder | not applicable here: X145's ladder is per estimator (X150); the design curves are checked exactly above |
| Path agreement: in sample against cross-fitted, declared against fitted pi | pass (p01, p04): numbers move only by the split; labels as T1 below |
| Path agreement: `n_jobs` 1 against 4 | pass, bit-identical: two-phase declared and fitted, JK1 refit and linearized (findings review 1) |
| Path agreement: `keep_learners=True` | [X151-F11](../../external-review/library-audit-2026-12-06/findings/X151-F11.md) (major): two-phase and case-control raise `KeepingError`; every JK1 refit fails and the interval is withheld. The earlier "no parallel or chunked path" reasoning missed that the design code fits copies of the estimator |
| Path agreement: `max_memory_bytes=` | refused on every point `TMLE`, not specific to these designs: for X150; `save()`/`load()` is X148 |
| Nonzero witness | pass: two-phase curve nonzero off phase two (p04); case-control within-stratum centring is visible (stored stratum means 2e-16, p05); `prevalence_se` moves the SE (p04, p05); a raising `sampling_learner` (p01) witnesses that no learner replaces a declared design |

## C3 Input edge cases

All from p08 unless noted.

| item | verdict |
| --- | --- |
| Weights NaN, `pd.NA`, inf, negative, all zero | pass: `DataError` naming the column |
| Weights integer, boolean, 1e-300, 1e300 | pass: identical fit (scale invariance) |
| Weights stored as text | [X151-F7](../../external-review/library-audit-2026-12-06/findings/X151-F7.md): numeric text cast silently; `"1,200"` raw `ValueError` (p12, p13, p15) |
| Weights concentrated to Kish n below 3 | X150-F2 / X147-F6 (raw `g_bounds='auto'` error) |
| Two-phase with non-constant user `weights=` | [X151-F12](../../external-review/library-audit-2026-12-06/findings/X151-F12.md) (blocker pending X182): reads `supported` on `T-two-phase-tmle` with no weighted arm; no wrong number in a 150-replicate smoke |
| Two-phase: declared pi below `sampling_bounds`; declared pi = 1 outside `certain=` | [X151-F13](../../external-review/library-audit-2026-12-06/findings/X151-F13.md) (minor): clipped silently; the pi = 1 refusal speaks of a fitted probability |
| Clusters: one cluster | pass: `DataError` "identifies a single cluster" |
| Clusters: two clusters (boolean id) | pass: no interval, `CapabilityError` on `.std_error` as documented (K2) |
| Clusters: all singletons | fits; label `experimental` in sample (see C5 note on in-sample clusters at 40 or more) |
| Clusters: zero-weight clusters | pass (p06): counted out of the df (J = 10 plus 3 zero-weight reads df 8) |
| Two-phase: C all 1; C boolean; no phase-two rows; C holding 2 | pass: fits equal the plain fit; boolean fits; `DataError` for the other two |
| Two-phase: pi 0, above 1, NaN; phase-one column missing on a row | pass: `DataError` naming the column |
| Two-phase: pi stored as text | X151-F7 (cast silently, p15) |
| Case-control: prevalence 0, 1, NaN; negative `prevalence_se`; all cases | pass: named refusal at `CaseControl()` or `DataError` |
| Case-control: boolean outcome | pass: fits |
| Case-control: yes/no text outcome | raw `ValueError` at `utils/frames.py:183`: duplicate of X147-F6 ("also seen in X151" added) |
| Case-control: one control | raw `ValueError: g_bounds='auto' needs at least 3 observations` (`utils/bounds.py:148`): X147-F6 row 2 / X150-F2 ("also seen" added) |
| Replicates: a zero, negative or NaN column; Fay without `rho` | pass: `CapabilityError` naming the column or argument |
| Replicates: columns of another type | X151-F2 (fixed) |
| p > n, 1,000-level categorical, polars and Arrow input | not specific to these designs: X147 |

## C4 Errors and refusals

| item | verdict |
| --- | --- |
| Refusals before any learner fit, and `planned_fits` raises the same (p10) | pass for two-phase plus replicates, case-control plus replicates (refused as a tilt, since `weights=` is declared), case-control plus cluster, replicates plus `n_bootstrap`, replicates plus `cv_evaluation`, replicate refit plus cross-fitting, in-sample cluster jackknife: 0 fits before each refusal, plan and estimate agree |
| ATT under case-control and two-phase | pass: admitted as documented, and unbiased (p11) |
| Case-control plus `cluster=` refusal text | [X151-F10](../../external-review/library-audit-2026-12-06/findings/X151-F10.md): says "Two-phase sampling", names `C` and `V`, not the fix |
| A classifier as `phase_one_learner` | [X151-F8](../../external-review/library-audit-2026-12-06/findings/X151-F8.md): raw scikit-learn `ValueError` after the outcome and treatment fits; `planned_fits` plans it (p13) |
| Composition fuzzer, `point-cluster`, `point-weights`, `point-case-control` (1,848 attempts; [out/fuzz.md](probes/out/fuzz.md)) | read: 21 crashes are C-TMLE's `selection_estimand` on rr, or, mean1 (X147-F2); 16 "refused although available" under case-control (DR-TMLE, C-TMLE, adaptive IPTW: `ESTIMATOR_REFUSAL`) appended to X147-F8; the Riesz dictionary-width refusals and their `planned_fits` disagreement on `point-cluster` belong to the Riesz row; one timeout (C-TMLE bootstrap, weights) is C-TMLE's cost |
| Fuzzer cases for two-phase and replicate designs | gap: the X145 fuzzer has no two-phase or replicate case; covered by hand in p08 and p10 only |
| Promised warnings fire once and only when their condition holds | pass (p03): count-like and concentrated `WeightingWarning` fire on their conditions, not on all-one or scaled weights |

## C5 Support-label honesty

| item | verdict |
| --- | --- |
| X145 support cross-check with the X151 fuzz run ([out/crosscheck-excerpt.md](probes/out/crosscheck-excerpt.md)) | pass: no fit reads `supported` without a row; the 8 in-sample weights and case-control fits whose classification matched `T06` and `T-case-control.design-i` but read `experimental` are the B2 in-sample adaptive rule (the instrumented L0 wrapper carries no family marker); the same fits with plain logistic learners read `supported` (p01, p04) |
| Two-phase: in sample supported, cross-fitted experimental (P4) | pass (p01, p04), declared and fitted pi |
| Case-control: exact prevalence supported in sample, `prevalence_se` above 0 experimental (Q4) | pass (p04) |
| Replicates: T59 rows (R4) | pass (p02, p09): continuous outcome in sample BRR `supported`; binary `experimental` "differing on outcome"; JK1 `experimental` |
| Few-cluster floors (K2): J = 2 no interval; 3 and 4 `few_cluster_plugin`; 9, 10, 39 `supported` on t(J-2) | pass (p06, p07), in sample and cross-fitted |
| Labels under a dominant cluster, an ATT, a sparse arm, user weights on two-phase | X151-F1, X151-F4, X151-F5, X151-F12 |
| In-sample clustered fit at 40 or more clusters | information, not filed: reads `experimental` ("no registered study ... differing on dependence") while 39 clusters read `supported` (`T11.in_sample`), because no in-sample row covers clusters at the normal reference (T09, T10 are stacked); honest but not monotone in J. Same for an in-sample clustered fit with non-constant weights. For X182 (support rows) to judge |
| Summary text against the label | pass (p07): reason and limits name the row and its cluster-size limit |

## C6 Scale

X145 harness cells, route [probes/sampling_route.py](probes/sampling_route.py), L0, n = 100,000,
p = 100; evidence in [`external-review/library-audit-2026-12-06/evidence/X136/audit-evidence-X151.md`](../../external-review/library-audit-2026-12-06/evidence/X136/audit-evidence-X151.md).

| item | verdict |
| --- | --- |
| R0 wall time and library overhead, all seven designs | pass: 2.3 to 13.3 s wall, overhead 2.2 to 11.6 s |
| Peak memory | pass: within 0.7 GB (2.5 designs) of baseline at R0; 1.8 GB above baseline at n = 300k |
| `planned_fits` against counted fits | pass: exact on weights, cluster, case-control, replicates; two-phase an upper bound (`exact=False`) that holds (60 of 70, 70 of 80) |
| n and p exponents (cluster, JK1, two-phase fitted, weights) | pass: n slopes 1.15 to 1.25, p slopes 0.98 to 1.10 (largest rungs up to 1.37), under 1.3 and 1.5; the 100k and 300k rungs of weights and two-phase ran LOADED, so they are upper bounds and wait for a retime on a quiet machine |
| Replicate variance at R0 (R5, roster focus) | pass: linearized BRR 2.3 s (2 folds, X151-F9), JK1 7.0 s, no refit; refit route (JK1, 100 PSUs, in sample, GLM) 122.9 s, peak RSS 1.05 GB, `planned_fits` at most 303 (findings review 1) |
| R1 (CatBoost) | not run: the design overhead is a few seconds against CatBoost's learner time; X136 holds the point route's R1 |

## C7 API consistency

| item | verdict |
| --- | --- |
| Global RNG, warning filters, rcParams after fit, `summary()`, `to_frame()`, `plot()` on all five designs (p10) | pass for RNG, filters, rcParams; `plot()` leaves its figure registered with pyplot on every design: routed to X181 (point plots), not filed here |
| Argument names across siblings | pass: `sampling_learner`, `phase_one_learner`, `sampling_bounds` follow the `*_learner` and `*_bounds` pattern |
| Reading one column the same way in every role | [X151-F7](../../external-review/library-audit-2026-12-06/findings/X151-F7.md): a text column is cast to float as weights, sampling probability or outcome, and one-hot encoded as a covariate |
| Error text names the user's columns | pass on this surface (p08), except X151-F7's raw `"1,200"` and the X147-F6 rows |

## T1 Point-treatment targets under sampling designs

| item | verdict |
| --- | --- |
| Declared sampling never replaced by a learned one (exact: perturb the learner) | pass (p01): two-phase with `sampling_probability=`, a logistic, a prior-only dummy and a learner that raises on fit give identical psi and SE, in sample and cross-fitted; case-control never fits a sampling learner |
| Weights, clusters, replicates change the variance as documented (hand computation) | pass: weights (p03 e), case-control (p04), two-phase (p04), BRR and JK1 (p02); cluster variance at unequal mass: X151-F1 |
| Few-cluster floors per estimand | pass (p06, p07) for the ATE; per-estimand arm counts are part of the X151-F1 fix (plan rev 5) |
| Cross-fitting with clusters: folds keep clusters whole; with replicate `strata=` folds balanced within strata | pass (p06; `psu_balanced_folds` at `learners/crossfit.py:1378`); the fold count falls to the smallest stratum's PSU count with no notice: X151-F9 |
| Ratio intervals on the log scale; bounded outcomes in range | not specific to the designs: X150 |
| ATT and ATC under case-control and two-phase | pass (p11) |
| Clustered ATT | X151-F4 |

## Tutorial run

`sampling-weights` and `survey-nonresponse`: pass (every cell reproduces its stored non-image
output, 2026-12-06).

## Open

- C4: X145's fuzzer has no two-phase or replicate case; this row's hand probes (p08, p10) stand
  in for it.
- C6: retime the 100k and 300k rungs of weights and two-phase on a quiet machine.
- C5: the in-sample clustered label at 40 or more clusters, for X182.
