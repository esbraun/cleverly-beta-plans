# X141 part 3 plan review, round 1

Plan: `rows/X141/p3/plan.md` rev 1 (plans commit `d1df6cdb290`, branch `claude/x141-p3-plan`).
Stage: plan review under `external-review/scaling-assessment-2026-11-14/review-procedure.md`.
Code: read at `/tmp/main-wt`, which was at `f1be1d38`, not `aafe5f1d`. I did not check it out
because other sessions share that worktree. `git diff --stat f1be1d38 aafe5f1d` touches only ATMLE,
`utils/parallel.py`, `methods.py` (the ATMLE lines) and docs. No file cited below differs between
the two commits, so the line numbers hold for `aafe5f1d`.

Two probes support this review. Neither edits the repository. Both are in
`/tmp/claude-0/-home-user/f935d3b4-3588-519d-b6a5-621bd462ab68/scratchpad/p3/`:

- `probe.py` runs the unit-test fit of law Q (`tests/unit/test_blip_projection_prefix.py::fit`).
  At node 2 (q = 9, n = 212) the stage-B `Fluctuation.absolute_score_weights` has shape
  `(1872, 9)`. At node 3 (q = 5) the shapes are `(1040, 5)` and `(960, 5)`. Each one is
  `(n_obs * w, w)`, the size of the kron design.
- `copies.py` traces `solve_fluctuation` on the kron design with n = 20,000 and w = 20
  (D = 64 MB). The peak above the call's start is 2.75 D, so about 3.75 D counting the design.
  The call retains 0.85 D, which is `absolute_score_weights`.

## Verdict: REVISE

The algebra of section 2 is right. The design is block-indicator, `x @ eps` is `eps[j]`, and the
gradient and Hessian are per-component sums with a diagonal Hessian. The plan also correctly
rejects separate per-component solves. Three problems remain:

- The plan's "same fields" contract would carry a kron-sized array into every result.
- The guard design ignores the LTMLE guard that already runs inside stage A.
- The calibration, C1 and C2 are not yet concrete enough to run or to be falsified.

---

## Blocker

### B1. `absolute_score_weights` is kron-sized, and every result keeps it

The plan says the stacked solver returns "a `Fluctuation` with the same fields" (plan.md:55-60).
On the default route `solve_fluctuation` stores
`absolute_score_weights(scoring_submodel.observed, w, mask)` (`fluctuation/iterative.py:777`).
That function returns `abs(w[mask])[:, None] * abs(h[mask])` (`fluctuation/_score.py:110-121`),
an `(n_obs * w, w)` float64 array. Building it also makes two or three transients of the same
size.

`target_prefix` keeps every fluctuation (`_prefix.py:641`, `nodes=tuple(fluctuations)` at
`:663`). `BlipProjectionResult.prefix_fits` keeps every `PrefixFit` (`blip.py:1215`), and
`save()` pickles them (`blip.py:2698`).

Both probes confirm this. The retained array is 8 n_obs w^2 bytes for each pair (t, s). At 1M
rows and w = 44, that is about 12 GB per pair if 80% of rows are observed. The C2 1M cell cannot
pass that way, and the O(n w) claim of section 2 is false for the result.

No consumer reads the field on these fluctuations:

- `score_report` reads `.score` and `.converged` (`blip.py:2616-2626`).
- The tests read `.epsilon`, `.score` and `.converged`.
- `assessment.py:4232` and `sensitivity/positivity.py:1177` read `result.fluctuations` of point
  fits, not `prefix_fits`.

**Fix.** Decide the field in the plan. One option is `None` on stacked solves, with the docstring
updated (`iterative.py:503-509` says `None` "only on a fluctuation built by hand") and a test.
Another is a documented compact form, such as the `(n_obs * w,)` row loads with the component
index implied. Either way, the change touches the scoring side as well as the solver. Count
whatever remains resident in the guard's terms. Add a test that the retained bytes of a
`PrefixFit` are O(n w).

