# X164 coverage

Pinned cleverly-tmle commit `7f92b9e2`. Verdicts: pass, a finding id, an alarm (plan C2: not a
finding until a declared study confirms it), pending (with what it waits on), or n/a with the
reason. Probes are in `probes/`; each runs from the cleverly-tmle clone in the cloud venv
(`cleverly[dev]` plus CatBoost, Python 3.13) as `python <plans>/rows/X164/probes/pNN_*.py`, with
`OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=1` for the pooled smokes. k = 3 SE for
asymptotic checks unless stated. Laws: the shipped `make_longitudinal*` datasets and the five-node
repeated-outcome law `probes/_law5.py` (truth by 4M-draw g-formula simulation).

Findings review 1 ([findings-review-1.md](findings-review-1.md)) confirmed F1 and F2, added F3, and listed coverage gaps; probe p08 (`p08_gaps.py`, `p08_followup.py`) closes them in the rows marked p08.

## C1 promise inventory

| item | verdict |
| --- | --- |
| inventory written | pass: [promises.md](promises.md), P1 to P32 |
| row tutorials | n/a: the roster assigns X164 none; `weekly-outcomes` (SDR beside LTMLE on a repeated outcome) is X163's and passed its slow-tier run there |

## C2 correctness

| item | verdict |
| --- | --- |
| known truth, five-node repeated outcome (extra focus), 200 reps n = 2,000, cross-fitted (5 folds) | pass (p02): every |bias| under 1 MCSE, SE ratio 0.97 to 1.04, coverage 0.920 to 0.965 at every horizon |
| known truth, five-node repeated outcome, in sample | **alarm A1** (p02, p07): horizons 1 to 4 pass; at horizon 5 coverage 0.850 to 0.885 and SE ratio 0.77 to 0.89 in SDR, and the same in LTMLE on the same draws (0.860 to 0.885, 0.79 to 0.91). `SparseInfluenceWarning` fires on the horizon-5 levels in 89% to 100% of fits but on the contrast in 12%. Label: experimental (no row at five nodes). Eric chose a declared study (2026-12-09). First read (`studies/a1_read.py`, rungs 2k, 8k, 32k; plans #1503, #1504, and #1507 for 32k): G1 confirmed, G3 dense controls pass; at 32k cross-fitted, `ey[always]` covers 0.951 but `ey[never]` 0.922 to 0.923 and the contrast 0.931 to 0.932, SE ratio about 0.91 with intervals wholly below 1, in both estimators; trend from 8k to 32k unclear. Routed to the conditional 128,000 rung (runners A1-d, A1-e); 128k read (plans #1511, #1512): `ey[never]` deficit 0.108 at 32k and 128k, a plateau with the dense controls passing, so the route is **X164-F5 major**. Diagnosis q05 (same draws, 32k): with `g_bounds=(1e-6, 1)` coverage is 0.953 and the SE ratio 1.016, so the default cumulative bound (0.01, 1) causes the shortfall. Findings review 3 kept major. Fix 9u, owner X164 |
| SDR against LTMLE and truth: end of study, MSM, survival, competing risks, repeated (n = 4,000, 5 folds) | pass (p06): |SDR - LTMLE| at most 0.07 SE, |SDR - truth| at most 1.68 SE; labels `supported` on rows G23, G24.msm, G24.survival, G24.competing, G38 |
| exact identities with oracle nuisances | pass by the shipped exact-law tests (read): E1 to E3, E2b and E8 on `tests/discrete_law_repeated.py` with saturated fits, plus eleven mutation controls in `test_repeated_outcome_sdr_mutations.py` and `test_sdr_construction.py` against an independent recursion. The X145 oracle learners cover point routes only; no sequential-regression oracle exists for the harness law |
| TMLE against one-step ladder | n/a: SDR fits no fluctuation; the analogue (SDR against LTMLE on the same nuisances) is the p06 row |
| one-node SDR against the point estimate | pass (p04): ATE -0.0742 (SE 0.0208) against the point TMLE -0.0743 (SE 0.0208) |
| invariances: row order, non-default index, column order, float32, reference swap symmetry | pass (p03): exact (0.0) |
| invariances: string and nullable boolean treatment labels, polars, `pyarrow.Table` | pass (p04): identical estimates |
| path agreement: study API and direct class, `save`/`load`, `n_jobs=4`, `keep_learners`, same seed | pass (p03): exact, in sample and at 5 folds |
| `repeats`: each `LongitudinalRepeat` equals a `repeats=1` fit at its seed; median rule | pass (p03): exact |
| repeated reduction: horizon h equals the truncated end-of-study fit; `horizons=` subset | pass (p03): exact |
| bootstrap fast path equals the materialized refit | **X164-F1** (p01): exact by default and with `markov_order`; off by up to 0.056 under `ratio_trim`. **X164-F3** (review 1, q01 to q04): off by 0.035 under LTMLE `step_bound`, and the wrong BCa reads `supported`. Other options checked in q01 agree to rounding or refuse. Fix: cleverly-tmle #1093 |
| invariances (p08): dotted names with spaces, nullable `Int64`, arm relabel, row permutation in sample, constant weights, size-one clusters | pass: exact (at most 6e-17; size-one clusters SE within 4e-18) |
| invariances (p08): integer column names | **X164-F4** (minor): raw `TypeError` from `data.py:770` |
| invariances (p08): outcome affine map `3 + 2.5 Y` | pass with an exact GLM mechanism (psi 9e-16, SE 1e-17). With the default L2-penalised `LogisticRegression` mechanism psi moves by up to 7e-4: the repeated outcome's earlier `Y` enters the mechanisms' history, and a penalised fit is not scale-invariant in its covariates. Learner behaviour, not the estimator |
| invariances (p08): duplicated or pure-noise baseline covariate | reading: duplicate exact (0.0, with a `DataWarning`), noise column moves psi by 1.3e-3 (about 0.06 SE) |
| path agreement (p08): `max_memory_bytes` | pass: 1e12 equals the default exactly; 1,000 raises `LongitudinalMemoryError` with the predicted peak; 0 a `DataError` |
| Markov order on the SDR point estimate (p08) | pass: on the five-node law, orders 0 to 3 move later horizons by 0.020, 0.012, 0.005, 0.0035 (shrinking with the window) and leave horizon 1 exact; labels read `experimental`. On the three-node shipped data order 1 is exact, since the only node it drops (`L_1`) is empty there. The keyword lives on `LongitudinalData.with_markov_order`; `SDR(markov_order=)` is a `TypeError` naming the user guide |
| witness: earlier `Y` in the later horizons' history (p08) | pass: permuting `Y1` moves horizon 3 from 0.176 to 0.188 |
| witnesses: fold-average SDR, static-plan trim upper bound | n/a here: the fold-average plan exists only for tuned dynamic regimens (`regimen.py:_stitched_plan`), X165's scope; the static-plan upper-bound case needs a trim quantile inside the zero share (review 1: rare), recorded as untested |
| nonzero witnesses | pass: p01's `ratio_trim` control and the shipped mutation controls (censoring factor dropped, correction scaled by 0.9, absorbing seed, plug-in regression) each move the estimate |

## C3 input edge cases

| item | verdict |
| --- | --- |
| `Repeated` length mismatch, outcome column in `time_varying`, NaN or inf `Y_t` on an uncensored row | pass (p04): `DataError` naming the column; inf is reported as "have no Y1" (accurate enough: non-finite is missing) |
| no follower of a regimen at a node | pass (p04): `LongitudinalError` naming the regimen and node |
| n below the fold count; one giant cluster | pass (p04): `DataError` |
| weights scaled x10 | pass (p05): estimates and SEs move by at most 2e-15 |
| edges (p08): constant `L2`, duplicated `L2`, a category on one row under cross-fitting, p > n (80 columns, n = 60), zero weights on 100 rows | pass: fit, with a `DataWarning` where a column is constant or duplicated, and `PositivityWarning` at p > n |
| edges (p08): `pd.NA` on an observed node, negative weight, one weight 1e6 (Kish 1), a 1,000-level categorical | pass: `DataError` naming the column and the remedy |
| edges (p08): constant `Y2`; constant final `Y3 = 1` | pass: levels exactly 0; `std_error` refuses with `CapabilityError` naming the constant node target |
| edges (p08): 1% treated at node 1 | pass: fits with `PositivityWarning` and `SparseInfluenceWarning`; labels stay `supported` on G38 (labels are method-level; the warnings carry the data's support) |
| `LongPanel(outcome=Repeated("Y"))` (p08) | pass: `DataError` saying `Repeated` takes one column per time and `outcome="Y"` is an end-of-study outcome |
| continuous repeated outcome with different ranges per horizon | pass (p04): fits; no level left its horizon's range, so the per-horizon `ParameterSpaceWarning` had no witness here (W16 unit test covers it) |

## C4 errors and refusals

| item | verdict |
| --- | --- |
| fluctuation keywords, `node_bounds`, `replicate_variance="refit"`, classifier outcome with no pseudo learner | pass (p04): `MethodConfigurationError` or `CapabilityError` before any learner, naming the alternative |
| `rmst`, `curve(scale="risk")` on a repeated outcome | pass (p04): `CapabilityError` |
| `variance="policy_weighted"` on a repeated outcome | **X164-F2** (minor): refuses, but the reason names a hazard recursion the fit does not run |
| `score_equations()` | pass (p04): `not_applicable` with the reason |

## C5 support-label honesty

| item | verdict |
| --- | --- |
| 3 binary nodes, repeated binary outcome: `G38.in_sample` (point, wald, band) and `G38.cross_fitted` (point, wald) | pass (p04): estimates `supported` on those rows; band `supported` in sample and `experimental` cross-fitted |
| five nodes, weights, clusters, JK1 replicates on a repeated outcome | pass (p04, p05): `experimental` (no row) |
| bootstrap percentile interval | pass (p01): `experimental`; BCa can read `supported` on `G46` rows, which is X164-F3's route |

## C6 scale

| item | verdict |
| --- | --- |
| `planned_fits` against counted learner calls | pass (p04): 18/18 in sample, 120/120 at 5 folds, 240/240 with `repeats=2`, 72/72 with `n_bootstrap=3` |
| R0, n ladder, p ladder (L0), SDR repeated outcome at 5 nodes, 10 folds | **X164-F6** (major): 1M x 100 extrapolation 17.4 GB above the data, p20 at 8.4 designs; R0 overhead 399 s against 1,585 s, fitted n exponent 1.14 and p exponent 1.02 pass ([evidence](../X137/audit-evidence-X164.md)) |
| R1 (CatBoost) and threads cells | pass: R1 6.4 designs, 2.13 GB above the data; R2 overhead 2,656 s against 4,302 s; `thread_limit(4)` no gain; `n_jobs=4` not measured (refused by the guard) ([X136 evidence](../X136/audit-evidence-X164.md)) |
| memory guard against measured peak | recorded, not a finding: `n_jobs=4` at R1 refused at a predicted 28.3 GiB (about 10 GB estimated from the serial cell; not measured); the guard names the shape as outside its calibration; evidence for X136 and X137 |
| default library | not attempted at R1; p06 recorded 325.6 s at n = 2,000, 3 nodes, 5 folds. Folded into X163-F10 (major, time, owner X138) for the longitudinal routes |

## C7 API consistency

| item | verdict |
| --- | --- |
| argument names against `LTMLE` | pass (read): `SDR` takes `LTMLE`'s arguments and refuses only the fluctuation ones, each with a pointer to `LTMLE` |
| global state (p08) | pass: an SDR and an LTMLE cross-fitted fit leave the NumPy and `random` global states, warning filters, `np.geterr`, sklearn config and print options unchanged |
| result surface: `summary`, `to_frame`, `curve`, `contrast`, `ratio`, `plotting.curve`, `diagnostics.support`, `assess` | pass (p04) |
| frame not mutated | pass (p03) |
