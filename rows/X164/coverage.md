# X164 coverage

Pinned cleverly-tmle commit `7f92b9e2`. Verdicts: pass, a finding id, an alarm (plan C2: not a
finding until a declared study confirms it), pending (with what it waits on), or n/a with the
reason. Probes are in `probes/`; each runs from the cleverly-tmle clone in the cloud venv
(`cleverly[dev]` plus CatBoost, Python 3.13) as `python <plans>/rows/X164/probes/pNN_*.py`, with
`OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=1` for the pooled smokes. k = 3 SE for
asymptotic checks unless stated. Laws: the shipped `make_longitudinal*` datasets and the five-node
repeated-outcome law `probes/_law5.py` (truth by 4M-draw g-formula simulation).

Findings review 1 ([findings-review-1.md](findings-review-1.md)) confirmed F1 and F2, added F3, and listed coverage gaps, which the rows below mark as pending until probe p08 closes them.

## C1 promise inventory

| item | verdict |
| --- | --- |
| inventory written | pass: [promises.md](promises.md), P1 to P32 |
| row tutorials | n/a: the roster assigns X164 none; `weekly-outcomes` (SDR beside LTMLE on a repeated outcome) is X163's and passed its slow-tier run there |

## C2 correctness

| item | verdict |
| --- | --- |
| known truth, five-node repeated outcome (extra focus), 200 reps n = 2,000, cross-fitted (5 folds) | pass (p02): every |bias| under 1 MCSE, SE ratio 0.97 to 1.04, coverage 0.920 to 0.965 at every horizon |
| known truth, five-node repeated outcome, in sample | **alarm A1** (p02, p07): horizons 1 to 4 pass; at horizon 5 coverage 0.850 to 0.885 and SE ratio 0.77 to 0.89 in SDR, and the same in LTMLE on the same draws (0.860 to 0.885, 0.79 to 0.91). `SparseInfluenceWarning` fires on the horizon-5 levels in 89% to 100% of fits but on the contrast in 12%. Label: experimental (no row at five nodes). Eric chose a declared study (2026-12-09) |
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
| nonzero witnesses | pass: p01's `ratio_trim` control and the shipped mutation controls (censoring factor dropped, correction scaled by 0.9, absorbing seed, plug-in regression) each move the estimate |

## C3 input edge cases

| item | verdict |
| --- | --- |
| `Repeated` length mismatch, outcome column in `time_varying`, NaN or inf `Y_t` on an uncensored row | pass (p04): `DataError` naming the column; inf is reported as "have no Y1" (accurate enough: non-finite is missing) |
| no follower of a regimen at a node | pass (p04): `LongitudinalError` naming the regimen and node |
| n below the fold count; one giant cluster | pass (p04): `DataError` |
| weights scaled x10 | pass (p05): estimates and SEs move by at most 2e-15 |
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
| R0, n ladder, p ladder (L0), SDR repeated outcome at 5 nodes, 10 folds | pending: running (`scale/`) |
| R1 (CatBoost) and threads cells | pending: runner brief |
| memory guard against measured peak | pending: scale cells |
| default library | recorded (p06 note): 325.6 s at n = 2,000, 3 nodes, 5 folds; belongs to X138 |

## C7 API consistency

| item | verdict |
| --- | --- |
| argument names against `LTMLE` | pass (read): `SDR` takes `LTMLE`'s arguments and refuses only the fluctuation ones, each with a pointer to `LTMLE` |
| result surface: `summary`, `to_frame`, `curve`, `contrast`, `ratio`, `plotting.curve`, `diagnostics.support`, `assess` | pass (p04) |
| frame not mutated | pass (p03) |
| global state (NumPy RNG, warning filters, rcParams, thread pools) | pending: p08 |
