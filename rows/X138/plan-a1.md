# X138 part A1: recalibrate the default library's cost as its fits really run (remediation of the p04 miss)

Status: revision 2 for plan review 2 (2026-12-09), after review 1 (`plan-a1-review-1.md`, verdict
revise: the pilot of revision 1 is dropped). Eric's card (12-09 ~10:05Z) offers: recalibrate as
fits really run (recommended), a pilot on the user's data, or ship with the miss stated. This plan
is the recommended option; it is replaced if Eric picks another.

## What failed

p04 (plans branch claude/x138-witnesses 86c92a2, 4 cores, pin d29ebad), pass = CPU within 1.5x of
the stated point:

| witness | stated point core-s | measured CPU s | point/CPU | CPU pass |
| --- | --- | --- | --- | --- |
| ATE 20k x 30 | 1998 | 2222 | 0.90 | yes |
| LTMLE 10k x 20, 3 nodes, threads_per_fit=4 | 2673 | 11820 | 0.23 | no |
| discrete survival 10k x 20, 5 intervals, n_jobs=4 | 2391 | 5957 | 0.40 | no |

## Why (p08 ledger, micro test, review 1's checks)

- The plan's counts are right: p08 (LTMLE 3k, serial) logs exactly the 2,160 member fits the plan
  counts, and member fits are 99% of the CPU. The per-fit prices are low (boosting 8x to 12x,
  forest 2.7x, lasso 1.8x to 2.5x; `probes/p08-results.md`).
- **All-ones weights (main cause, every engine).** `SuperLearner.fit` passes `np.ones(n)` as
  `sample_weight` when none is given (`super_learner.py:364`), and `fit_learner` hands it to
  every member that takes it. sklearn's boosting bins weighted data through
  `_weighted_percentile` per feature even for all-ones weights: 0.58 s plain vs 2.36 s with ones
  at 3k x 40 (review 1, finding 1). p02 timed `fit(x, y)` with no weights, so boosting is about
  4x low on every engine. The ATE witness passed only because its forest share dominates.
- **Design shape.** At fixed rows and width, forest cost follows the share of continuous columns:
  0.95 s all binary to 5.1 s all continuous at 5k x 44 (review 1, finding 2). Longitudinal and
  survival role designs are mostly constructed binary columns plus continuous covariates.
- **Target.** Classification-forest trees stop early on rare events (hazards); lasso (saga)
  convergence depends on the target (review 1, finding 3).
- **Small rows.** Boosting has a fixed per-iteration cost the 5k-to-30k grid did not see
  (1.8x the model at 1.7k rows unweighted).
- **Threads.** The p04 LTMLE witness kept ~1.8 of 4 cores busy at threads_per_fit=4; OpenMP spin
  may inflate CPU. p09 (below) measures it.

## Design

1. **Time members exactly as the ensemble calls them.** The calibration probe p02b fits each
   member through `cleverly.learners._fitting.fit_learner` with `sample_weight=np.ones(n)`, the
   call `SuperLearner._cross_validate` makes, inside `threadpool_limits(1)`.
2. **Grid.** Rows {1k, 2k, 5k, 10k, 30k} x encoded width {12, 106, 355} x design family
   {mixed (p02's), all binary, all continuous}; for classification also prevalence
   {0.5, 0.05}. 2 repeats below 30k, 1 at 30k. Holdouts (not fitted on): 90k at width 106 and
   355 on the mixed family; 60k at width 213 on the all-continuous family; 3k at width 44 on
   the all-binary family with prevalence 0.05.
3. **Model form.** Per (member, task):
   `log s = log c + a log n + b log w + ab log n log w + d q + e q log n`, with `q` the share of
   continuous columns (more than 32 distinct values) in the role's design. Choose between this
   and the form without `e` by leave-one-out error, as p03 did. Prevalence enters only if its
   leave-one-out gain is above 10% for the member; otherwise its effect is reported as spread.
4. **Plan-time `q`.** `PlanBuilder.build` takes `continuous: dict[str, tuple[int, int]]`
   (role -> narrowest, widest count of continuous columns) beside `widths`. Each engine already
   builds `widths` from its data; it counts continuous columns the same way: baseline and
   time-varying covariates by their distinct values, constructed columns (treatment, censoring
   and node indicators, encoded levels) as binary. A role without a count is priced at `q` of 0
   and 1 both, and its CPU range spans both (stated in the warning as "design shape unknown").
5. **Statement.** Unchanged in shape: CPU point/3 to point x 3 around the recalibrated point;
   wall from the low end spread per member to the high end on one thread. The spread does not
   change unless p03b's family-by-family errors exceed it; then the plan comes back to review
   before any change (no widening to pass).
6. **Threads (p09).** LTMLE at 3k, threads_per_fit 1 vs 4, same seed: if CPU at 4 threads
   exceeds 1.3x CPU at 1, the boosting price gains a measured thread factor for
   `threads_per_fit > 1` (fitted from a 1/2/4-thread arm of p02b at the mixed family, 5k and
   30k).
7. **Not in A1.** Passing `None` instead of all-ones weights would make boosting about 4x cheaper
   if predictions stay bit-identical; that changes the library's fitting and belongs to part B
   with its own bit-identity checks. Its cost model then refits from p02b's plain arm (p02b also
   records a plain `fit(x, y)` per cell so part B needs no new run).

## Checks (each able to fail)

- **Holdouts (p03b):** every (member, task) within 1.5x on each holdout. A (member, task) that
  fails ships unpriced (plan.md's rule stands).
- **Regression check:** p04's three witnesses on the new head (they are design data now, so not
  acceptance): CPU within 1.5x.
- **Acceptance witnesses (fresh, not used in design):** IPSI 10k x 20 (harness longitudinal);
  ATE 5k x 60 on a different covariate family (all continuous, continuous outcome); discrete
  survival 8k x 15 with a rare event (5% per interval). Pass: CPU within 1.5x of the point and
  wall inside the stated range. Run by a runner, one at a time, nothing else on the machine.
- **Mutation control:** the acceptance witnesses rerun on the plan with the weight factor
  removed (the old unweighted boosting prices) must fail the 1.5x check on at least one
  witness; if none fails, the witnesses cannot see the main cause and are redesigned.
- **Unit tests:** `q` counted per role in each engine family (point, longitudinal, survival,
  mediation); a role without a count states the q range; the thread factor applies only above
  one thread; the plan step leaves the fit's results and warnings unchanged.
- **p08 rerun** at 3k on the new head: per group modelled within 1.5x of measured.

## Runs

- p02b calibration (runner, cloud, ~10-14 h; brief from brief-calibrate.md with the new grid and
  call path). Plain arm alongside. Checkpoints pushed hourly.
- p09 threads (in this thread, ~1 h).
- Acceptance witnesses (runner, ~6 h).
