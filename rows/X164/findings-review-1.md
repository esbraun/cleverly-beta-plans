# X164 findings review 1

Reviewer: fresh findings-review subagent (review model), 2026-12-09. Pinned cleverly-tmle
`7f92b9e2`. Read-only. Runs used one BLAS/OpenMP thread from the cleverly-tmle root. New
witness scripts: `probes/q01_fast_path_options.py`, `q02_step_bound_identity.py`,
`q03_step_bound_labels.py`, `q04_step_bound_bca.py`. The row thread reran q02 and q04 and got
the same numbers.

## X164-F1: confirmed, fix amended

- p01 reproduces the filed numbers exactly (SDR 5.644e-02, LTMLE 5.135e-02 under
  `ratio_trim=0.9`; controls and `markov_order=1` at 3e-16).
- The materialized refit is the right reference: `fit` recomputes the trim on the resample
  (`estimator.py:9372-9378`, hazard branch `:9008-9014`) through `trim_ratios`, whose quantile is
  the resample's own (`ratio_trim.py:245-246`). The fast path's `resolve` (`estimator.py:9724-9735`)
  never attaches `ratio_trims`, and `partial_weights` runs without `trimmed`
  (`frequency.py:371-375`).
- Major is right: only G56 and G65 key `ratio_trim`, both point only; no G46 row declares it.
- The fix must also cover X164-F3, and should add a generic guard: the replicate at the identity
  resample reproduces the fit's own estimates and SEs.

Other options checked (q01, n = 1,200, 3 draws, max |fast - refit|): continuous outcome with and
without `q_bounds` (1e-15); binding `g_bounds` (the fit refuses, never reaches the fast path);
LTMLE `alpha=0.9`, `max_iter=1`, `iterate="best"` (3e-16); `stopping="scaled_var"` or
`"sample_size"` (refused with `n_bootstrap`); `step_bound=0.02` (1.7e-12, not binding);
**`step_bound=1e-4` (3.5e-02, X164-F3)**. `variance="policy_weighted"` refuses with
`n_bootstrap`; hazard, survival, curve, continuous, tilt, MTP, `node_bounds`, `isotonic`, `msm`
fits are excluded; dynamic and stochastic plans agree to 3e-16.

## X164-F2: confirmed

`estimator.py:661-664`, reached through `:634`. `survival` precedes `censoring` in the conflict
order, so a censored repeated fit sees this text. Minor is right.

## Dedupe

Grepped all findings for `frequency.py`, `_frequency_eligible`, `fast path`, `ratio_trim`,
`step_bound`, `POLICY_VARIANCE_REFUSALS`, `policy_weighted`, `hazard recursion`. F1, F2 and F3 are
unique (X150-F3, X181-F1 touch `policy_weighted` elsewhere; X168-F1 is a study-route
`step_bound` refusal text; X150-F1 raw targeting-option errors).

## New finding: X164-F3 (blocker)

The fast path ignores LTMLE's `step_bound` (and `step_search`, `iterate`, `stopping`):
`frequency.py:583-594` passes only `alpha`, `max_iter`, `tol`. Under relative stopping the key
records `step_bound="none"`, so a fit that hits the iteration cap still lands on
`G46.tmle.binary_k3` and its wrong BCa interval reads supported. Filed as
[X164-F3](../../external-review/library-audit-2026-12-06/findings/X164-F3.md).

## Cross-row observation (X163, X182; not filed here)

A `step_bound=1e-4` LTMLE fit under default relative stopping stops at `max_iter` with relative
score 0.028, reports 0.5917 against the converged 0.6200 (about 0.9 SE) and reads supported with
only a `ConvergenceWarning`. `estimators/_option_support.py:24-28` says such a walk "fails
`score_check()`", but `LongitudinalResult` has no `score_check` (q03). Routed to the coordinator.

## Code read

- `distinct_rows` (`frequency.py:154-191`): no gap; the key covers every array a fit reads.
- SDR replicate (`frequency.py:612-649`) mirrors `_recursion`; only the trim differs (F1).
- Trimmed upper-bound skip (`sdr.py:256-263`) applies to policy plans only; on a static plan a
  threshold Q < 1 would make the factor 1/Q > 1 and the upper bound 1 would restore weight 1.
  Rare edge (Q below one needs the quantile within the zero share); worth one witness.
- Fold-average SDR curve (`sdr.py:927-969`): consistent with the fold-mean estimate; no witness.

## Coverage gaps

1. C2 invariances: integer dtype, dotted or non-string names, arm relabeling beyond the reference
   swap; asymptotic noise or duplicated covariate, outcome shift and scale.
2. C2 path agreement: `max_memory_bytes`.
3. C2 nonzero witnesses: fold-average SDR, the policy-plan trim upper-bound skip, `Y_s` in the
   history.
4. C3: a level absent from a fold; 1% treated; constant, duplicated or collinear time-varying
   covariates; `pd.NA`; a held-out-only category; a 1,000-level categorical; a constant repeated
   outcome or a constant horizon; zero, negative, extreme weights; size-one clusters; p > n.
5. C4: X145 fuzzer output; warning counts.
6. C5: CatBoost B2 in-sample path; below-40-cluster floors on SDR repeated fits; the bootstrap
   verdict should note BCa can read supported on G46 rows (F3's route).
7. C7: global state (p08); error text naming columns.
8. T8: Markov order on the SDR point estimate; `LongPanel`/`from_long_panel` with `Repeated`;
   memory guard.

## Alarm A1

Plausibly finite-sample in-sample behavior of shared machinery: LTMLE shows the same shortfall
on the same draws, cross-fitting at the same n passes, and deep-node in-sample regressions on few
followers shrink the residual variance. Labels read experimental. Weakness: the horizon-5
contrast covers 0.885 (SE ratio 0.84) and is warned in only 12% of fits; if a declared study
confirms the shortfall, the missing contrast warning is the likely finding.

Blockers: 1, majors: 1, new findings: 1
