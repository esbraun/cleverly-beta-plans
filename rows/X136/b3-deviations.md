# X136 B3: deviations from plan 12.3 (rev 9), for the PR body

Branch `claude/project-thread-8jhxx3-b3`. Each item states the plan's version, what shipped, and why.

## The model

- **Worker term counts `j`, not `k`.** The plan had `k = min(j, F)` started workers. loky starts
  all `max_workers` eagerly on the first submit, so `workers = (j - warm) WORKER_BYTES +
  HELPER_BYTES`. `k` still sets the gathers that run at the same time.
- **Warm workers are not counted twice (review 6, finding 2).** Workers already alive in loky's
  reusable executor (`joblib.externals.loky.reusable_executor._executor._processes`, read without
  starting one; 0 when broken or shut down) are already outside `MemAvailable`. They are
  subtracted, and the helper is not counted while they run. A warm session's second parallel fit
  is no longer refused for workers it already holds.
- **The MSM term is not margined (review 6, finding 3).** `predicted = ceil(MARGIN (peak - msm) +
  msm)`. `continuous_msm_memory` is its own upper bound (the arrays read 0.60 to 0.85 of it). The
  refusal states FACTOR = 2 for the rest and 1.7 for the MSM term (`MSM_FACTOR`).
- **A missing treatment holds no `[A | W]` design.** The plan and the first build set `held` for
  `treatment_delta=`. The trace (review 6, finding 6) shows that its mechanism reads `W` alone. An
  in-sample fit peaked at 1.11 of the raw prediction without the held design, and was over-predicted
  2.31 times with it, above FACTOR. `held` is now set for `delta=` and an intermediate only.
- **Shared-intermediate path counts both levels' estimates (finding 8)**, and the width is read from
  `mechanism_covariate_names` without copying the covariates (finding 7).
- **No learner allowance.** The CatBoost record reads 0.70 of the prediction (reported, not fitted).
  An allowance would be added only above a ratio of 2.
- **The band is counted whenever the fit may build one.** A clustered fit with a Student t
  reference skips the band and is over-predicted by more than FACTOR below about 100 MiB (13 times
  on a narrow clustered fit). This is documented, not fixed.
- **Wide traced cells run with `simultaneous=False`.** At 10,000 rows the band's buffer is as
  large as a 400-column design, so the wide cells build none and the design terms set their
  prediction. A separate 10-column cell is band-dominated (1.65).
- **The no-shared-copy mutant is caught by the golden values only (finding 10).** It is accepted.
  The `delta j4` record does not fall below the peak without it, and the golden `delta, four
  workers` pins `3 D`.

## Scope

- **Continuous treatments are out of scope, except a continuous-dose MSM with no policy (finding
  1).** This covers both density-ratio routes (binned density, classifier) and shifts and other
  policies. The binned density's hazard table (6.5 times the prediction) and the classifier ratio's
  stacked copies (2.8 times) are not modelled. An explicit `max_memory_bytes=` is refused by name
  ("A TMLE fit of a continuous treatment (its density table and density-ratio stacks are not
  modelled)"), and the always-on check is skipped. The continuous-dose MSM stays checked because
  main already checked its quadrature term against the budget. The table remains uncounted there,
  and the refusal and the preview say so. The density's own check reads the available memory only.
- **Tuned-cap policies (finding 4).** These exist only on a continuous dose or a vector with a
  continuous tuned component. Both are now out of scope, so no fit whose tuner ran in the preflight
  meets the check, and "No learner was fitted" holds. Option (a), moving the check before the
  tuners, was not taken: the check needs the realized folds, and moving the fold draw could change
  the RNG stream.
- **DRTMLE refuses the budget.** No calibration cell measured it, and it builds whole designs.
  CTMLE, RieszTMLE, AdaptiveIPTW and the EP learner refuse it too.
- **Two-phase and case-control samples refuse the budget.** They fit through passes of their own.
- **Vector treatment and `learned_rule=` refuse the budget.** `natural_course` exists only beside
  a learned rule (`refuse_natural_course`), so it is out of scope with it.
- **The density check is not threaded through the budget.** The plan threaded the budget into it.
  It still reads the available memory only, and its refusal now says "max_memory_bytes= does not
  change it".
- **Targeting-curve ATE fits run no point check (finding 5).** These are the external route
  (`study.py`) and the split route (`_curve_assessment.py`). They run under
  `_memory.suppressed()`, since the curve's own `max_memory_bytes=` governs the diagnostic.

## Mechanics

- **The MSM check moved out of the preflight** into the one point check (`continuous_msm_term`
  replaces `refuse_continuous_msm_memory`). The MSM refusal is now a `PointMemoryError`.
- **One check per outer fit through a `ContextVar` turn** (`outer_check` / `take_outer_check`),
  rather than a flag threaded through `refit`. Refits, bootstrap replicates, the jackknife and the
  replay slot never check, and `planned_fits` notes the prediction without refusing.

## Calibration (finding 6, finding 9)

- **No new cloud cells.** The records are the X136 A4 harness cells, plus `tracemalloc` cells on
  this library's fit.
- **The traced cells moved to 10,000 rows** (about 16 s for all 14 cells, down from about 35 s for
  10 cells at 20,000). Three cells were added:
  - two static `interventions=` regimes: 1.11;
  - a linear effect modification: 1.08;
  - an in-sample missing treatment: 1.28.
- **Traced range.** The 13 wide cells read 1.08 to 1.46 margined over peak, and the band cell
  reads 1.65. MARGIN = 1.35 and FACTOR = 2.0 are unchanged. Fold targeting, ATT/ATC, CV-TMLE, more
  arms and incremental read 1.19 to 1.24 in the reviewer's traces.
- **Parallel fits with an intermediate are not traced.** `tracemalloc` cannot see the workers.
  They hold the same held design and shared copies as `delta=`, whose four-worker process-tree
  record reads 1.79, so they stay guarded.
- **Replicate-weight refits are not traced.** They share the jackknife phase's formula.
- **Default-library cell not measured.** The 100k x 100 `n_jobs=1` default-library cell
  (review 7, finding 6b) ran its first fit for over 2 h 20 min without finishing and was stopped by a
  session restart. The default library's cost at this size is X138's (X163-F10). The CatBoost record
  (0.70 of the prediction) is the learner evidence; no allowance is added, and the docs say learner
  memory is not counted.
