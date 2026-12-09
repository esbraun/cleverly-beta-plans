# X138 part A1: recalibrate the default library's cost as its fits really run (remediation of the p04 miss)

Status: revision 3 for plan review 3 (2026-12-09), after review 1 (`plan-a1-review-1.md`, verdict
revise: the pilot of revision 1 is dropped) and review 2 (`plan-a1-review-2.md`, verdict revise:
threads at the default, composition form, low-cardinality columns, mutations, engine designs,
unknown shape, plumbing, failure outcomes; all eleven findings taken). Eric's card (12-09 ~10:05Z) offers: recalibrate as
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
- **Threads (review 2, finding 1).** On the weighted path, boosting CPU rises 2.4x at 2 OpenMP
  threads and 2x to 5x at 3, and wall time gets longer, not shorter. At the default
  `threads_per_fit=None` boosting uses every OpenMP thread, and `best_wall_hours` assumes a
  speedup. Every witness so far ran with `OMP_NUM_THREADS=1`, so none could see it.
- **Low-cardinality columns (review 2, finding 3).** 8-level integer codes cost 2.2x binary for
  forest regression; the longitudinal and survival routes encode categoricals as codes.

## Design

1. **Time members exactly as the ensemble calls them.** p02b fits each member through
   `cleverly.learners._fitting.fit_learner` with `sample_weight=np.ones(n)` (the call
   `SuperLearner._cross_validate` makes). CPU is metered with psutil over the process and its
   descendants (as p04). Each member configuration is the default library's
   (`learners/library.py`), with its thread settings as `threads_per_fit` sets them.
2. **Column classes.** Every design column is one of three classes by its distinct values,
   counted with a cap at 33: binary (2), coded (3 to 32), continuous (more than 32). A constant
   column counts as binary.
3. **Grid (one thread, `threadpool_limits(1)`).**
   - Core: rows {500, 1k, 2k, 5k, 10k, 30k} x encoded width {12, 106, 355} x family {mixed
     (p02's generator), all binary, all coded, all continuous}.
   - Interior composition: binary/continuous share `q` in {0.25, 0.5, 0.75} and a mixed
     binary/coded/continuous third-each family, at widths {106, 355} x rows {2k, 10k}.
   - Classification at prevalence 0.5 everywhere; prevalence 0.05 on the mixed family at every
     core cell.
   - Generators (in the probe, seeded by named streams): binary columns Bernoulli(p) with p
     drawn uniform on [0.1, 0.5] per column; coded columns uniform integers with levels drawn
     uniform on {3..10} per column; continuous columns standard normal with AR(1) correlation
     0.3 across column index. Outcome signal on the first 8 columns of each class present
     (linear plus one interaction), regression noise sd 1; classification by a logistic link
     with intercept found by root-finding for the target prevalence.
   - 3 repeats at rows up to 10k, 2 at 30k. The cell statistic is the median.
   - Plain arm: boosting and lasso also timed with no weights at every core cell (part B
     data; forest skipped, its cost is weight-neutral per p08 micro).
4. **Thread arm (separate process, alone on the machine).** Rows {1k, 2k, 5k, 30k} x threads
   {1, 2, 4} x all three members x both tasks, mixed family at width 106, 2 repeats, CPU and
   wall, set exactly as `threads_per_fit=k` sets them (boosting OpenMP threads; forest and
   lasso CV `n_jobs`). It gives a per (member, task) CPU factor `t_m(k, n)` and a wall speedup
   `v_m(k, n)` (which may be below 1), interpolated in log rows, clamped at the grid's ends.
5. **Holdouts (not fitted on; 3 repeats, median, except 90k single).** 90k at widths 106 and
   355 (mixed); 60k at 213 with `q = 0.5`; 60k at 213 all continuous; 3k at 44 all binary at
   prevalence 0.05; 2k at 106 all coded. **Engine designs:** the actual design matrices and
   targets of planned fits dumped from the acceptance witnesses' data (IPSI: the first and last
   node's treatment and outcome designs; rare-event survival: one hazard and one censoring
   design; the ATE witness's outcome design), timed through `fit_learner` with ones weights, 3
   repeats, and compared with the model at the class counts the engine plumbing reports for
   them. Holdouts are read only after the form is chosen.
6. **Model forms (p03b), per (member, task).** Two candidates:
   - (E) effective width: `log s = log c + a log n + b log W + ab log n log W` with
     `W = w_bin + rho_cod w_cod + rho_cont w_cont`, `rho_j = exp(r0_j + r1_j log n)`, fitted by
     nonlinear least squares on log seconds;
   - (L) log-linear shares: p03's form plus `d_j q_j + e_j q_j log n` for the coded and
     continuous shares.
   Selection: leave-one-cell-out RMSE of log seconds; pick (E) unless (L) is lower by more
   than 10% relative. Prevalence enters as `f log(prev/(1-prev))` only if it lowers that RMSE
   by more than 10% relative; at plan time prevalence is the observed share for binary
   targets and 0.5 for iterated or continuous targets. Form first, then prevalence. Fits
   below 500 rows or above 90k rows are flagged as extrapolated in the statement (as rows
   beyond 90k already are).
7. **Thread pricing.** CPU price = one-thread price x `t_m(k, n)`, with `k = threads_per_fit`
   when set and, at the default, the member's real thread count (boosting:
   `_openmp_threads(cores)`; forest and lasso: 1). Wall in `best_wall_hours` uses `v_m(k, n)`
   in place of the assumed speedup. For `k > 4` the factor at 4 is used and the statement says
   "thread cost measured up to 4 threads".
8. **Plan-time counts (plumbing).** `PlanBuilder.build` takes `shape=` beside `width=`: the
   (binary, coded, continuous) counts at the narrowest and widest designs. Each end is priced at
   its own counts; the point at the mean counts over the mean width. Helpers mirror the width
   helpers: `point_widths` -> `point_shape`, `history_widths` -> `history_shape` (via
   `LongitudinalData.history_shape(t)`), and the hand-built widths (e.g.
   `estimators/atmle_result.py`) gain hand-built counts. Constructed columns (treatment,
   censoring and node indicators, one-hot levels) count as binary; coded categoricals, interval
   indices and covariates by distinct values. Screens price at the full design's counts (as
   deviation 4 does for width; under (E) this bounds a screen from above; under (L) the plan
   comes back to review). The two survival engines that pass no width
   (`survival/engine.py:1381`, `survival/longitudinal.py:1877`) stay unpriced as plan.md
   states (their defaults are not the default library). Unit test: every engine that passes
   `width=` also passes `shape=`.
