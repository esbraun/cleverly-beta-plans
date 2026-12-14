# X138 part A1: recalibrate the default library's cost as its fits really run (remediation of the p04 miss)

Status: revision 5, approved (2026-12-09), after review 1 (`plan-a1-review-1.md`, verdict
revise: the pilot of revision 1 is dropped) and review 2 (`plan-a1-review-2.md`, verdict revise:
threads at the default, composition form, low-cardinality columns, mutations, engine designs,
unknown shape, plumbing, failure outcomes; all eleven findings taken) and review 3
(`plan-a1-review-3.md`, verdict revise: additive class form, thread cost by design and above 4
threads, thread count under `n_jobs > 1`, mutation margins, budget; all ten findings taken). Review 4 (`plan-a1-review-4.md`): approve with fixes; fixes N1 to N9
applied below (section "Fitting and pricing rules"); no fifth review needed. Eric's card (12-09 ~10:05Z) offers: recalibrate as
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
  `_weighted_percentile` per continuous feature even for all-ones weights: 0.58 s plain vs
  2.36 s with ones at 3k x 40 (review 1, finding 1). The penalty is a cost per continuous
  column: ones/plain is 0.6x to 1x on all-binary designs, 2x to 3x at 20% continuous and 5x to
  7x all continuous (review 3, finding 5). p02 timed `fit(x, y)` with no weights. The ATE
  witness passed because its forest share dominates; LTMLE's boosting group was 8x low.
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
- **Survival (p08 ledger, 3k serial, done 09:25Z).** Plan point 612 core-s against 2,217 s CPU
  (3.6x low); 2,700 fits logged as planned; member fits 98.5% of CPU, so non-fit overhead is
  1.5% and the gate below passes. Groups: boosting 6x to 8x low, forest 2.3x to 3.4x, lasso
  2.5x.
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
     log-uniform on {3..32} per column; continuous columns standard normal with AR(1) correlation
     0.3 across column index. Outcome signal on the first 8 columns of each class present
     (linear plus one interaction), regression noise sd 1; classification by a logistic link
     with intercept found by root-finding for the target prevalence.
   - 3 repeats at rows up to 10k, 2 at 30k. The cell statistic is the median.
   - Plain arm: boosting and lasso also timed with no weights at every core cell (part B
     data; forest skipped, its cost is weight-neutral per p08 micro).
4. **Thread arm (separate process, alone on the machine).** Fits run as
   `with cleverly.learners.thread_limit(k): fit_learner(member, x, y, sample_weight=ones,
   follow_threads=True)`, the path that sets OpenMP threads and the forest and lasso CV `n_jobs`
   as `threads_per_fit=k` does. CPU and wall, 2 repeats, median.
   - Boosting (both tasks): families all-binary, all-coded, all-continuous, mixed; widths
     {12, 106}, plus
     355 mixed; rows {1k, 5k, 30k}; threads {1, 2, 4} on the cloud runner (4 vCPU).
   - Boosting at threads {1, 2, 4, 8, 16}: the same cells on the local 16-thread laptop through
     the local study queue, each as a ratio to that machine's own k = 1 fit of the same cell;
     `lscpu` (or the Windows equivalent: physical cores, logical processors, model) stored with
     the results.
   - Forest and lasso: mixed family at width 106, rows {1k, 5k, 30k}, threads {1, 2, 4}, plus
     one all-continuous cell at 5k x 106 to check the assumption that composition does not move
     their tree- and fold-level parallelism (if its factor differs by more than 1.25x from the
     mixed cell, the forest and lasso arm gets the boosting families too, before p03b).
   Boosting's threaded price uses the same form as the one-thread model (item 6), fitted
   separately at each k: CPU price at k is `A_k(n, counts)`, and wall likewise, so the factor
   follows composition and width. Forest and lasso (both tasks): `A_1(n, counts) x t_k(n)` for
   CPU and `A_1 x u_k(n)` for wall, `t_k`, `u_k` interpolated in log n from the three mixed
   cells and held flat outside 1k to 30k (unless the composition check adds families, then as
   boosting).
5. **Holdouts (not fitted on; 3 repeats, median, except 90k single).** 90k at widths 106 and
   355 (mixed); 60k at 213 with `q = 0.5`; 60k at 213 all continuous; 3k at 44 all binary at
   prevalence 0.05; 2k at 106 all coded. **Engine designs:** the actual design matrices and
   targets of planned fits dumped from the acceptance witnesses' data (IPSI: the first and last
   node's treatment designs and the last node's outcome design; the first node's outcome design
   with its iterated target taken from the IPSI witness's own first pass, dumped during that run
   and timed after the form is chosen; rare-event survival: one hazard design carrying its
   20-value interval index as a coded column, and one censoring design; the ATE witness's
   outcome design), timed through `fit_learner` with ones weights, 3
   repeats, and compared with the model at the class counts the engine plumbing reports for
   them. Holdouts are read only after the form is chosen.
