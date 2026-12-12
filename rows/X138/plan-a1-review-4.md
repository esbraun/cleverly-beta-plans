# X138 plan A1, review 4 (Opus plan reviewer, short, 2026-12-09)

Reviewed: `plan-a1.md` revision 4 against review 3 (`plan-a1-review-3.md`), with reviews 1 and 2
and `probes/p08-results.md` as context. Code: cleverly-tmle `claude/x138-cost` 471a051d
(`_cost_check._openmp_threads`, `utils/parallel.py` (`map_parallel`, `thread_share`,
`_with_threads`), `survival/_chunked.py`, `learners/library.py`), and the audit harness's mixed
generator (`external-review/library-audit-2026-12-06/harness/data.py`), which p02 and the plan's
"mixed" family use.

I ran two checks, with scripts in `/tmp/rv4/`:
- `thr_coded.py`: boosting classification at 2k x 106, ones weights, `threadpool_limits(k)`,
  idle 4 cores, the lower-CPU run of 2.
- `afit.py`: form (A) fitted with `scipy.optimize.least_squares` to a synthetic core grid whose
  truth has no fixed term.

**Verdict: approve with fixes.** Revision 4 takes all ten findings of review 3 (table below). Six
new problems remain:
- One blocker: the mutation margin rule is one-sided, so mutations (a) and (c) can never be
  declared.
- Four majors: three gaps the mechanical runner would hit, and one unchecked cross-machine
  transfer.
- One minor-to-major: the screen rule covers only one form.

Each has a stated fix that changes no grid cell except one cheap thread-arm family (N2). If the
fixes go into the plan as written before p02b starts, no fifth review is needed.

## Review 3, finding by finding

| R3 | addressed in revision 4? |
| --- | --- |
| 1 additive class form (blocker) | yes: (A) declared and preferred, 9 parameters, selection by leave-one-cell-out RMSE with the 10% rule and order (A) > (E) > (L), mutation (b) under (A), screen maximum under `beta < 1`. New: NLS degeneracy (N1), and the screen rule covers (A) only (N6) |
| 2 thread factor by composition | yes for boosting: three families, `A_k` per k, CPU and wall. New: no coded family, so `A_k` is unidentified (N2). Forest and lasso cannot carry a 9-parameter `A_k` (N3) |
| 3 above 4 threads | yes: a laptop arm at 8 and 16 threads, a declared upper-bound fallback from k = 4, both machines named in the statement. New: the transfer between machines is not checked (N5) |
| 4 thread count under `n_jobs > 1` | yes: item 7 matches the code (`_with_threads` gives a task `thread_share(jobs)` on a thread backend, and joblib's per-worker cap `cpus // jobs`, which is the same number when `OMP_NUM_THREADS` is unset, on a process backend). There is a unit test at `n_jobs` 1, 4 and -1, and a fourth witness at the default with `n_jobs = 4` |
| 5 mutation margins | yes in structure: the 2.25 bar, a list written before the run, computed by the thread. New: one-sided (N4) |
| 6 budget and trim order | yes: 14 to 20 h, about 4 h, about 10 h, and the trim order with a never-trim list. Minor gaps (N7) |
| 7 iterated target | yes: dumped from the IPSI witness's first pass and timed after the form is chosen |
| 8 coded levels | yes: log-uniform on {3..32}, and the hazard holdout carries its 20-value index as coded |
| 9 runner gaps | mostly. Thread code path, ledger counts, the cell definition, item 10 against Checks (now ship unpriced, spread unchanged) and the gate outcome are all done. NLS bounds, rank tolerance and choice among multistarts are still missing (N1) |
| 10 main-cause wording | yes ("a cost per continuous column", with 0.6x to 1x up to 5x to 7x) |

## New findings

### N4. Blocker: the margin rule declares only mutants that are dearer than the model, but (a) and (c) make the model cheaper

"A mutation is declared on a group only where that ratio is at least 2.25", where the ratio is
mutant price over model price.
- **Mutation (a)** prices boosting from the plain arm. Plain is cheaper than ones weights
  wherever continuous columns exist (review 3, finding 5), so its ratio is below 1 and never
  reaches 2.25.
- **Mutation (c)** puts the one-thread model in place of the threaded one. Threaded CPU is
  higher, so its ratio is also below 1.
- **Mutation (b)** can go either way, depending on the group.

Read literally, the Sonnet runner declares (a) and (c) on no group. Both controls are then voided
by construction, and the brief records "mutation cannot fail here" everywhere.

**Fix.**
- **Two-sided bar.** Declare a mutation on a group where `max(r, 1/r) >= 2.25`, with
  `r = mutant / model`. The argument is symmetric: if measured/model lies in [1/1.5, 1.5] and
  `r <= 1/2.25`, then measured/mutant is at least 1.5.
- **Pass on the main model first.** Judge a declared mutation only on groups where the main model
  passed. If the main model's group failed, the 1.5x premise of the bar does not hold, and that
  group's mutation result is reported as uninformative, not as a pass or a fail.
- **The group's ratio.** Compute it as the sum of mutant prices over the sum of model prices
  across the group's planned fits, from the plan record. Do not use a single representative
  count.
- **Expected reach of (c).** Only the IPSI default-threads witness can carry (c). The fourth
  witness runs 1 thread per worker fit at `n_jobs = 4` on 4 cores, and the rest run at
  `threads_per_fit = 1`. State that in the brief.

### N1. Major: form (A)'s fixed term is degenerate when a member has none, and the convergence rule then gives an arbitrary verdict

In `afit.py` the truth is lasso-like, with no fixed term and `beta = 1`. Fitting (A) to the core
grid layout (6 rows x 3 widths x 4 families, noise sd 0.05) from five starts gave:
- **Same fit, different verdicts.** Every start returned status 2 at the same cost (0.073).
  Some ended at `f0 = 164, f1 = -27`, where `matrix_rank(jac)` was 9 at a singular-value ratio of
  1e-11. Others ended at `f0 = -29, f1 = -9`, with rank 7.
  - So "full rank" passes or fails the same fit depending on the start.
  - The `f0 = 164, f1 = -27` solution prices a 100-row fit at `exp(40)` seconds. The plan only
    flags fits below 500 rows as extrapolated. It still prices them.
- **A local minimum.** One random start stopped at cost 79.6 with `beta = -1.3`, and its status
  was also 2.
- **No choice rule.** The plan does not say which converged start wins, how leave-one-cell-out
  refits start, or what distribution the 10 random starts are drawn from. Review 3 asked for
  bounds, and they are still missing.

**Fix.** Declare the following before the data comes in.
- **Bounds.**

  | parameters | range |
  | --- | --- |
  | `f1`, `g1_j` | [0, 2.5] |
  | `beta` | [0.2, 1.5] |
  | `f0`, `g0_j` | [-30, 10] |

  `least_squares(..., bounds=...)` uses the trust-region reflective method.
- **Random starts.** Draw them uniform within the bounds from `x138-p03b-starts`.
- **Starts for (A).** Set `g0_j` and `g1_j` from the log-linear fit of pure family j. Set `beta`
  to the median of the three families' width slopes. Set `f0` to log(0.5 x the smallest cell's
  seconds) and `f1 = 0.5`.
