# X138 plan A1, review 3 (Opus plan reviewer, 2026-12-09)

Reviewed: `plan-a1.md` (revision 3), `plan-a1-review-1.md`, `plan-a1-review-2.md`,
`probes/p08-results.md`, and cleverly-tmle `claude/x138-cost` 471a051d (`learners/_cost.py`,
`_cost_check.py` (`best_wall_hours`, `_openmp_threads`), `_planned_fits.py` (`point_widths`,
`history_widths`), `learners/library.py`, `learners/_fitting.py` (`fit_learner`, `_following`),
`learners/_threads.py` (`thread_limit`), `utils/parallel.py` (`map_parallel`, `thread_share`)).

I ran five micro checks. Scripts are in `/tmp/rv3/`: `comp.py`, `compw.py` and `fitcomp.py` for
composition and form, `thr.py` for threads, `plain.py` for plain against ones, and `anchor.py`
and `budget.py` for the budget. They used sklearn 1.9.1 with every fit through
`fit_learner(..., sample_weight=np.ones(n))`. Single-thread checks ran under
`threadpool_limits(1)`. The machine was idle during the thread check (load about 0.3). Each check
took under 5 minutes, and most used 1 or 2 repeats. Treat the numbers as indicative, not as
calibration.

**Verdict: revise.**
- Revision 3 takes every finding of review 2 (table at the end), and most of the frame is now
  sound.
- But both candidate model forms (E) and (L) share one structural defect that the plan's own grid
  will expose (finding 1). The fix is a third form, declared before data.
- The thread arm's single composition does not carry over to other designs (finding 2).
- These two are design changes to items 4 and 6, so they should be fixed before p02b starts.
- Findings 3 to 6 are bounded fixes. A short fourth look at findings 1 to 6 is enough.

## Findings

### 1. Blocker: (E) and (L) both force one width elasticity on every column class, and the measured elasticities differ by class

**Evidence.** Under (E), a pure family has `log s = log c + (b + ab log n)(log rho_j + log w) + ...`.
Under (L), a share enters only as an additive shift. So under both forms, the slope of log seconds
in log width at fixed rows is the same for all-binary, all-coded and all-continuous designs. The
measurement contradicts that. At 2k rows, widths 12 to 355, one fit per cell (`compw.py`):

| member / task | all-binary s (w 12, 106, 355) | all-continuous s (w 12, 106, 355) | width elasticity, binary vs continuous |
| --- | --- | --- | --- |
| forest / classification | 0.57, 0.62, 0.87 | 1.41, 2.77, 5.17 | 0.12 vs 0.38 |
| boosting / classification | 0.13, 0.51, 1.85 | 0.62, 5.59, 21.2 | 0.78 vs 1.04 |

The physics is additive by class. Boosting's weighted binning is a per-continuous-column cost
(finding 5 shows the weight penalty is zero on binary columns). The classification forest samples
`sqrt(w)` features per split. A binary design has a large fixed per-tree cost that barely grows
with width.

I fitted three forms at fixed rows to these 12 cells by least squares on log seconds
(`fitcomp.py`). Model/measured ratios at the worst cell, with rms of log seconds:

| member / task | (E) | (L) | (A) additive (below) |
| --- | --- | --- | --- |
| forest / classification | 1.51 (rms 0.21) | 1.41 (0.20) | 1.14 (0.07) |
| boosting / classification | 1.46 (0.19) | 1.76 (0.31) | 1.18 (0.08) |

The residuals under (E) and (L) are systematic, not noise:
- **Binary designs.** Narrow ones are priced low, at 0.66 to 0.69 of measured, and wide ones high,
  at 1.1 to 1.4.
- **Continuous designs.** Wide ones are priced low, at 0.69 to 0.78.

That is the in-sample error at one row count. The p02b grid adds the rows axis, and holdouts are
out of sample, so the errors can only grow. The 1.5x holdout tolerance would then be used up by
the form alone. At 2k x 4 widths (`comp.py`, 2 repeats), (E) already misses 1.48x for boosting.