6. **Model forms (p03b), per (member, task).** Three candidates, all fitted by nonlinear least
   squares on log seconds:
   - (A) additive by class, preferred: `s = exp(f0 + f1 log n) + w^(beta - 1) *
     sum_j w_j exp(g0_j + g1_j log n)` for j in {binary, coded, continuous} (9 parameters).
     It lets each class scale with width at its own rate (review 3, finding 1: binary and
     continuous elasticities 0.12 vs 0.38 for the forest classifier, 0.78 vs 1.04 for boosting).
   - (E) effective width: `log s = log c + a log n + b log W + ab log n log W` with
     `W = w_bin + rho_cod w_cod + rho_cont w_cont`, `rho_j = exp(r0_j + r1_j log n)`.
   - (L) log-linear shares: p03's form plus `d_j q_j + e_j q_j log n` for the coded and
     continuous shares.
   A cell is (rows, width, family or share, prevalence); its value is the median of its repeats;
   cells weigh equally. Starts: (A) from the log-linear fit of each pure family, (E) from
   `rho = 1`, (L) from p03's coefficients; plus 10 random starts from the named seed stream
   `x138-p03b-starts`. A fit converges when `scipy.optimize.least_squares` returns status > 0
   and the Jacobian has full rank; a form that does not converge is excluded for that (member,
   task), never tuned by hand. Selection: leave-one-cell-out RMSE of log seconds; (A) unless
   another form is lower by more than 10% relative; within 10%, (A) over (E) over (L).
   Prevalence then enters as a multiplier `exp(p1 logit(prev))` only if it lowers that RMSE by
   more than 10% relative; at plan time prevalence is the observed share for binary targets and
   0.5 for iterated or continuous targets. Fits below 500 rows or above 90k rows are flagged as
   extrapolated in the statement (as rows beyond 90k already are).
7. **Thread pricing.** The thread count per fit is: `threads_per_fit` when set; at the default,
   for fits an engine runs under `map_parallel`, `thread_share(jobs)` (`utils/parallel.py:198`),
   and for fits it runs in the main process the member's real count (boosting:
   `_openmp_threads(cores)`; forest and lasso: 1). Where the plan record cannot tell the two
   apart, `min(_openmp_threads(cores), max(1, cores // jobs))`, declared in the code. CPU and
   wall are `A_k` at that count (item 4); between measured k, interpolate in log k; above 16, the
   16-thread model times k/16 for CPU (an upper bound for spinning threads) and the 16-thread
   wall, flagged in the statement as extrapolated beyond 16 threads. If the laptop arm cannot
   run, k > 4 is priced the same way from k = 4 (CPU `A_4 x k/4`, wall `A_4`'s), flagged as
   extrapolated beyond 4 threads, and the PR states it. The thread pathology was measured on two
   machines (the cloud VM type and the laptop); the statement says so.
8. **Plan-time counts (plumbing).** `PlanBuilder.build` takes `shape=` beside `width=`: the
   (binary, coded, continuous) counts at the narrowest and widest designs. Each end is priced at
   its own counts; the point at the mean counts over the mean width. Helpers mirror the width
   helpers: `point_widths` -> `point_shape`, `history_widths` -> `history_shape` (via
   `LongitudinalData.history_shape(t)`), and the hand-built widths (e.g.
   `estimators/atmle_result.py`) gain hand-built counts. Constructed columns (treatment,
   censoring and node indicators, one-hot levels) count as binary; coded categoricals, interval
   indices and covariates by distinct values. Screens price at the full design's counts (as
   deviation 4 does for width), with this rule: under (A) with `beta < 1` a screen keeping
   mostly continuous columns can cost more than the full design, so a screened role is priced at
   the fitted model's maximum over designs no wider than the full design with every class count
   at or below the full design's (computed on the class-count lattice at plan time). The two survival engines that pass no width
   (`survival/engine.py:1381`, `survival/longitudinal.py:1877`) stay unpriced as plan.md
   states (their defaults are not the default library). Unit test: every engine that passes
   `width=` also passes `shape=`.
9. **Unknown shape** (only possible where a caller gives width without counts, which the unit
   test forbids for engines): point at all columns continuous; the warning fires on that point
   and states "design shape unknown: X to Y" with the low end the all-binary price / 3. Never
   used in any check: every witness and engine-design holdout asserts that every priced role was
   counted, so each is judged against one point.
