# X154 coverage (checklist verdicts)

Pinned cleverly-tmle `bcf54f01`. Promise ids are in [promises.md](promises.md). "atmle" is
`AdaptiveTMLEMethod` on `TrialWithExternalData`; "AIPTW" is `AdaptiveIPTWMethod`.

## C1 Promise inventory

pass: [promises.md](promises.md), each line with its check.

## C2 Correctness

| item | verdict |
| --- | --- |
| known truth, atmle (A1) | pass (smoke, no alarm): p05 at n = 2,000, 40 reps, study spline learners. a1b/Psi bias -0.021 (MC SE 0.018), coverage 0.925; h2/Psi_2 +0.008 (0.010), 0.975; a4 (controls only) -0.024 (0.015), 1.000. Registered study A (2,800 reps) is the evidence of record |
| exact identities with oracle nuisances, atmle | not run here: `tests/unit/test_atmle_exact.py` checks Lemma 2, the Gateaux derivative, each influence component and the second-order remainder on finite laws, with nonzero witnesses and mutations (read, not rerun) |
| TMLE vs one-step ladder | not applicable to atmle (no one-step form). AIPTW: covered by `test_adaptive_iptw_exact.py` and the registered `adaptive-iptw` cells (read) |
| invariances, atmle | pass: bit-for-bit repeat at fixed seed; column order exact; outcome affine scale (x3 + 10) gives psi x3 exactly; non-default index, string/boolean source and treatment labels, float32 and Int64, polars input give the identical estimate (p03, p04) |
| row order with explicit folds (A17) | not applicable as an exact check: with the outer folds permuted with the rows (engine, p06), psi still moves by -0.028 (0.2 SE), because the lasso's inner CV folds (`learner_folds`) are drawn by row position and are not user-supplied. No doc promises row-order invariance. Through the study API a permuted label vector is refused by `SplitPlan`'s record check (a guard; checked in the findings re-review, not by p06) |
| stopping rule (A15) | pass: fits converge in 1 pass with `converged=True` and the score report gates on the rule (p04, p06); no unit test triggers the 50-pass path (only `MAX_PASSES == 50` is asserted), so the findings re-review forced the rule to fail: 50 passes, `converged=False` and the ConvergenceWarning fires |
| outer folds stratified (A16) | pass: S share by fold 0.545, 0.541, 0.541; S x Y cells balanced within one row per fold for a binary outcome (p06) |
| path agreement, atmle | pass: study fit equals engine (unit test, read); save/load and pickle round trip exact; `keep_learners=True` changes no number (p04) |
| nonzero witnesses | pass by reading: the unit tests pin each sign, mask and block with a witness (TR-A, Unit tests table) |
| known truth, AIPTW (I1) | pass: covered by registered `adaptive-iptw` and `adaptive-iptw-repeats` studies; probe fits sane (p07) |

## C3 Input edge cases

One finding (F6) and one duplicate: p03. Declared DataErrors (A9) fire with clear text: arm all missing,
null source, no trial or external row, one-arm trial, NaN/inf covariate, NaN outcome without
missingness. The few-external-treated warning fires (A10). Constant and duplicated covariates are
dropped with a warning. n = 12 runs with a small-sample warning. A constant outcome returns 0
with SE 0. Integer column labels crash with a raw AttributeError, which is already
[X147-F5](../../external-review/library-audit-2026-12-06/findings/X147-F5.md) (shared ingestion).
The frame is never mutated. A classifier `outcome_learner` on an integer-valued outcome fits
silently with class-label predictions: X154-F6 (major; the atmle instance of X156-F6).

## C4 Errors and refusals

pass: fuzzer cases point-trial-external, point-bin-bin, point-missing-y, long-codes. Every atmle
refusal (in-sample cv, bootstrap, simultaneous, fluctuation, repeats, n_jobs, any non-trial
estimand) and every other method on the trial design refuses at 0 learner fits; `planned_fits`
raises the same refusal. X176's reported atmle/incremental_mean hang does not reproduce (see
progress.md). AIPTW: n_folds = 2 refused; repeated covariance/contrast refused; the OR domain
DataError and the "all" report's DataWarning drop fire as documented (I3, I5, I7).
Gap: atmle never fitted in the fuzzer, because default atmle at n = 600, p = 10 passed the 120 s
attempt limit on a loaded machine (X154-F3).