- **The winner.** It is the converged start with the lowest cost.
- **Convergence.** Status > 0 and, over the parameters not at a bound, a Jacobian condition
  number below 1e8. A parameter at a bound is reported and counts as fixed. "At the lower bound
  of `f0`" is the legitimate no-fixed-term answer, not a failure.
- **Leave-one-cell-out refits.** Start each from the full-data winner, under the same bounds.
- **The same rules for (E) and (L).** For (E), bound `r0_j` to [-10, 10] and `r1_j` to [-1, 1].
- **The thread `A_k` fits** use the same rules, starting from `A_1`'s winner.

### N2. Major: the boosting thread arm has no coded columns, so `A_k`'s coded terms are unidentified, and coded threading behaves like neither other class

The thread arm's families are all-binary, all-continuous and mixed. "Mixed" is p02's generator,
which one-hot encodes every categorical, so it holds no coded columns at all (`harness/data.py`,
`p02_calibrate.design`).
- **Unidentified terms.** `g0_cod` and `g1_cod` at k = 2, 4, 8 and 16 are then unidentified.
  Under item 6's own rank rule, (A) "does not converge" at every k > 1, and threaded boosting has
  no priced form.
- **Coded columns thread differently.** Tying them to either class would be wrong.
  `thr_coded.py` at 2k x 106:

| family | CPU factor k=2 | CPU factor k=4 | wall speedup k=2 | wall speedup k=4 |
| --- | --- | --- | --- | --- |
| all-coded (3 to 32 levels) | 1.28 | 2.19 | 1.48 | 1.57 |
| all-binary | 1.62 | 2.50 | 1.17 | 1.36 |
| all-continuous | 2.70 | 5.55 | 0.43 | 0.23 |

Longitudinal and survival designs carry coded columns (interval index, categorical codes).

**Fix.**
- Add the all-coded family at widths {12, 106} x rows {1k, 5k, 30k} to the boosting thread arm
  at every k, including the laptop arm.
- Cost: the cells are cheap. All-coded 2k x 106 at k = 4 is 2 s of CPU, so this adds well under
  an hour.

### N3. Major: "the same form, fitted separately at each k" cannot apply to forest and lasso

The forest and lasso thread arm has 3 mixed cells plus one all-continuous cell per k. A
9-parameter `A_k` cannot be fitted to 4 cells, so the runner meets a rule it cannot carry out.

**Fix.** State the forest and lasso rule.
- **Price.** The threaded price is `A_1(n, counts) x t_k(n)` for CPU and `A_1 x u_k(n)` for wall.
  `t_k` and `u_k` are interpolated in log n from the three mixed cells, and held flat outside
  1k to 30k.
