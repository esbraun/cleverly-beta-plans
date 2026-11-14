# X106 part E comparison plan: adaptive TMLE working-model selection

Rev 2, 2026-11-14, cloud thread "Speed up adaptive TMLE model selection" (r8p41x). Rev 2 adopts
the [design review](design-review.md) findings 1 to 9 and 11 to 16 and answers finding 10 in
section 9; rev 2.1 adopts the re-review's R1 to R6 and records R7 (section 9), and the
re-check's N1 to N4. The finding
numbers are cited where each change lands. Earlier revisions are in this file's git history. Follows the
[review procedure](../../../external-review/scaling-assessment-2026-11-14/review-procedure.md)
and section 2 of the [X106 plan](../plan.md) (rev 3, plans #649). Terms are used as those files
define them. Design review goes in `design-review.md` beside this file; no acceptance run starts
before it reads READY.

## 1. Entry point, configurations, baseline and diagnosis

- **Public entry point.** `CausalStudy(frame, design=TrialWithExternalData(...)).identify(TrialATE(...)).estimate("atmle", ...)`,
  that is `AdaptiveTMLEMethod` through `atmle_result.fit_trial_effect` and
  `estimators/atmle.py::fit_adaptive_tmle`. Both forms (`form="cv"`, the default, and
  `form="pooled"`) call the changed function, through `_select` (`atmle.py:2011-2060`).
- **Changed code (locators at baseline `ace81996`).** `_RLoss` (`atmle.py:191-290`: `__init__`,
  `coefficients` `:249`, `kkt` `:258`, `solve` `:278`) and `select_working_model`
  (`:573-648`). The public helpers `penalty_grid`, `lasso_solutions` and `kkt_residual` keep
  their signatures and outputs.
- **Baseline revision.** cleverly-tmle main at the commit the part branch is cut from, currently
  `ace81996` (main is frozen for release PR #673). If main later changes `estimators/atmle.py`
  or `_working_basis.py`, the branch rebases and the acceptance runs use the new merge base;
  every stage record names both SHAs.
- **Diagnosed bottleneck.** The assessment's 100k profile
  ([`profile-atmle-100000.txt`](../../../external-review/scaling-assessment-2026-11-14/estimators/profile-atmle-100000.txt),
  62.5 s profiled): 3,024 `coefficients` calls 36.1 s, 3,024 `kkt` calls 8.0 s,
  `select_working_model` self time 6.8 s, `_lasso` 2.1 s cumulative. Source reading:
  - `select_working_model` re-slices `basis[held]`, `multiplier[held]` and `response[held]` with
    a boolean mask for every penalty of the 100-value grid (`:620`), copying an
    `(n_held, J)` matrix 100 times per inner fold.
  - `coefficients` evaluates `self.x[:, self.usable]`, a fancy-index copy of an `(n, J)` matrix,
    on every call (`:254`), once per penalty per fold.
  - `solve` computes `kkt` (two `(n, J)` matrix-vector products) for every solution, but
    `select_working_model` reads the KKT residual of only one: the final solution at the chosen
    penalty (`:622`). The fold solutions' and the intermediate full-path solutions' residuals
    are discarded.
- **Exploratory check (not acceptance evidence).** On this thread's cloud machine at threads 1,
  the six `select_working_model` calls captured from the assessment's 100k fixture
  (`(66,666, 31)` effect and `(66,666, 62)` bias dictionaries, 5 inner folds) took 55.2 s at
  baseline and 8.6 s with the three changes of section 2 prototyped, with `risk`, `coef`, `kkt`
  and `grid` bitwise equal on all six. Post-change profile of one bias call (2.74 s): `_RLoss`
  construction 1.34 s (six per call), `coefficients` 0.70 s, the solver 0.22 s.
- **Pooled form (finding 15).** A baseline profile of cell P at 100k (same machine, threads 1):
  31.0 s fit, of which `select_working_model` (two calls) 29.2 s, 94%.

## 2. Components

### E1 (mode E, bitwise): remove repeated copies and unread KKT residuals

1. `select_working_model` slices each inner fold's held rows (`basis`, `multiplier`,
   `response`) once, before the penalty loop, and scores every penalty against those slices with
   the same expression, `float(np.sum((response_h - multiplier_h * (basis_h @ coef)) ** 2))`.
2. `_RLoss.xu` is a `functools.cached_property` returning `self.x[:, self.usable]`, built on
   the first `coefficients` call and reused after it (finding 2). It is the same copy the
   baseline makes per call: same values, dtype and strides (NumPy returns this fancy index
   F-ordered, finding 6), so the matrix-vector product sees identical operands. Built lazily,
   the full-row problem holds no copy while the fold problems are solved. Each fold's problem
   and held slices are released (`del`) before the next fold's problem is built.
3. `_RLoss` gains a method `path(grid)` (the class is private) that returns the coefficient vectors along the grid
   (the warm-started loop of today's `solve`, unchanged). `solve` becomes `path` plus one `kkt`
   per solution, so `lasso_solutions` returns what it returns today. `select_working_model`
   uses `path` for the folds and for the final full-row path to the chosen index, and computes
   `kkt` once, for the last solution, before the unchanged acceptance test
   `solution.kkt <= problem.tolerance()`.

**Arithmetic.** Every float that feeds a comparison (`risk == risk.min()`, the KKT acceptance,
the solver's own slack tests) is produced by the same operations on the same operands in the same
order, so E1 takes route (a) of plan section 2.1 M1: bitwise. The warm-start state (`standardized`)
evolves exactly as today; computing `kkt` never touched it. No RNG is consumed anywhere on this path. Assumption (finding 13): the locked scipy-openblas
GEMV result depends on the operands' dimensions, layout and values, not on their alignment,
which differs between a stored and a fresh copy. The evidence replays of section 5 check it on
real inputs; a mismatch there sends E1 to the M1 (b) contract and the 2.4 replay.

**Expected effect.** Time: removes `100 * folds` held-slice copies and `~100 * (folds + 1)`
`(n, J)` column copies and `(n, J)` KKT products per selection call. Memory (finding 2): the
fold problem's `xu` lives through its fold's penalty loop instead of per call, beside that
fold's held slices; the full-row problem builds its `xu` only for the final path, after the last
fold's state is released. The peak falls: `tracemalloc` peaks of one call are 6.2 copies of the
dictionary (`8 * n * J` bytes) against 8.6 at baseline on a 4,000 by 40 fixture, and 191 MiB
against 268 MiB on the captured 100k bias call (the baseline peak sat in the per-solution KKT
products). An `xu` built with the full-row problem reads 7.1 copies.

**What remains expensive.** Per penalty, `coefficients` still does one `(n, |usable|)`
matrix-vector product and the held scoring one `(n_held, J)` product: `O(n * J)` per penalty,
`O(100 * folds * n * J)` per call. Each `_RLoss` still builds `x`, `z`, the weighted centring and
scale and a QR of the unpenalized columns (`O(n * J)` plus `O(n * k^2)`), now the largest single
cost. The dictionary build (`_working_basis.py`) and nuisance fits are unchanged. `J` grows as
`p^2` with the default dictionary, so wide adjustment sets stay costly.

**Rejected alternatives for E1**, each because it changes summation order on a float that feeds
`risk == risk.min()` or the KKT test:

- sufficient-statistic held scoring (`r'r - 2 c'B'(m r) + c'(B' diag(m^2) B) c`): changes order
  and adds cancellation, so near-ties in risk can flip;
- batched GEMM over all penalties of a fold (`basis_h @ coefs`): a different BLAS kernel than
  GEMV, not bitwise;
- `coefficients` through `Q'r - (Q'X_u) c_u` or `kkt` through a cached Gram: different order;
- reordering rows so folds are contiguous: changes every sum's order.

Any of these would need the M1 (b) contract and the 2.4 replay. None is proposed; if the post-E1
profile still shows a material `O(n * J)` cost, a later revision of this plan may propose one
under that contract.

### E2 (mode E, conditional): compiled lasso solver

Evaluated only if the post-E1 profile of cell A or cell W at 100k (section 3) attributes at
least 20% of the profiled fit's cumulative time to `_lasso` (finding 11). cProfile inflates
Python-heavy `_feature_sign` relative to BLAS, so the rule screens; it does not measure. Otherwise E2's verdict is "not pursued: solver
not material", with the profile in the evidence directory. If the condition is met, this plan
gains a revision for E2 and goes back to design review before any work on it. Known constraint
for that revision: scikit-learn's `lasso_path` / `enet_path` coordinate descent stops at a
duality-gap tolerance, not at the exact-solve `1e-12` KKT slack of `_slack`, so it cannot be
bitwise; it would need the M1 (b) contract, the 2.4 replay over the adaptive-TMLE studies, and an
exact support polish to keep today's acceptance contract.

## 3. Fixtures and cells

All cells use the assessment's fixture (`probe.py` case `atmle`, seed 20261114): four normal
covariates, binary `A` and `Y`, `S ~ Bernoulli(0.4)`, `TrialATE(population="trial")`,
`outcome_learner=GLM(family="binomial")`, `treatment_learner=LogisticRegression(max_iter=1000)`,
`n_folds=3`, `random_state=20261114`, default working basis, default inner folds. Threads 1
(`OMP`, `OPENBLAS`, `MKL`, `VECLIB`, `NUMEXPR`).

| cell | variation (stress dimension) | n ladder | acceptance |
| --- | --- | --- | --- |
| A | the assessment fixture, `form="cv"` | 10k (small-data control), 100k, 300k, 1m | 100k, 300k, 1m: primary; 10k: nonregression |
| W | dictionary width: eight covariates (`W5`..`W8` normal, no effect), same law otherwise | 100k | primary |
| P | `form="pooled"` (one selection pass on all rows) | 100k | primary |
| D | difficult case: outcome intercept -4.0 (about 2% events) and a fifth covariate `W5 = W1 + 0.01 * N(0, 1)` | 100k | nonregression and semantics only |

Cell D (finding 12, R3) exercises a rare outcome and a near-collinear dictionary, where the
solver works hardest: a diagnostic capture (`capture_calls.py`, never timed) at 100k recorded
2,393 events, dictionaries of 41 and 82 columns, 3,049 `_lasso` calls and 1 coordinate-descent
fallback. It is judged by the bitwise contract, the memory limit and the wall limit of the
small-data control (upper 95% bound of the candidate-over-baseline ratio at most 1.10, or the
mean difference within 0.05 s), with its own 5-pair pilot and the 10k count rule; no gain is
required. Cell W stresses `J` (the default dictionary's linear, hinge and pairwise columns, about 80
effect and 160 bias columns at `p = 8`; the exact widths are recorded). Inner fold count,
`controls_only` external data, `force_arm` and the KKT-refusal path are covered by the bitwise
witnesses of section 5, not by timing cells: E1's work saving scales with folds, but no timing
claim is made for them. Outer `n_folds` other than 3, inner fold counts other than the default,
`controls_only` and `force_arm` are unmeasured exclusions of the acceptance scope. Every record
holds `n`, the trial and external counts, the event count, the selection rows of each fold and
the dictionary width of each selection call.

## 4. Measurement and acceptance limits

- **Harness.** A copy of the assessment's `probe.py`/`run_bounded.py` pattern in
  `rows/X106/E/evidence/<date>/`: one fresh subprocess per run, flushed JSON stage markers
  (`import`, `fixture`, `fit` start and end, `extract`), the `estimate` call timed with
  `perf_counter`. Each record writes `cleverly.__file__`, the arm worktree's `git rev-parse HEAD`,
  library versions, `nproc`, thread variables, `threadpoolctl.threadpool_info()` and the sentinel
  `hasattr(atmle._RLoss, "path")` (false at baseline, true at candidate). The run refuses
  itself (finding 1) when the imported path is not under its arm's worktree, the worktree is
  dirty (`git status --porcelain --untracked-files=no` non-empty), the SHA-256 of the imported
  `atmle.py` differs from `git show HEAD:src/cleverly/estimators/atmle.py`, or the sentinel does
  not match the arm. The scripts are `probe_e.py` (one run) and `compare.py` (pairs, guard,
  summary, sizing) in `rows/X106/E/evidence/2026-11-14/`. Each pair also compares a SHA-256 of
  both arms' public outputs (estimate, SE, influence curve, each selection's columns, risks and
  penalty, passes, convergence, fluctuation epsilons).
- **Isolation.** Baseline and candidate worktrees; each subprocess sets
  `PYTHONPATH=<arm worktree>/src` in the one venv built by `uv sync --locked --extra all`.
- **Memory (findings 3, 5; R1).** After `fixture`, the run reads `VmHWM` (the pre-fit peak),
  resets the high-water mark by writing `5` to `/proc/self/clear_refs`, and reads `VmRSS`; it
  refuses itself if `VmHWM` then exceeds `VmRSS` by more than 4 MiB (the reset did not take).
  After `fit` it reads `VmHWM`. The fit stage's incremental peak is `VmHWM - VmRSS` (labelled
  incremental), reported beside the fit stage's absolute peak and the whole-process peak, the
  larger of the pre-fit and post-fit `VmHWM` readings (the reset also clears `ru_maxrss` on
  this kernel, so `ru_maxrss` is not used).
  **Budgets and guard:** a poller in `compare.py` reads `VmRSS` over the child's process tree
  every 0.5 s and kills it above the budget, recorded as memory-guarded, a censored
  observation: 4 GiB at 10k, 6 GiB at 100k (cells A, P, D, W), 12 GiB at 300k and 1m. Wall
  budgets per process (R6): 5 min at 10k, 10 min at 100k (cell W 20 min), 30 min at 300k,
  60 min at 1m. The
  assessment's 686 MiB at 100k scales to about 6.7 GiB at 1m, under the 12 GiB budget on the
  16 GiB machine.
- **Order and count.** Alternating ABAB pairs, baseline first in odd pairs and candidate first
  in even pairs. A pilot of 5 pairs per cell at its first n (cell A at 100k and at 10k, W, P) sets
  the acceptance count n by the plan's formula (`t(0.975, n-1) * s_80 / sqrt(n) <=
  (log(pilot ratio) - log(threshold)) / 2`, at least 7, REVISE above 30). Cell A at 300k and 1m
  uses the count from its 100k pilot. Pilot pairs do not count toward n.
- **Summary.** `compare.py summary --gain T` prints, per cell, the paired ratio and its 95% bounds
  for wall time, the incremental fit-stage peak, the absolute fit-stage peak and the
  whole-process peak, the mean-difference bounds, and pass or fail for the gain, the wall limit
  and the memory limit (R2), plus whether every pair's output hashes matched.
- **Primary gain.** Wall time of the `estimate` call: the lower 95% bound of the mean paired log
  ratio (baseline over candidate) at least `log(2.0)` for cells A (100k, 300k, 1m), W and P.
  Basis: selection is about 90% of cell A's baseline fit (assessment profile) and 94% of cell
  P's (section 1), and the prototype cut selection time about 6-fold, which predicts a fit ratio
  near 4 (finding 15: P's threshold rises from rev 1's 1.5 to 2.0 on this profile, before any
  pilot).
- **Small data.** Cell A at 10k: the upper 95% bound of the paired wall ratio (candidate over
  baseline) at most 1.10. Its count (finding 14): the smallest n of at least 7 with
  `t(0.975, n-1) * s_80 / sqrt(n) <= (log 1.10 - log r) / 2`, `r` the 10k pilot ratio candidate
  over baseline; a pilot `r` at or above 1.10 is REVISE. Floor: the limit also passes when the
  upper 95% bound of the mean paired difference (candidate minus baseline) is at most 0.05 s.
- **Memory limit.** Every cell: the incremental fit-stage peak, judged on the upper 95% t-bound
  of the mean paired log ratio (candidate over baseline), at most `log 1.05`; or, as the floor,
  the upper 95% bound of the mean paired difference at most 20 MiB. Whole-process and absolute
  fit-stage peaks are reported (finding 5).
- **Failures.** Every run of both arms ends with the same status. In cell D only, a refusal
  recorded identically in both arms (its message is in the output hash) is consistent with the
  bitwise contract and counts as a matched pair (R3). In cells A, W and P the baseline completes
  today, so any refusal fails the cell (N1). Any other error, a refusal in one arm only, a
  timeout or a memory-guarded run is recorded and fails the cell. The summary's cell verdict
  requires every pair matched with equal output hashes plus the cell's limits (N2); where an
  incremental peak is 0 the 20 MiB floor alone judges memory (N3). Per-process budgets: 10 min at 100k (cell W 20 min),
  30 min at 300k, 60 min at 1m. A baseline 1m run that hits its budget is a budget stop: that
  cell then reports candidate capacity only and gives no ratio, and the claim at 1m is limited to
  completion.
- **Machine.** The cloud machine class of the assessment (4-core quota, about 16 GiB). Cells A
  10k and 100k, W, P and D run in this thread if the pilot projects each under 90 minutes
  (finding 16: cell W may take 150 to 250 s per baseline run); a cell projected past 90 minutes
  goes to the runner thread. Cell A at 300k and 1m (about
  7 pairs at roughly 13 min per 1m pair) exceeds 90 minutes, so it goes to a run-only runner
  thread (Sonnet medium, foreground polling, resume per completed pair) with a mechanical brief.
- **Profile.** One separate profiled candidate run of cells A and W at 100k for the E2 rule;
  profiled times are not used as latency.
- **Pilot-count rule for the gain** (plan 2.2), as `compare.py needed` computes it: the smallest
  n of at least 7 with `t(0.975, n-1) * s_80 / sqrt(n) <= (log r - log 2.0) / 2`, `r` the pilot
  ratio baseline over candidate and `s_80` the upper 80% bound of the pilot SD of paired log
  ratios; REVISE above 30 or when `r <= 2.0`.

## 5. Semantics and witnesses

Numerical contract: **bitwise** for every output of `select_working_model` (`penalty`,
`selected`, `coef`, `grid`, `risk`, `kkt`), for `lasso_solutions` (every solution's `penalty`,
`coef`, `kkt`), for `penalty_grid`, and for the public fit (estimates, SEs, intervals, selections,
statuses, passes and convergence flags of the result).

Fast-suite tests (new file `tests/unit/test_atmle_selection_equivalence.py`). The oracle is
the replaced algorithm written out from the public helpers (finding 10, section 9):
`penalty_grid`, then per fold `lasso_solutions` on the training rows, scored on held rows sliced
afresh for each penalty, then `lasso_solutions(..., grid[: index + 1])[-1]` and the KKT test.

1. **Selection equals the oracle bit for bit**, every `Selection` field with `np.array_equal`
   and dtype and shape checks. Fixtures, each with `k = 1` and `k = 2`: ordinary; near-collinear
   (a column plus a `1e-8` noise copy); rare outcome (2% events); a penalized column constant on
   all rows; zero multipliers on 30% of rows; a pure-noise response on rounded columns; plus
   inner fold counts 2 and 10, a fixture with every penalized column constant (grid `[0]`), and a
   **risk tie** (finding 8): two folds and a column marking fold 1, which varies on every row but
   is constant on each fold's training rows, so every penalty scores the same and the minimum
   ties at all 100 penalties (asserted). The nondegeneracy check requires at least five
   fixtures with a varying risk and an interior chosen penalty.
2. **KKT refusal** (finding 8): with `atmle.KKT_TOLERANCE` monkeypatched to 0, both the shipped
   function and the oracle raise `CapabilityError` with the same message and refusal. (No
   fixture makes the shipped solver stall; a zero tolerance reaches the same branch with the
   real solution.)
3. **Mutation controls** (finding 9), in the fast suite: held slices of fold 0 reused for every
   fold changes the risk; a final path to `grid[:index]` changes the coefficients; a path that
   restarts each penalty from zero differs from the warm-started one at some penalty. The
   unmutated versions of the first two equal the oracle.
4. **No state leakage** (the plan's m7 witness; the only cache is instance-local): four
   consecutive calls on different data, folds and responses each equal the oracle.
5. **Work and memory guards:** `_RLoss.kkt` runs once per `select_working_model` call;
   boolean-mask row slices of `basis` number `2 * folds` (an `ndarray` subclass counts them
   before `np.asarray` drops it); `xu` is absent until the first `coefficients` call, has a
   fresh copy's values and strides, and the path is unchanged after `x` is overwritten with NaN
   (finding 7: behavior, not code shape); the `tracemalloc` peak of one call on a 4,000 by 40
   fixture is at most 7.9 copies of the dictionary (R5: candidate 6.2, baseline 8.6, fold state
   kept into the next fold 9.6; an eager copy, 7.1, is caught by the laziness check).
7. **Coefficient path** (R4): `_RLoss.path` and `lasso_solutions` coefficients equal, bit for
   bit, the replaced warm-started loop written out in the test from `_lasso`, with the per-call
   column copy, on ordinary, near-collinear and rare-outcome fixtures. This pins the path in CI
   independently of the shared oracle; the warm-start mutant of test 3 differs from it.
6. **Public fit** (finding 4): a 600-row fit in both forms, run as shipped and again with
   `atmle.select_working_model` monkeypatched to the oracle, in one process; the two
   `AdaptiveTMLEFit` objects are compared field by field with exact equality (through
   dataclasses, arrays, mappings and fitted learners' state). A second test shows the
   comparison sees a selection changed by one column. No literal from a fit is stored.

Evidence-directory checks (outside CI): `frozen_reference_check.py` runs the test file of
cleverly-tmle `2c0de296`, which held a verbatim copy of `_RLoss` and `select_working_model` at
`ace81996`, against the candidate, and compares the candidate with that frozen copy on captured
selection calls of cells A (100k, 300k), W and D (`capture_calls.py`, which builds each cell's
fixture as `probe_e.py` does), bitwise. Done for cell A at 100k: 30 tests pass and all six calls
are bitwise equal. The output hash covers each working model's effect and bias selections
(columns, risks, coefficients, penalty) and raises if it hashed none (R6). The acceptance runs' public-output
hashes must match between arms in every pair.

## 6. Registered studies

E1 is bitwise, so by plan section 2.4 no study moves and none is regenerated. Studies on the path:
`adaptive-tmle-trial` and `adaptive-tmle-selective` (no validation-grid rows; both are listed on
the adaptive TMLE technical page). As a cheap spot check beyond what 2.4 requires, replicate 0
of every scenario of both studies is refit at both arms under the isolation rule, through each
study's own `draw_and_fit` in a subprocess, and every result column is compared bitwise
(wall-clock `*_seconds` columns are excluded and listed), the lost-replicate counts must match,
and each arm's sentinel must match the arm (R6) (about
5 minutes per arm per study at the pilot's 143 core-seconds per replicate set). A mismatch stops
the part and sends it back to design. Python module hashes in the two manifests change and need
nothing (CLAUDE.md); no container or R-runner hash is touched.

## 7. Library and native decision

No new dependency and no native code. E1 uses NumPy only. E2 is gated by section 2 and, if
pursued, compares scikit-learn first.

## 8. Ownership, rollback and order

- Owner: this thread (Opus medium) plans and implements; an Opus medium subagent does the
  design review and the implementation review; a Sonnet medium runner thread runs cell A at
  300k and 1m.
- Rollback: E1 is one commit confined to `estimators/atmle.py` plus its tests; revert restores
  the baseline. No option or fallback is added.
- Order: design review; implement E1 with its tests; pilot; acceptance runs (this thread and the
  runner); post-E1 profile and the E2 decision; study spot replay; acceptance packet
  `rows/X106/E/acceptance.md`; implementation review; cleverly-tmle PR after release PR #673
  merges; admin merge on green; one post-merge 100k run on main (procedure, "After merge").
- Roadmap: the part's PR updates the X106 contract row for part (e) only if the roadmap PR of
  the X106 thread has merged by then; otherwise the X106 thread updates it.

## 9. Answer to finding 10 and other notes

- **Finding 10** (no permanent frozen copy): adopted. The fast-suite oracle is built from the
  public helpers. It shares `_RLoss` with the candidate, so it witnesses E1's changes to
  `select_working_model` (slices, KKT, final path) but not the `xu` and `path` changes inside
  `_RLoss`; those are checked against the frozen copy in the evidence directory (section 5)
  before merge, which is a one-time equivalence question.
- **R7, order.** E1 was implemented before the design review read READY; the acceptance packet
  records the order.
- **Stage note.** E1 was implemented on cleverly-tmle branch `claude/project-thread-r8p41x`
  while this plan was in review (commits `259eb100`, `2c0de296`, `ae9330fc`, `b560dcbc`); no acceptance run
  has started. The frozen-reference check above is a semantic witness, not an acceptance run.