---

## Major

### M1. Stage A already runs the LTMLE guard, and the plan does not say how the two interact

`_node_estimator` builds an `LTMLE` with no `max_memory_bytes` (`blip.py:1392-1416`). The
inner `fit(sub)` therefore runs the J2d check against the memory available
(`longitudinal/estimator.py:8584-8597`; `_check_memory` defaults to True at `:6513`).
`BlipProjection.planned_fits` absorbs each node's preview, including its memory note
(`blip.py:1905-1908`, `_planned_fits.py:1823-1824`). So `BlipProjection` has a partial guard
today, per node and mid-fit, after the retention learners and the earlier nodes' learners. The
plan's "No guard" (plan.md:22-25) leaves this out.

With a new outer guard, the plan must say what happens to the inner one:

- Without a decision, an explicit `max_memory_bytes=` above the memory available still gets
  refused by the inner check after learners have run.
- `planned_fits` would report the per-node inner figures beside the new figure.

The precedent is to turn the inner check off (`replicate._check_memory = False` at
`estimator.py:10269`) or to pass it the budget.

A cheaper design is also available. The outer prediction could be, per node, the inner
`ltmle`-family prediction (msm on, plans = levels, on the sub-panel), plus the residents the
blip keeps (retention, the prefix stage, the pieces, the earlier prefix fits). That reuses
calibrated constants and shrinks the new calibration to the blip's own arrays. The plan should
weigh it against a new end-to-end family.

### M2. The guard's place relative to the refusals is not stated

The J2d guard runs "after every other preflight" (`estimator.py:8584-8586`). In
`BlipProjection.fit`, the declaration refusals of stage A, which come from the inner
`LTMLE._preflight`, fire inside `_fit_node` (`blip.py:1178`). That is after
`fit_prefix_retention` has fitted learners (`blip.py:1142`). The cost check's preview does not
guarantee they fire earlier, because `_plan_quietly` swallows errors (`_cost_check.py:315`, used
at `:373`, `:382`).

A guard placed "before any learner" (plan.md:63) therefore either comes before the stage-A
capability refusals, so a refusable fit reports memory instead of its R-type refusal, or the
plan must add a pre-pass. The pre-pass would run every node's inner preflight (as `_plan_prepared`
does) before the guard.

Specify the order and test it: a fit that is both over budget and refused at the last node's
stage-A preflight must raise the capability refusal. For SNMM, state the position: after
`classify_structural_fit` (`structural.py:1651`) and before the first `_fit_draw`
(`structural.py:1670`). `_draws` (fold floors) and the design refusals already precede it.

### M3. The guard family is under-specified, and the calibration has no cost

**(a) The generator does not fit constants.** `tests/diagnostics/x106_j2d_memory/generate.py`
copies literals byte for byte from records that `fit.py`, `coldterm.py` and `extbox.py` produced
in the plans repo (its docstring, l.1-50). "Constants fitted by the J2d generator"
(plan.md:67-68) and the test "the generator reproduces the pinned constants" (plan.md:89-90)
describe a step that does not exist. The current precedent is
`rows/X137/part3/guard-refit/{grid.py,cases.py,fit.py,ratios.py}`: 101 traced cells, about
1.36 CPU-h, records overlaid by `generate.py`. The plan should:

- name the runner and fit program it will reuse or write;
- name the record directory under `tests/diagnostics/x106_j2d_memory/`;
- say that calibration runs on the candidate commit, after the stacked solver lands.

**(b) The terms are not declared.** `c0 + 8 n sum c_k x_k` needs product terms derived from the
arrays each estimator holds, declared before the runs as J2d's `TERMS` are
(`_memory_guard.py:408-431`). The arrays are:

- `BlipProjection`:
  - per (t, s), the stacked O(n w) vectors;
  - `fold_initial`, K n q_t per earlier node, kept in the result (`_prefix.py:577-580`, PrefixFit fields; 3.5 GB per earlier node at K = 10, 1M rows, q = 44);
  - `initial` and `targeted`, (t - 1) n q_t;
  - `curve` and `target`, n q_t;
  - the retention factors;
  - `map_parallel`'s per-worker panel copies (`_prefix.py:572`).
- `StructuralNestedMean`:
  - `m` and `z_res` over the pairs t <= j, sum P_j with P_j = p_j d_j (`structural.py:552-604`, `:643-648`);
  - `repeats` (every `StructuralRepeat` is kept, `structural.py:1662-1690`);
  - `keep_learners`.

The count list (plan.md:66-67) leaves out several of these: repeats, treatment levels and curve
slots for both estimators, and SNMM's `d`. q_t is `slots * contrasts * k + k(k+1)/2`
(`blip.py:534-545`), not `k + k(k+1)/2`.

**(c) The grid is a set of ranges, not cells** (plan.md:112-113). The full product is about 576
`BlipProjection` cells and 288 SNMM cells. The plan gives no cell list, no checked extension
cells, no wall or CPU budget, and no concurrency plan for a 4-core, 15 GB machine. The 100k
cells with censoring are safe on the candidate. On main they are not small: at k = 8 and 100k
rows, D is 1.55 GB, and the solve takes about 3.75 D, roughly 5.8 GB. State whether `MARGIN` (a
1.32 resident-over-traced ratio measured on LTMLE) is re-measured for these families, since BLAS
and learner buffers are not traced.

**(d) Missing grid dimensions.** Treatment levels, curve outcomes (horizons and causes), and
`eliminate=` are absent. `eliminate=` makes a panel with no censoring columns run the pre-node
stage, because eliminated events join the composite `uncensored` (`data.py:3288-3310`). Also,
`n_jobs` is 1 and 2 while J2d's `MAX_JOBS` is 4. Say what the in-range predicate reports for each
of these.

### M4. The C2 bars are partly unachievable and partly not discriminating

**(a) The 1M cell will not fit the machine.** Without censoring, R0 already peaks at 1.73 GB at
100k (`p3/evidence/r0-tables.md`), about 17 GB extrapolated to 1M. Add `fold_initial` at
10 folds and the cell exceeds 15 GB whatever the stacked solver does. It also lies outside the
calibration (n from 2k to 100k), so "within the guard's prediction" is an extrapolation that may
be up to `FACTOR` too high. Declare the machine and a width that fits. Make the bar
peak <= prediction <= FACTOR x peak, with the out-of-range clause expected.

**(b) The peak bar is not measurable as written.** "main's minus (c - 1) 8 n w^2" never defines
c. At k = 4 (w = 14), one copy is 157 MB at 100k, and the whole-fit peak may sit in stage A. The
bar can then fail while the fix works. The probe gives c of about 3.75 for the solve, plus the
retained 0.85 D. Measure the `target_prefix` phase (traced, or with stage markers), or state the
bar only where the prefix stage holds the peak, at k = 8.