10. **Statement.** CPU point/3 to point x 3 around the recalibrated point; wall from the low end
    spread per member by the threaded wall model to the high end. The spread never changes in
    A1. A holdout error above 1.5x ships that (member, task) unpriced (Checks); it does not
    move the spread (no widening to pass).
11. **Not in A1.** Passing `None` for uniform weights would make boosting about 4x cheaper and
    remove most of the thread pathology if predictions stay bit-identical; that changes the
    library's fitting and is part B, with its own bit-identity checks, refitting from p02b's
    plain arm.

## Gate before p02b runs

The survival ledger (p08, serial, 3k): if whole-fit CPU minus member CPU exceeds 10% of whole
CPU, non-fit overhead is outside A1's model. **Outcome (09:25Z): 1.5%; the gate passes.** The
`n_jobs > 1` worker overhead is not covered by this serial ledger; the `n_jobs = 4` witnesses'
whole-fit check against their member groups covers it.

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
  member shares are written in the brief before the run. A fourth witness covers the default
  with process parallelism: discrete survival 8k x 15 rare event at `threads_per_fit=None`,
  `n_jobs = 4`, `OMP_NUM_THREADS` unset. Ledgers record each fit's rows, width and class counts
  (capped distinct count over the X the fit received) and its thread count.
- **Mutations (re-pricings of the same ledgers, no refit):** (a) boosting priced from the plain
  arm; (b) composition removed (under (A): all `g0_j` equal and all `g1_j` equal, `f0` and the
  common `g` refitted; under (E): `rho = 1`; under (L): share terms 0); (c) one-thread model in
  place of the threaded one. **Margin rule, fixed before any witness runs:** after p03b is fitted,
  this thread computes for each mutation and each witness group (and, for (b), the 60k
  all-continuous holdout) the predicted ratio of mutant price to model price at the witness's
  counts (the sum of mutant prices over the sum of model prices across the group's planned
  fits, from the plan record), and writes it into the brief. A mutation is declared on a group
  only where `max(r, 1/r) >= 2.25` (1.5 squared), so it misses by more than 1.5x whatever the
  main model's error inside tolerance; there it must miss. A declared mutation is judged only on
  groups where the main model passed; elsewhere its result is reported as uninformative. (c) can
  be carried only by the IPSI default-threads witness; the brief says so. Groups below 2.25 are listed as "mutation cannot fail
  here", and that cause is stated as untested on that witness. A declared mutation that does not
  miss voids its check: the PR states the cause as untested; no redesign and second look.
- **Unit tests:** class counts per engine (every engine passing `width=`); unknown shape fires on
  the all-continuous point and states its range; thread factor at the default and at
  `threads_per_fit=k`, under `n_jobs` 1, 4 and -1 at the default, and the extrapolation flag above
  the largest measured k; the screen maximum under `beta < 1`; the plan step leaves results and warnings unchanged.
- **Plan-step time:** p06's harness rerun after the change (capped distinct counts).
- **p08 rerun** at 3k on the new head: per group modelled within 1.5x of measured.

## Runs

- p02b grid + plain arm + holdouts (runner, cloud, 4 vCPU, one calibration process at a time;
  estimate 14-20 h). Then the thread arm alone (~4 h). Checkpoints pushed hourly; resume from
  checkpoints after restarts.
- Laptop thread arm k {8, 16} (local study queue, ~2 h, alone on the laptop).
- Engine-design dumps: written by this thread from the witness generators (no learner fits),
  timed in the p02b run; the first-node iterated target comes from the IPSI witness run.
- Acceptance and regression witnesses with ledgers (runner, one at a time, ~10 h).
- **Trim order, fixed now, applied only on wall-clock grounds (the run would exceed 20 h) and
  never after any holdout or witness is read:** (1) the 60k forest holdouts at 2 repeats, not 3;
  (2) the q = 0.75 interior cells at 2k; (3) the 500-row core cells at width 12 (fits below 1k
  rows at widths under 106 are then flagged extrapolated). Execution order: core, interior,
  plain, holdouts. One projection, made when the core grid finishes: elapsed time plus the
  remaining cells priced by the core grid's cost per cell; trim only on that projection. The
  runner writes holdout timings to their results file only, never to the log it reads. Never trimmed: core 30k cells, boosting and lasso holdout
  repeats, engine designs.

## Fitting and pricing rules (review 4, N1 to N9)