On identifiability and stability, which the task asked about directly:
- **Identifiability.** (E) is identified from the core grid: the pure families at three widths fix
  `a`, `b`, `ab` and each `rho_j(n)`.
- **Conditioning.** It is badly conditioned where `b + ab log n` is small. The forest classifier
  fit gave `b = 0.31` and `rho_cont = exp(3.9) = 48`, so `rho` and `b` trade off along a ridge.
- **Even when converged,** the fit is a compromise between incompatible slopes. It does not
  estimate a stable `rho`.

**Fix.** Add form (A), the additive class form, as a declared candidate and make it the preferred
one:

`s = exp(f0 + f1 log n) + w^(beta - 1) * sum_j w_j exp(g0_j + g1_j log n)`, for j in {binary,
coded, continuous}, fitted by NLS on log seconds.

- **Parameters.** (A) has 9 parameters, or 10 with `beta + beta1 log n`.
- **`beta`** is about 1 for boosting and the regression forest, and about 0.5 for the
  classification forest (`max_features="sqrt"`). Fitted values on my data were 1.07 to 1.21
  for boosting and 0.49 to 0.52 for the forest.
- **Interior shares** come out linear on the raw scale, which review 2's finding 2 measured.
- **Selection rule, fixed before data.** Use leave-one-cell-out RMSE of log seconds over all
  three forms. Choose (A) unless another form is lower by more than 10% relative. If two forms
  are within 10%, (A) wins over (E), and (E) wins over (L).
- **Prevalence** enters after the form, as now, as a multiplier on `s`.
- **Mutation (b) under (A):** all `g0_j` equal and all `g1_j` equal, with `f0` and the common
  `g` refitted.
- **Item 8's screen bound must be rechecked under (A).** With `beta < 1`, a screen that keeps
  mostly continuous columns costs more than the full design. For example, the full design is
  100 columns of which 10 are continuous, and the screen keeps those 10. Then
  `w^(beta-1) sum w_j G_j` is about `0.1 x 10 G_c` for the full design and about
  `0.32 x 10 G_c` for the screen.
  - Declare the screen rule: price a screened role at the fitted model's maximum over designs no
    wider than the full design, holding the class counts at or below the full design's.
  - Or declare that a non-monotone fitted model brings the plan back to review.

### 2. Major: the thread factor measured on the mixed family at width 106 does not transfer to other compositions

**Evidence.** Boosting classification at 2k rows, weighted with ones, with
`threadpool_limits(k)` on an idle 4-core machine (`thr.py`; minimum of 2 runs; the last cell
timed out at 4.8 min):

| width / family | CPU factor k=2 | CPU factor k=4 | wall speedup k=2 | wall speedup k=4 |
| --- | --- | --- | --- | --- |
| 12 all-binary | 1.56 | 4.76 | 1.16 | 0.79 |
| 12 all-continuous | 2.71 | 6.82 | 0.45 | 0.20 |
| 106 all-binary | 2.31 | 3.88 | 0.81 | 0.86 |
| 106 all-continuous | 2.64 | 5.76 | 0.44 | 0.22 |
| 355 all-binary | 1.71 | 2.53 | 1.08 | 1.33 |

Composition and width move the k=4 CPU factor from 2.5x to 6.8x and the wall speedup from 0.2
to 1.33. The mixed family at width 106 (q about 0.2) will give one value in the middle. Applied
to an all-continuous ATE design or a binary-heavy history design, it is off by about 1.5x to 2x
in CPU and up to 3x in wall. That alone uses up the 1.5x group tolerance in exactly the
configuration the plan added at review 2's request.

**Fix.** Make the boosting thread arm cover composition, and price threaded CPU and wall with the
same form as the one-thread model.
- **Boosting:**
  - Families: all-binary, all-continuous and mixed.
  - Widths: {12, 106}, plus 355 mixed.
  - Rows: {1k, 5k, 30k}. Threads: {1, 2, 4}. Repeats: 2. Measure CPU and wall.
  - Fit form (A) separately at k = 2 and k = 4 on this sub-grid. The CPU price at k is
    `A_k(n, counts)`, and wall likewise.
  - Boosting fits are cheap. The largest is 30k x 106 all-continuous at k=4, roughly 300 to
    500 s of CPU.