9. **Unknown shape** (only possible where a caller gives width without counts, which the unit
   test forbids for engines): point at all columns continuous; the warning fires on that point
   and states "design shape unknown: X to Y" with the low end the all-binary price / 3. Never
   used in any check: every witness and engine-design holdout asserts that every priced role was
   counted, so each is judged against one point.
10. **Statement.** CPU point/3 to point x 3 around the recalibrated point; wall from the low end
    spread per member by `v_m` to the high end. The spread does not change unless p03b's
    holdout errors exceed it; then the plan comes back to review (no widening to pass).
11. **Not in A1.** Passing `None` for uniform weights would make boosting about 4x cheaper and
    remove most of the thread pathology if predictions stay bit-identical; that changes the
    library's fitting and is part B, with its own bit-identity checks, refitting from p02b's
    plain arm.

## Gate before p02b runs

The survival ledger (p08, serial, 3k): if whole-fit CPU minus member CPU exceeds 10% of whole
CPU, non-fit overhead is outside A1's model; it is stated in the warning text and the PR, not
absorbed into member prices, and the plan records how it is priced (a measured per-fit
overhead term) before p02b starts.

## Checks and their declared outcomes

- **Holdouts and engine designs:** each (member, task) within 1.5x on each. A (member, task)
  that fails ships unpriced (plan.md's rule).
- **Member-group ledgers on every witness** (regression and acceptance): `fit` patched as
  p08 does; with `n_jobs > 1` a serial ledger copy at the same `threads_per_fit` follows the
  timed run. Each member group with more than 10% of member CPU must be within 1.5x of its
  modelled seconds at its logged rows, width and counts. A group outside ships that (member,
  task) unpriced. A whole-fit CPU miss (outside 1.5x) with every group inside blocks the merge
  for diagnosis of counting or overhead.
- **Regression check:** p04's three witnesses on the new head, same settings as p04.
- **Acceptance witnesses (fresh):** IPSI 10k x 20 (harness longitudinal, `threads_per_fit=None`,
  `OMP_NUM_THREADS` unset, n_jobs=1: the default-threads witness); ATE 5k x 60 all continuous
  with a continuous outcome (threads_per_fit=1, n_jobs=4); discrete survival 8k x 15 with a 5%
  per-interval hazard (threads_per_fit=1, n_jobs=1). If the harness lacks a family, the probe
  adds a generator stated in the brief. Pass: whole-fit CPU within 1.5x of the point, groups as
  above, and for the default-threads witness measured wall above the stated low end. Predicted
  member shares are written in the brief before the run.
- **Mutations (re-pricings of the same ledgers, no refit; predicted beforehand):**
  (a) boosting priced from the plain arm must miss the boosting group by more than 1.5x on
  every witness where boosting holds more than 10% of member CPU; (b) composition removed
  (`rho = 1` under (E), shares' terms 0 under (L), intercept refitted) must miss the forest
  group by more than 1.5x on the all-continuous ATE witness and the 60k all-continuous holdout;
  (c) thread factor removed must miss the boosting group on the default-threads witness. A
  mutation that cannot fail voids its check: the PR states that cause as untested; no redesign
  and second look at the same data.
- **Unit tests:** class counts per engine (every engine passing `width=`); unknown shape fires on
  the all-continuous point and states its range; thread factor at the default and at
  `threads_per_fit=k`, clamped above 4; the plan step leaves results and warnings unchanged.
- **Plan-step time:** p06's harness rerun after the change (capped distinct counts).
- **p08 rerun** at 3k on the new head: per group modelled within 1.5x of measured.

## Runs

- p02b grid + plain arm + holdouts (runner, cloud, 4 vCPU, one calibration process at a time;
  estimate 10-14 h); then the thread arm alone (~2 h). Checkpoints pushed hourly; resume from
  checkpoints after restarts.
- Engine-design dumps: written by this thread from the witness generators (no learner fits),
  timed in the p02b run.
- Acceptance and regression witnesses with ledgers (runner, one at a time, ~8 h).