**(c) The time bar lacks a measurement plan.** "Median time ratio at most 1.0" gives no paired
count, order, pilot or uncertainty rule. The procedure requires all four ("Use a separate
pilot… paired… declared uncertainty summary").

**(d) The diagnosis has no censored baseline.** The R0 evidence is without censoring, and that
route never reaches the kron design (`_prefixed`, `blip.py:1433-1443`). The diagnosis rests on a
source bound alone. Run one censored baseline cell, or state the allocation bound with the full
copy count (see m1). The ladder should also include 300k, per the procedure.

### M5. C1 is deferred, but the studies can be named now

The plan leaves the studies to "the C1 design review" (plan.md:95-96). From `tests/studies`:

- **Reaches the censored pre-node stage:**
  - `blip_projection`, scenes `q_cf` (law Q, n 16,000, R 4,400), `d_pi` and `d_r` (law Q), and `n_sl` (law N, C1 censoring), plus the reporting scenes `l_1000` and `l_2000` that read `n_sl` (`blip_projection.py:1090-1109`);
  - `blip_projection_ladder` (law N).
- **Does not reach it:**
  - `c_pre` patches `_censored_before` to False (`blip_projection.py:892-893`).
  - Laws P, K and V declare nodes 1-2 and censor only from node 2 (`discrete_law_blip.py:713-745`, `:841-855`).
  - S and P0 have no censoring.
  - The SNMM studies (`canonical_structural_nested_mean`, `snmm_cell_floor`, `snmm_few_folds`, `structural_nested_mean_study`) see only the guard, a refusal that moves no result.

Declare the replicate subset and its cost; `q_cf` alone has 4,400 replicates at n 16,000. Also
resolve a contradiction: section 5 compares "iterations, flags, labels exactly", while section 2
allows a mismatch "on a near tie, which C1 records". Define a near tie, for example the trace at
the stopping iteration within a stated band of `tol`, or an inner gradient within a band of
`1e-12 * total_weight`. State what a non-tie mismatch means.

---

## Minor

### m1. The copy count in section 1 is incomplete

Section 1 names `observed[mask]` and `x * variance` only. Other copies of the same size:

- `score_scale`, which builds `zeros_like(h)` plus a masked product (`_score.py:148-156`);
- `score_columns`, which builds one (N, w) temporary per call (`iterative.py:719`, `:739`, `:744`);
- `np.allclose(x, 0.0)` on the masked design (`iterative.py:1445`);
- the build of `absolute_score_weights`.

The probe measures 2.75 D of peak above the design. The O(n w) stacked inputs (`np.tile(loss)`,
`np.tile(observed)`, `_prefix.py:624-634`) remain.

### m2. The q_t formula and the scope figures disagree

The plan's `k + k(k+1)/2` (plan.md:28-30) holds only for one binary contrast and one slot. Use
the general formula and reconcile it with `scope.md`'s "125 GB at d = 8".

### m3. The equivalence spec omits branches the mirror must reproduce

- `NewtonDetail.observe`: `hessian_condition`, `epsilon_std_error`, and the sticky
  `singular_hessian` failure (`iterative.py:170-186`). These are reachable, because inner Newton
  probabilities are not shrunk and p(1 - p) can underflow near separation.
- `_solve_step`'s `pinv` fallback on an exact zero pivot (`iterative.py:1496-1504`). It zeroes
  every component below pinv's cutoff, not only the zero one.
- The inner gradient test divides by `total_weight = w * sum(loss[mask])`, with inner `max_iter`
  of 50 and `tol=min(tol, 1e-12)`.
- The outer break `step_converged and max|step| <= tol` (`iterative.py:741`).
- The `ValueError` when no row is observed.
- Every stacked row moves, observed or not. Censored rows at risk read the moved values
  (`_prefix.py:638-640`). Add the mutation "only observed rows moved".
- The score is a mean over N = n w. A mutation dividing by n leaves stopping unchanged but moves
  `score_report`.
- The `ConvergenceWarning` goes through the same `_warn`, with identical text.

The section 4 fixture test should compare every `Fluctuation` field: `score`, `score_initial`,
`score_scale`, `loglik`, `hessian_condition`, `epsilon_std_error`, `names`, `method`, `n_iter`,
`failure`, `trace`, `converged` and `n_solver_calls`, in addition to `epsilon` and the targeted
values. Add fixtures for each `_classify` label: separation, bounds pinned, line search
exhausted, maximum iterations, and singular Hessian.

### m4. Drop the claim about `np.linalg.solve`

The claim that `np.linalg.solve` on a diagonal matrix "returns the same quotient" (plan.md:50-51)
is not guaranteed. Optimized trsm kernels such as OpenBLAS multiply by a precomputed reciprocal.
The summation-order caveat already covers the difference.

### m5. Alternatives and layout

The procedure asks for library alternatives, and section 2 gives none. Passing a `scipy.sparse`
design through `solve_fluctuation` breaks on `np.allclose` and on the dense broadcasts, which is
the reason to state.

On layout: the component-major stack equals a C-ordered `(w, n_obs)` array. Axis reductions then
give the per-component sums. `loss` and the mask broadcast without `np.tile`, and no int64
component index is needed. The planned "index of the component of each stacked row" is another
8 n w bytes. `quasi_loglik` over the flat contiguous buffer keeps the kron path's pairwise sum.

### m6. Docs the plan misses

- `docs/technical-reference/scope-and-refusals.md`: "The longitudinal memory guard" (l.802-811,
  the message template and its count list) and l.840, which lists every estimator that takes a
  budget;
- `methods.py:1554`, the text of `memory_budget_refusal`, which lists the guarded fits;
- the module docstring of `_memory_guard.py`;
- `docs/technical-reference/blip-projections.md` (the memory paragraph near l.128) and
  `structural-dynamic-effects.md`;
- `docs/user-guide/longitudinal.md:283`.

The refusal's count clause (`_described`) must name features and components for these families.

### m7. Nested refits

`refit`, `truncation_report` and `assess` refit the estimator. Say whether the guard runs on
nested refits; LTMLE turns it off for bootstrap replicates (`estimator.py:10269`). `_template`
copies `max_memory_bytes`, so a refit inherits it.

### m8. Tooling

- Put the new test modules in a tier (`tests/tiers.py`) and within `tests/ci-budget.json`.
- Give the memory witness's sizes against the per-test limit, as part 2 does: two or more w
  values, and an increment bound.
- Name the owner and the review owner (procedure packet).

## Nits

- n1. The symbol `w` means both the weight in `F = (w phi gamma_t, …)` and the width
  (plan.md:27-29).
- n2. "main: predicted out of memory" (plan.md:109). Main has no predictor; call it the
  allocation bound.
- n3. SNMM R0 is 68.6 s at `f1be1d38` against 33 s at `7f92b9e2` (X165 table). Check the machine,
  or look for a regression, before quoting it as a remaining time.
- n4. The blip study `modules=` lists `_prefix.py` (`blip_projection.py:1524`). If a study does
  regenerate, add `fluctuation/_stacked.py`. `src/` modules are not gated, so nothing else is
  needed.
- n5. Persistence: `max_memory_bytes` on the estimators and templates needs no compatibility
  code (CLAUDE.md). B1's field decision does change what `save()` writes, so say so in the
  release notes.

## Checked and correct

- The kron design is `np.kron(I_w, 1_n)`, (n w) x w, 8 n w^2 bytes (`_prefix.py:622`). One copy
  is 15.5 GB at w = 44 and 1M rows.
- The masked design copy (`iterative.py:727`) and the per-Newton-iteration `x * variance`
  (`:1463`) are as stated.
- Without censoring, `BlipProjection` never runs `target_prefix`. `_prefixed` requires a unit
  censored before the node (`blip.py:1433-1443`, `:1960-1962`). The exceptions are
  `eliminate=`, through the composite `uncensored`, and the test-only `_prefix_always`.
- `target_prefix` passes only `alpha`, `max_iter` and `tol` (`_prefix.py:623-637`).
  `BlipProjection` exposes no `stopping`, `step_bound`, `iterate`, `target_weights` or `carry`
  (`blip.py:921-952`). The default route is the only one reachable, so "any other route keeps
  `solve_fluctuation`" is moot.
- The line search: with finite epsilon, `offset + x @ eps` on the indicator design equals
  `offset + eps[j]` exactly. `quasi_loglik` over the same stacked vector is therefore
  bit-identical. Differences come only from the gradient and Hessian sums, as section 2 says.
- The only consumer of `target_prefix` is `blip.py:1477`. The test mutations
  (`test_blip_projection_prefix.py:338-353`) edit lines of `target_prefix` that the change keeps.