- **The composition check.** It stays as written: if the 5k x 106 all-continuous factor differs
  by more than 1.25x, the boosting families are added before p03b and `A_k` is fitted as for
  boosting.
- **Tasks.** Say that both tasks are measured.

### N5. Major: the laptop ratios are carried to the cloud model without any check that the two machines agree

Taking k = 8 and 16 as ratios to the laptop's own k = 1 cancels the machines' single-thread
speeds, which is the right construction. But it assumes that the threaded-to-serial ratio does
not depend on the machine.
- **Why it may not hold.** Spinning-thread overhead depends on core count, SMT, hybrid P/E cores,
  turbo and memory bandwidth. A 16-thread laptop is likely 8 physical cores with SMT, and its CPU
  seconds on SMT siblings are not cloud vCPU seconds.
- **Where it shows.** Interpolating in log k between the cloud's k = 4 and the laptop's k = 8
  splices two machines at the joint.
- **Construction left unstated.** The plan never says how ratios become `A_8` and `A_16`.

**Fix.**
- **Overlap check.** Run the laptop arm at k = {1, 2, 4, 8, 16}, not only {8, 16}, on the same
  cells.
- **Construction.** `A_k` for k = 8 and 16 is (A) fitted to `A_1^cloud(cell) x
  ratio_laptop(cell)` over the cells, for CPU and for wall.
- **Agreement rule.** Declare it before the run: the laptop's k = 2 and k = 4 CPU and wall ratios
  must lie within 1.25x of the cloud's, as a median over cells and per family.
  - If they agree, use the laptop ratios at 8 and 16.
  - If they do not, item 7's fallback from k = 4 (CPU `A_4 x k/4`, wall `A_4`'s) prices k > 4,
    and the PR states that the laptop arm disagreed.
- **Record.** Store the laptop's `lscpu` (physical cores, SMT, model) with the results, and name
  it in the statement.

### N6. Minor-to-major: the screen rule is stated for (A) with `beta < 1` only, and the lattice search is unbounded at plan time

- **(L) can also be non-monotone.** A screen that keeps only continuous columns raises `q_cont`
  to 1 and adds `d_cont`.
- **(E) is non-monotone** wherever `b + ab log n <= 0`.
- **Lattice size.** Enumerating the class-count lattice at width 355 is up to about 10^6 points
  per role. p06 measures plan-step time.
- **Under (A) only the corners matter.** With other counts fixed, the price is
  `(S0 + c G)/(w0 + c)^(1 - beta)` plus the fixed term. Its derivative in c has the sign of
  `w0 G - (1 - beta) S0 + beta c G`, which rises in c. So the price is quasi-convex in each class
  count, and its maximum over the box sits at a corner of {0, full}^3.

**Fix.**
- **Under (A).** A screened role's price is the maximum over the 7 non-empty corners
  {0, full count}^3. This is exact, takes 7 evaluations, and is computed at the priced thread
  count's `A_k` (each k has its own `beta`). With `beta >= 1` the full design is the maximum.
- **Under (E) or (L).** If either is selected for a (member, task), evaluate the same 7 corners
  plus the full design. If an interior lattice check shows a larger value (unit test on a coarse
  lattice), the plan returns to review.
- **Unit test.** It covers the corner rule against a brute-force lattice at a small width.

## Minor

### N7. Trim order

- **Item (3) contradicts itself.** Removing the 500-row cells at width 12 leaves 500-row cells at
  widths 106 and 355, so "fits below 1k rows are then flagged extrapolated" is wrong. Say "fits
  below 1k rows at widths under 106".
- **No decision point.** Declare the execution order: core, interior, plain, holdouts. Declare
  one projection, made when the core grid finishes: elapsed time plus the remaining cells priced
  by the core-grid cost per cell. Trim only on that projection.
- **Holdout timings are not to be seen.** The runner must not print holdout timings to the log
  it reads.

### N8. Mutation (b) under (A)

Say which parameters are refitted: `f0`, `f1`, `beta` and the common `g0` and `g1`. All are
fitted under the same bounds and starts as N1.

### N9. Prevalence cells and form selection

Say whether the 0.05-prevalence cells enter form selection. The recommendation is to select on
prevalence-0.5 cells, then fit `p1` on all cells. As written, those cells sit in the
leave-one-cell-out set before prevalence exists in the model.

## Sonnet-runner check

With N1 to N6 applied, every step is mechanical:
- fixed cells and seeds;
- declared bounds, starts, winner and convergence rules;
- fixed selection thresholds;
- a fixed laptop agreement rule;
- a two-sided margin list computed by the thread;
- a trim projection at one point.

Without N1, N2 and N4, the runner would meet three rules that, followed literally, give no
priced threaded boosting, an arbitrary form verdict, and no testable mutations (a) or (c).