- **Forest and lasso:** keep the mixed family at width 106. Their `n_jobs` parallelism is over
  trees, folds and penalties, so composition should not move it. State that as an assumption,
  and check it with one all-continuous cell at 5k x 106.
- **Mutation (c)** then removes the threaded form and uses the one-thread form.

### 3. Major: above 4 threads the 4-thread factor under-prices, and the default runs at every core

**Evidence.**
- At the default, boosting runs at `_openmp_threads(cores)`, which is every core
  (`_cost_check.py:_openmp_threads`).
- Item 7 prices k > 4 at the k = 4 factor.
- On continuous columns the CPU factor grows roughly in proportion to k: 2.7x at k=2 and 6.8x at
  k=4, with wall speedup 0.45 and then 0.20, the signature of spinning threads.
- So on a 16-core laptop the point would be several-fold low. The sentence "thread cost measured
  up to 4 threads" does not stop the firing rule from staying silent on an hours-long fit. That
  is a convenient approximation of a different quantity, which `CLAUDE.md` rules out.

**Fix.** Choose one, declared before data:
1. (Preferred.) Run the boosting thread arm also at k = 8 and 16 on a 16-vCPU runner, alone on
   that machine.
2. Price k > 4 as an upper bound: CPU at `t(4) x k / 4` and wall speedup at `v(4)`, flagged as
   extrapolated beyond 4 threads in the statement.

Also state that the thread pathology was measured on one cloud VM type. The SPREAD's factor 2
for hardware was not chosen with a 2x to 7x thread effect in mind.

### 4. Major: at the default with `n_jobs > 1`, the boosting thread count per fit is not `_openmp_threads(cores)`

**Evidence.** `map_parallel` runs each task under
`_with_threads(get_thread_limit(), thread_share(jobs), ...)`. `thread_share` gives
`budget // jobs` native threads per task (`utils/parallel.py:198`). So at
`threads_per_fit=None, n_jobs=4` on 4 cores, a boosting fit inside a worker runs on 1 thread.
Item 7 would price it at 4 threads, which is 2.5x to 6.8x high by finding 2. Fits that an engine
runs in the main process still get every thread.

**Fix.**
- **Item 7.** At the default, `k = thread_share(jobs)` for fits the engine runs under
  `map_parallel`, and `_openmp_threads(cores)` for fits it runs in the main process. Where the
  record cannot tell the two apart, use `min(_openmp_threads(cores), max(1, cores // jobs))`
  and declare it.
- **Unit test.** Add a test of the thread count at the default with `n_jobs = 1`, with
  `n_jobs = 4`, and with `n_jobs = -1`.
- **Acceptance.** No acceptance witness runs `threads_per_fit=None` with `n_jobs > 1`. Either add
  one to the acceptance witnesses (the survival witness at `n_jobs = 4`, `threads_per_fit=None` is
  cheap), or state that combination as untested in the PR.

### 5. Major: mutation (a) can fail to fail on binary-heavy witnesses; declare each mutation's margin before data

**Evidence.** The weight penalty is entirely on continuous columns (`plain.py`, one thread, min
of 2):

| design | boosting ones / none, classification | regression |
| --- | --- | --- |
| all-binary (1k to 10k rows) | 0.72 to 0.96 | 0.57 to 0.85 |
| q = 0.2 | 1.96 to 3.00 | 2.33 to 2.83 |
| all-continuous | 4.79 to 6.07 | 4.62 to 7.10 |

This changes the plan's diagnosis. "All-ones weights" is a cost of the weighted binning of
continuous columns, not of every design. The mutation's effect on a group is about the
plain/ones ratio at that witness's counts.
- **The IPSI history design** is binary treatment and censoring columns plus a few continuous
  covariates, so its ratio may be near 2.
- **The margin.** If the main model sits 1.3x high there, the mutant group ratio is about
  1.3 / 2 = 0.65, which is 1.54x low. Mutation (a) then fails on luck, which is review 2's
  finding 4 again.