- **Bounds (all NLS fits, `least_squares(..., bounds=...)`, trust-region reflective).** (A):
  `f1`, `g1_j` in [0, 2.5]; `beta` in [0.2, 1.5]; `f0`, `g0_j` in [-30, 10]. (E): `r0_j` in
  [-10, 10], `r1_j` in [-1, 1], other slopes [0, 2.5] and intercepts [-30, 10]. (L): as (E) for
  intercept and slopes, share terms in [-10, 10].
- **Starts.** (A): `g0_j`, `g1_j` from the log-linear fit of pure family j; `beta` the median of
  the three pure families' width slopes (clipped to its bounds); `f0 = log(0.5 x the smallest
  cell's seconds)`, `f1 = 0.5`. (E) from `rho = 1`; (L) from p03's coefficients. Plus 10 starts
  uniform within the bounds from `x138-p03b-starts`.
- **Winner and convergence.** The winner is the converged start with the lowest cost. Converged:
  status > 0 and, over the parameters not at a bound, a Jacobian condition number below 1e8. A
  parameter at a bound is reported and counts as fixed (`f0` at its lower bound is the
  no-fixed-cost answer, not a failure). A form with no converged start is excluded for that
  (member, task). Leave-one-cell-out refits start from the full-data winner under the same
  bounds. Threaded `A_k` fits start from `A_1`'s winner.
- **Prevalence.** Form selection uses prevalence-0.5 cells only; then `p1` is fitted on all
  cells with the form fixed, and enters only on the 10% leave-one-cell-out rule.
- **Mutation (b) under (A).** Refitted: `f0`, `f1`, `beta` and the common `g0`, `g1`, under the
  same bounds and starts.
- **Laptop threads (k = 8, 16).** `A_k` for k = 8, 16 is (A) fitted to
  `A_1^cloud(cell) x ratio_laptop(cell)` over the arm's cells, for CPU and for wall. Agreement
  rule, fixed now: the laptop's k = 2 and k = 4 CPU and wall ratios must lie within 1.25x of the
  cloud's, as a median over cells and per family. If they agree, the laptop ratios price 8 and
  16; if not, item 7's fallback from k = 4 prices k > 4 and the PR states that the laptop arm
  disagreed. The statement names the laptop's CPU.
- **Screens.** Under (A) a screened role's price is the maximum over the 7 non-empty corners of
  {0, full count}^3 of class counts, at the priced thread count's `A_k` (exact: the price is
  quasi-convex in each count). Under (E) or (L), the same 7 corners plus the full design; if a
  unit test on a coarse lattice finds a larger interior value, the plan returns to review. Unit
  test: the corner rule against a brute-force lattice at a small width.

## Deviations at implementation (2026-12-09)

1. **No interval-index column in the survival hazard design.** The default discrete survival
   engine (iterated mean) fits censoring and event hazards per interval: there is no pooled
   long-format design, so the "hazard design carrying its 20-value interval index as a coded
   column" in step 5 does not exist. The rare-event survival dumps are what the engine really
   fits: one event-hazard design (`cross_fit_companion`, 3288 x 15, y mean 0.0076) and one
   censoring design (`run_fold`, 7168 x 16, y mean 0.98). Coded-column coverage at the engine
   level comes from the grid's coded family and the 2k x 106 all-coded holdout, both unchanged.
2. **Engine designs dumped by `probes/p09_engine_designs.py`** (plans d8a05c9, tmle pin
   471a051d) into `probes/p02b-designs/`: IPSI treatment first (9000 x 30), treatment last
   (8690 x 52), last-node outcome (8508 x 53, y mean 0.43); rare survival hazard and censoring
   as above; ATE outcome (4500 x 61, regression). The capture fits a stand-in library (logistic
   or ridge) so only designs, not timings, are recorded; timings come from `fit_learner` later.
   The first node's iterated-target design is still dumped during the IPSI witness run.
3. **Witness data defined in `probes/witness_data.py`.** IPSI is the harness longitudinal law
   (n 10k, p 20, 3 nodes, coded categoricals). ATE is an AR(1) (rho 0.3) Gaussian design,
   60 continuous columns, logistic treatment on x1-x3, linear outcome with one interaction,
   `q_bounds="law"`. Survival and rare-event survival copy the harness discrete-survival law at
   n 8k, p 15, 20 intervals, with hazard intercepts -3.0 (observed event rate about 5%) and
   -5.2 (observed 0.64%).

## Notes for part B (from the capture runs)

- IPSI fits each treatment and censoring design twice per fold (once in `run_fold`, once in
  `cross_fit_companion`) with identical x and y, and the last-node outcome three times per fold
  (once per delta) with an identical design. Planned fits: IPSI 3780, rare survival 21600,
  ATE 360. Reusing these fits is a candidate kernel saving for part B; part A prices the fits
  as they run today.