## C5 Support-label honesty

pass: every atmle estimate reads experimental with status `working_model_projection` (no
support row, as TR-A says). AIPTW: a declared mechanism with exact `LinearRegression` reduced
regression reads supported (AI.known_arms.targeted). A subclass or spline pipeline reduced
regression reads experimental, and an estimated mechanism reads experimental with the plugin
status and `std_error` refused (I1, I4).

## C6 Scale

| item | verdict |
| --- | --- |
| atmle R0/R1 memory | X154-F1 (blocker): 13 GB stop at n = 10k, p = 100 |
| atmle time / library overhead | X154-F2 (major): over 40 min at n = 1,000, p = 20 with L0 (harness law); 146 s numeric only |
| default library cost (A7, I8) | A7 pass: atmle with the default library at n = 3,000, p = 5 (numeric) took 474 s, "minutes" as the user guide says. I8 fails: adaptive IPTW with the default library took 1,223 s against the documented 30 to 120 s (X154-F8, minor docs); `planned_fits` states "at most 475 fits, 8,550 candidate fits" up front, so the cost is stated |
| atmle threads | X154-F3 (minor) |
| atmle planned_fits vs counted learner fits | pass for learner fits (exact: 15, 25, 30, 75 across forms and folds); the lasso work is not stated (part of F2) |
| AIPTW at n = 10k, p = 100, L0 | pass: 1.0 s fit, 0.35 GB peak; 135 learner fits within the "at most 475" bound |
| AIPTW R0/R1 | not run; extrapolation, labelled as such. The default is 10 folds: the 10k cell's 135 fits are 55 mechanism fits (K + K(K-1)/2) plus 80 reduced fits on one column. At R1 both are CatBoost (the route passes the outcome learner as the reduced regression), so R1 costs about 135 CatBoost fits on 90k-row training sets, which could sit near the 1-hour usable/slow boundary. No X13x chokepoint and no library overhead to judge (R0-like 10k cell: 0.64 s overhead), so no runner cell. The default library at R1 is unusable by extrapolation from 1,223 s at 3,000 x 5 (F8). Not a finding: `planned_fits` states the count before the fit and the docs (after the minors PR) name explicit learners as the cheaper choice. Information line for Eric in progress.md |
| AIPTW `planned_fits` | pass: 1.9 to 3.5x the counted fits (475 vs 135 and 205 at K = 10; 225 vs 95 at K = 5). Not "off by more than 2x" (section 1): the docs state it as an upper bound ("at most") and the realized count depends on the data, so the number is a true ceiling |
| evidence to X141 | filed: `rows/X141/audit-evidence-X154.md` |

## C7 API consistency

| item | verdict |
| --- | --- |
| result surface | X154-F5 (minor): no `plot()` (sibling `TMLEResult` has one) (`forest(result)` works). Otherwise summary, to_frame, covariance, influence_curves, reports, assess, validate, save/load all run (p04) |
| argument names | pass: `random_state`, `cross_fitting`, `ModelSpec` learners, `keep_learners` at `estimate()` as siblings |
| global state | pass: no open figures left; no warning-filter or RNG change seen |
| docs | X154-F4 (minor): user guide doubles AIPTW's leave-two-out fit count |
| refusal text | X154-F7 (minor): the lasso's KKT refusal names the engine keyword `basis=` |

## T2 items

| item | verdict |
| --- | --- |
| selection path deterministic under random_state | pass (bit-for-bit repeat) |
| path size and cache bounded or guarded; fit count stated | fail: X154-F1, X154-F2 |
| working-model projection, pooling, support report match TR-A | pass: support report gives external source quantiles and treated counts; working_models lists each fold's columns; exact tests (read) |
| refusals outside the trial design | pass (C4) |
| auxiliary non-TMLE (AIPTW) carries its role and redirects | pass: `diagnostics.learners()` refuses with the TMLE-only redirection (decisions 2026-11-30); longitudinal designs redirect to SequentialIPW |