- **Mutations (b) and (c)** have the same exposure, though less sharply. Under (b) the refitted
  common intercept sits between the families. For the classification forest, all-continuous
  against all-binary is only 2x to 3x at 2k rows.

**Fix.** Before any witness runs, and after p03b is fitted, compute for each mutation and each
witness group the predicted ratio `mutant price / model price` at the witness's logged-in-advance
counts.
- **Declared groups.** A mutation is declared on a group only if that ratio is at least 2.25
  (1.5 squared), so it misses by more than 1.5x whatever the main model's error inside the
  tolerance.
- **Undeclared groups.** Groups below 2.25 are listed in the brief as "mutation cannot fail here"
  before the run, and the cause is stated as untested on that witness.
- **Mutation (b).** Add the 60k all-continuous holdout to (b)'s group list only if it clears the
  same bar.
- **Who computes it.** The thread computes these ratios and writes them into the brief, so the
  Sonnet runner never decides them.

### 6. Major: the budget is at or over its cap, and the plan has no trim order fixed in advance

**Evidence.** Anchors I timed, single-thread with ones weights, against the current model:

| fit | measured | current model |
| --- | --- | --- |
| forest regression, 5k x 106 all-continuous | 59 s | 14.7 s |
| forest regression, 10k x 106 all-binary | 19.7 s | 35 s |
| boosting classification, 10k x 355 all-continuous | 32 s | 4.0 s |
| lasso classification, 10k x 355 all-continuous | 14 s | 11 s |

Scaled over the declared cells and repeats (`budget.py`, rough exponents: forest regression
`n^1.25 w`), the p02b grid, plain arm and holdouts come to about **14 h**:

| part | estimate |
| --- | --- |
| core forest regression | 4.2 h |
| interior cells | 1.9 h |
| holdouts | 5.6 h |
| everything else | 2.3 h |

- **Holdouts are the largest part.** One forest regression fit at 60k x 213 all-continuous is
  about 2,650 s, and the plan takes 3 repeats of it plus 3 of the q = 0.5 one.
- **Thread arm.** After finding 2 it grows from about 2 h to 3 to 4 h.
- **Witnesses.** The ~8 h is also tight. Serial ledger copies for the `n_jobs = 4` witnesses add
  about 2 h, and the default-threads IPSI witness runs boosting at 4 threads, which is 2.5x to
  6.8x the CPU.

My exponents are rough, plus or minus 50%. But the point estimate sits at the cap, and an
overrun without a declared rule invites trimming after results are seen.

**Fix.**
- **Raise the estimate.** State p02b at 14 to 20 h, the thread arm at about 4 h and the witnesses
  at about 10 h.
- **Declare a trim order now,** applied only on wall-clock grounds and never after any
  holdout or witness is read:
  1. Forest holdouts at 60k: 2 repeats, not 3. Forest repeat noise was 5 to 10% in my runs,
     against up to 40% for boosting.
  2. The q = 0.75 interior cells at 2k.
  3. The 500-row core cells at width 12. Fits below 1k rows are then flagged as extrapolated.
- **Leave alone** the core 30k cells, the boosting and lasso holdout repeats, and the engine
  designs.

### 7. Minor: the earliest node's outcome target in the engine-design dumps needs fits

The last node's outcome target is observed. The first node's iterated (fractional) target is
built from fits at every later node. "No learner fits" (Runs) cannot produce it.

**Fix.** State the source:
- either take it from the IPSI acceptance witness's own run (dump the iterated target on its
  first pass, then time it in p02b's holdout step after the form is chosen);
- or state a surrogate (for example, the last node's fitted mean, clipped to [0, 1]) and label
  the holdout as a surrogate.

### 8. Minor: coded columns span 3 to 32 levels, but the generator draws 3 to 10

Forest cost on a coded column rises with its distinct values, since a column goes constant in a
node more slowly. The interval index reaches 20 values, and the class reaches 32. So the coded
`G` (or `rho`) is extrapolated for 11 to 32 levels.

**Fix.**
- Draw levels log-uniform on {3..32}.
- Add one engine-like holdout: a survival hazard design with its 20-value interval index is
  already in item 5, so state that it carries that index as coded.

### 9. Minor: items a Sonnet runner cannot yet follow mechanically

- **NLS.** State the start values, bounds and multistart:
  - Starts: (A) from the log-linear fit of each pure family; (E) from `rho = 1`.
  - Multistart: 10 random starts from a named seed.
  - Convergence: `least_squares` status above 0 and a non-singular Jacobian. A failed fit
    excludes that form for that (member, task); it is never tuned by hand.
- **Thread arm code path.** Fits run as `with cleverly.learners.thread_limit(k): fit_learner(
  member, x, y, sample_weight=ones, follow_threads=True)`. That is the path that sets OpenMP
  and the forest and lasso `n_jobs` as `threads_per_fit=k` does (`_fitting._following`).
- **Ledgers.** Every logged fit records its class counts, from a capped distinct count over
  the X it received, beside rows and width. p08's ledger records only rows and width, and the
  group check needs the counts.
- **Leave-one-cell-out.** A cell is (rows, width, family or q, prevalence). Its value is the
  median of repeats. The fit is weighted equally per cell.
- **Item 10 against Checks.** Item 10 says the plan comes back to review if holdout errors
  "exceed" the spread. Checks says a failing (member, task) ships unpriced. Say which rule
  governs a holdout error above 1.5x: as written, both apply. The natural reading is to ship
  unpriced, with the spread unchanged.
- **Survival gate.** It is still pending in `p08-results.md`. The brief must not start p02b
  until the thread records the gate's outcome.

### 10. Minor: the main-cause wording should follow finding 5

The "Why" section says boosting is "about 4x low on every engine". By `plain.py`, the factor runs
from about 0.6x to 1x on binary columns to 5x to 7x on continuous columns. State it as a cost per
continuous column. That also explains why the ATE witness passed and the LTMLE witness, with 8x
on boosting, did not.

## Review 2, finding by finding

| R2 | addressed in revision 3? |
| --- | --- |
| 1 threads at the default (blocker) | yes in structure (items 4, 7; default-threads IPSI witness; wall from `v`). New problems: composition dependence (finding 2), k > 4 (finding 3), `n_jobs > 1` (finding 4) |
| 2 composition form | yes as asked: (E) declared, interior q added, q = 0.5 holdout added. But (E) itself is misspecified (finding 1) |
| 3 low-cardinality class | yes: three classes, coded family at every core cell, 2k x 106 coded holdout. Level range is narrow (finding 8) |
| 4 mutations | yes: per-group ledgers, (a), (b), plus (c), shares predicted beforehand. The margin rule is missing (finding 5) |
| 5 engine designs | yes. Source of the iterated target unstated (finding 7) |
| 6 unknown shape | yes (item 9), excluded from every check |
| 7 plumbing | yes: `shape=` beside `width=`, `point_shape` and `history_shape`, hand-built counts, a unit test over every engine passing `width=`, p06 rerun with capped counts |
| 8 failure outcomes | yes, plus the survival gate. The item 10 conflict is minor (finding 9) |
| 9 brief | mostly. Remaining gaps are in finding 9 |
| 10 repeats, small rows, prevalence | yes: 3 repeats and the median, 500 rows, prevalence known at plan time |
| 11 wall check | yes: the default-threads witness wall is checked against the low end |

## Summary of required changes before p02b

1. Add the additive class form (A) and make it preferred, with the declared selection, start and
   convergence rules, and redefine mutation (b) and the screen bound under it.
2. Boosting thread arm over the three families and two widths. Thread pricing by form, not by one
   factor per (member, k, n).
3. Measure 8 and 16 threads, or price k > 4 as a declared upper bound.
4. Default thread count per fit under `n_jobs > 1` is `thread_share(jobs)`, with a unit test and
   a witness or a stated gap.
5. Each mutation declared only on groups whose predicted mutant ratio is at least 2.25, with the
   list written before the run.
6. Realistic budget and a trim order fixed in advance.
