# X141 plan, part 1: adaptive TMLE at wide dictionaries

Rev 1, 2026-12-07

Part 1 of X141 covers chokepoint 1 of `scope.md` (adaptive TMLE's working dictionary) and the
audit findings handed to this row: X154-F1 (blocker, memory), X154-F2 (major, time) and X154-F3
(minor, BLAS threads). Parts 2 (Riesz direct representer) and 3 (`BlipProjection` kron design)
get their own plans once X155, X159 and X165 file their evidence. This is a comparison plan under
the [review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md).

Code is cited at cleverly-tmle `bcf54f01` (main, 2026-12-07). Audit evidence:
`rows/X141/audit-evidence-X154.md` and the three findings in
`external-review/library-audit-2026-12-06/findings/` (plans branch `claude/project-thread-0lvstd`
until X154's plans PR merges).

## 0. Sources read

| source | locator | gives |
| --- | --- | --- |
| Efron, Hastie, Johnstone, Tibshirani, "Least angle regression", Ann. Statist. 32 (2004) 407-451, doi:10.1214/009053604000000067 (arXiv math/0406456v2, read) | Section 3.1, (3.1)-(3.6), Theorem 1; Section 5 on ties | the lasso modification of LARS yields every lasso solution along a piecewise linear path under the one-at-a-time condition |
| Tibshirani, "The lasso problem and uniqueness", EJS 7 (2013) (arXiv 1206.0313, read) | Lemma 1 (i)-(iii); Section 2 | every lasso solution has the same fit `X b` and, for lambda > 0, the same l1 norm; uniqueness with probability one for continuous columns |
| Demmel, Grigori, Hoemmen, Langou, "Communication-optimal parallel and sequential QR and LU factorizations" (arXiv 0808.2664v1, read) | abstract; Section 2.1 (TSQR as a reduction), sequential TSQR | the R factor of a tall matrix from the R factors of its row blocks, as stable as Householder QR |
| Lee, Battle, Raina, Ng (2007), feature-sign search | as cited at `atmle.py:372` | the current inner solver, kept as the polish step |
| scikit-learn 1.9.1 `sklearn.linear_model.lars_path_gram` (public API; installed source and the generated API page) | signature `(Xy, Gram, *, n_samples, max_iter, alpha_min, method, copy_Gram, eps, ...)` | the LARS-lasso path from a Gram and `X'y` only |
| van der Laan, Qiu, Tarp, van der Laan, arXiv:2405.07186v2 | Algorithm 1; Appendix C | unchanged: the estimator this row must not change |

## 1. Scope

Ships, all in one cleverly-tmle PR (Eric 2026-11-26: group natural fixes):

1. **Streamed dictionary.** No `(n, q)` dictionary is ever held. Columns are produced in row
   blocks from the raw covariates; every quantity the fit reads from the dictionary is an
   accumulation over blocks or a slice to the selected columns.
2. **Exact R-loss lasso from moments.** Each lasso problem (the full selection rows and each
   inner fold) is built from fold-additive weighted moments of centered columns instead of a
   dense `z`. The held-out risk and the final KKT check stream the rows directly.
3. **Path solver.** The penalty path is computed by the LARS-lasso homotopy on the standardized
   Gram (`lars_path_gram`), read exactly at each grid penalty, then polished by the current
   feature-sign search from that point, with the existing coordinate-descent fallback and KKT
   acceptance kept. Feature-sign itself works on the active columns only and evaluates the
   objective along a segment in closed form (X154-F2). The solver runs under one BLAS thread
   (X154-F3).
4. **Collinearity screen by TSQR.** `independent_columns` runs on the R factor of the
   streamed columns, which gives the same pivots as the dense pivoted QR (section 2.3). The bias
   dictionary's R factor is assembled from the effect columns' per-arm R factors.
5. **Byte guard before any learner** (X154-F1's release-gating part, agreed with X154 on
   2026-12-07): the fit fits the working basis on all rows, computes the dictionary widths and
   the estimated peak, and refuses before the first learner when the peak exceeds
   `runtime.max_memory_bytes`, or the memory available when that is `None`. `AdaptiveTMLEMethod`
   starts reading `runtime.max_memory_bytes`. `planned_fits` states the widths and the peak.

Refused (new text, `RefusalReason.RESOURCE_LIMIT` if that code exists, otherwise the code the
other memory guards use; the implementer checks `cleverly.utils.memory` and uses theirs):

> The adaptive TMLE working dictionary has {q_e} effect and {q_b} bias columns on {n} selection
> rows, and selecting the working models needs about {peak} of memory, above the {budget}
> {available now | set by runtime.max_memory_bytes}. The default WorkingBasis adds a product
> for every pair of covariates, so its width grows with the square of their number.
>
> Alternative: pass working_basis=WorkingBasis(interactions=False) ({q_b'} bias columns, about
> {peak'}), or a transformer with fewer columns, or raise runtime.max_memory_bytes.

The `{q_b'}` and `{peak'}` figures are computed, not guessed, from a fit of the cheaper basis.

Out of scope: any change of the default dictionary, screening or an additive dictionary. These
change the working model's projection and so the estimand's approximation; they are an analysis
choice for Eric (open question 1). Parts 2 and 3. Adaptive IPTW, which runs no R-loss lasso.

## 2. Theory

No estimand, influence function or remainder changes. Every change computes the same
quantities as `bcf54f01` in exact arithmetic, except the path solver, which returns a solution
of the same convex problem to the same KKT acceptance. The linear-remainder verdict of the
estimator is unchanged (not affected by this row).

### 2.1 The R-loss problem from moments

`_RLoss` (`atmle.py:198-330`) builds, on its rows, `x = m phi`, weights `m^2`, total
`N = sum m^2`, centers `c_j` and scales `s_j` of the penalized columns under `m^2`, the QR
`(Q, R)` of the `k` unpenalized columns of `x`, `y = r - Q Q' r` and
`z = (x_u - Q Q' x_u) / s`, then the lasso on `G = z'z / N`, `b = z'y / N`.

Write `phi~ = phi - c0` with `c0` the weighted column means on all selection rows (a global
constant per column, so `x~ = m phi~` differs from `x` by `c0_j` times the first unpenalized
column `m`). Projection onto the span of the unpenalized columns removes that difference
exactly, so for any row subset `F`:

- `G_F = D^-1 (S_uu - S_uk S_kk^-1 S_ku) D^-1 / N_F` and
  `b_F = D^-1 (t_u - S_uk S_kk^-1 t_k) / N_F`, with `S = sum_F x~ x~'`, `t = sum_F x~ r`;
- `s_j^2 = (sum_F m^2 phi~_j^2 - (sum_F m^2 phi~_j)^2 / N_F) / N_F`, which is the current
  centered form, and `D = diag(s)`;
- the constant-column screen (`np.ptp` on informative rows, `atmle.py:230`) is a per-fold
  running min and max.

Every sum is additive over rows, so an inner fold's training moments are the selection rows'
moments minus the held fold's. Centering at `c0` keeps the subtraction well conditioned: a
column with mean large against its spread (a user transformer emitting raw calendar years, say)
would otherwise lose digits in `S_uu - S_uk S_kk^-1 S_ku`. `k` is 1 (the constant) or 2 (with
`force_arm`), so `S_kk^-1` is a 1 x 1 or 2 x 2 solve.

The original-scale coefficients (`coefficients`, `atmle.py:276`) are
`b_u = c / s` and `b_k = S_kk^-1 (t_k - S_ku b_u)`, translated back from `phi~` to `phi`
(the constant absorbs `c0' b_u`).

What stays row-wise, streamed: the held-out risk `sum_held (r - m phi'b)^2` for all grid
coefficients at once (`(rows, q_nz) @ (q_nz, 100)` per block, `q_nz` the union of supports), and
the final selection's KKT residual `kkt` (`atmle.py:285`) in its current form on the original
columns, which stays an independent check of the moment algebra. Computing the risk from a
quadratic form instead would put cancellation into `risk == risk.min()` (`atmle.py:723`), so it
is not done.

### 2.2 The path solver

The problem at penalty `lambda` is `min c'Gc/2 - b'c + lambda |c|_1`. `lars_path_gram(b, G,
n_samples=1, method="lasso", alpha_min=grid[-1])` minimizes
`(1 / (2 n_samples)) |y - X w|^2 + alpha |w|_1` given `Gram = X'X`, `Xy = X'y`; with
`n_samples = 1` that is the same objective up to the constant `y'y/2`. Theorem 1 of Efron et al.
(2004) gives every solution along a path that is linear in `lambda` between knots, so the
solution at a grid penalty is the linear interpolation of the two knots around it. Ties break
the one-at-a-time condition (Section 5 there); the dictionary's hinges and products can tie.
The design does not rely on LARS being right: each interpolated point is only a warm start for
feature-sign search at the same penalty, and the returned point must still meet `_slack`
(`atmle.py:336`) or fall through to the coordinate descent as now, and the selection must still
pass the KKT tolerance (`atmle.py:725`). A LARS failure (degenerate active set, `max_iter`) can
only cost time, never change the acceptance rule.

Prototype on the captured effect problem of the X154-F2 cell (n = 1,000, p = 20; inner fold 0:
640 rows, 799 usable columns): LARS 2.3 s for the whole path (1,516 knots), raw interpolated
points 1e6 times `_slack`, feature-sign polish 0.01 s for all 100 penalties, after which every
point meets `_slack`. The current code does not finish this problem in 4 minutes: profiling shows
186 feature-sign calls in 27 s and one coordinate-descent fallback call running the rest
(pure-Python `_MAX_SWEEPS = 100,000` sweeps at q = 799, `atmle.py:466`), because with more columns
than rows the support has several near-null directions and `_support_solution` gives up
(`atmle.py:540`).

With more columns than rows the solution need not be unique (Tibshirani 2013, Lemma 1): the fit
and the l1 norm are unique, the coefficients and so the selected columns may not be. The current
solver then returns one solution its iteration happens to reach, and so will the new one. This is
not a change of the estimator, but it means selections in that regime can differ between the
two solvers with both correct; section 4 tests that case by the fit and l1 norm, not by the
support.

Feature-sign changes (X154-F2): the gradient `G c - b` uses `G[:, active] @ c[active]`; along a
segment `c + t d` the quadratic is `f(c) + t (G c - b)'d + t^2 d'G d / 2` plus the l1 term
evaluated at each crossing, so one `G_AA d_A` product per iteration replaces one full `c'Gc` per
crossing (`atmle.py:426`). Exact up to rounding.

Threads (X154-F3): the whole path runs inside `threadpoolctl.threadpool_limits(1, "blas")`
through the library's existing wrapper in `cleverly/learners/_threads.py` (which documents a
save/restore race with ad hoc `threadpool_limits`; the implementer uses its helper). The Gram
and TSQR builds outside the solver keep the user's thread setting.

### 2.3 The collinearity screen on an R factor

`independent_columns` (`_working_basis.py`, called at lines 447 and 467) scales columns to unit
norm, projects out the fixed columns and runs a pivoted QR with a relative pivot tolerance of
`1e-10`. For `A = Q R` with `Q` orthonormal, `A` and `R` have the same column norms, the same
projections onto the span of any column subset and the same residual norms, so a pivoted QR of
`R` picks the same pivots with the same diagonal in exact arithmetic. `R` of the supported
columns comes from sequential TSQR over row blocks (Demmel et al., Section 2.1). A pivoted
Cholesky of the Gram is not used: it squares the condition number, so it cannot resolve the
`1e-10` relative tolerance.

The bias dictionary with external rows in both arms is `[phi, A phi]` up to a column
permutation (`bias_columns`, `_working_basis.py`). On the bias rows split by arm,
`[phi, A phi]` is `[P0, 0]` on the control rows and `[P1, P1]` on the treated rows, so its R
factor is the R factor of `[[R0, 0], [R1, R1]]` (a `2q x 2q` QR, cost `O(q^3)`) from the per-arm
R factors of `phi`. With controls only it is `phi` on the control rows. The bias lasso's moments
are assembled the same way from per-arm moments of `phi`. This avoids ever streaming the
`2 q_e`-wide bias columns, which cuts the bias work by about 4.

## 3. Code

`src/cleverly/estimators/_working_basis.py`

- `WorkingDictionary.fit` (line ~400-485): replace `raw = _with_constant(...)` and the dense
  `bias` by a streamed pass: support counts per group (`supported_columns` takes counts, not a
  matrix), per-arm TSQR R factors of the supported `phi` columns, then `independent_columns` on
  R. `supported_columns` and `independent_columns` keep their signatures for matrix callers (a
  test calls them, `tests/unit/test_atmle_engine.py:448`) and gain count and R-factor entry
  points.
- `phi(covariates, rows=None, columns=None)` and `psi(...)`: generators of row blocks, and a
  column-sliced form for the selected columns. `WorkingBasis` gets `transform_columns(X, cols)`
  that builds only the requested columns (linear, hinge, indicator or one product); a user
  transformer is transformed by row blocks and sliced.

`src/cleverly/estimators/atmle.py`

- New `_Moments` (fold-additive sums of section 2.1, per inner fold, from row blocks) and
  `_problem(moments, fold)` returning `G`, `b`, `usable`, `scale`, `lambda_max`, `N`,
  `S_kk`, `t_k`, `S_ku`. `_RLoss` becomes this moment-based problem; `penalty_grid`,
  `lasso_solutions` and `kkt_residual` keep their public signatures (dense arrays in, one block)
  and route through it.
- `select_working_model(source, ...)`: takes a block source (dense arrays remain accepted and
  wrapped as one block). Builds selection-row moments once, each fold's by subtraction of the
  held fold's moments computed in the same pass, so all `K + 1` problems cost one pass over the
  rows plus `K` Gram formations. Held-out risk and final KKT stream rows (section 2.1).
- `_lasso`/`_feature_sign`: active-column gradient, closed-form segment objective, warm start
  from the LARS interpolation; `path` calls `lars_path_gram` first.
- `_select` (line 2439) and `_unit` (line 2523): pass block sources; `_unit` builds only the
  selected columns.
- The guard: `_dictionary_budget(checked, basis, inner_folds, form)` called in `_fit_kept`
  before the first `_nuisances_on` (line 2268), and in `plan_trial_effect`
  (`atmle_result.py:922`). Peak model:
  `8 * (a q_b^2 + b q_e^2 + c n_sel q_e_block + d n p) + blocks`, with `a`, `b`, `c`, `d` set from
  the buffers the code actually holds (selection-row moments, one fold's moments, one Gram, the
  LARS copy, the R factors) and checked against measured peaks (section 5). Uses
  `utils.memory.available_memory` and `check_max_memory_bytes`.
- `methods.py` `AdaptiveTMLEMethod`: read `runtime.max_memory_bytes` (remove it from the refused
  unread fields), docstring updated.
- `_planned_fits.py`: `PlannedFits` gains `peak_bytes: int | None = None` and
  `notes`-style width text if a free-text field exists; otherwise only `peak_bytes` (open
  question 2).

Block size: rows per block `max(1, 32 MiB // (8 q))`, a module constant. A problem that fits one
block runs as one block.

## 4. Tests

Fast suite, new `tests/unit/test_atmle_streamed.py` unless noted:

1. **Moments equal the dense problem.** On random problems (k = 1 and 2, weights with zeros,
   a constant column, a column constant only on informative rows) `G`, `b`, `usable`, `scale`,
   `lambda_max` match a dense reference written out from the `bcf54f01` formulas in the test, to
   `1e-12` relative, for one block and for `block_rows = 7`.
2. **Fold subtraction mutation control.** Subtracting the wrong fold's moments, or skipping the
   subtraction, fails test 1 (run as a parametrized mutation through a monkeypatch).
3. **Centering witness.** A custom transformer emitting `2026 + small noise` and `1e4 * x`
   columns: the moment problem matches the dense one to `1e-10`; with centering disabled
   (mutation) it fails. This is the nonzero witness for the term that vanishes when columns are
   already centered.
4. **Unpenalized coefficients witness.** `force_arm=True` (k = 2) and k = 1, with nonzero
   `c0' b_u`: original-scale coefficients match the dense `coefficients` to `1e-10`.
5. **Path solver.** On problems with n > q and with q > n (the captured X154-F2 shape, built
   synthetically): every grid solution meets `_slack`; for n > q the coefficients match the
   current solver's to `1e-8` and the supports are equal; for q > n the fits `z c` and the l1
   norms match to `1e-8` (Tibshirani Lemma 1) and the support is not compared. A tie law (two
   identical columns, hinges at equal knots) exercises the LARS degenerate path and the polish.
6. **Segment objective.** The closed form equals `_lasso_objective` at every crossing to
   `1e-12` relative on random segments.
7. **TSQR screen.** `independent_columns` on R equals it on the dense matrix (same kept set) on
   matrices with exact duplicates, near duplicates at `1e-9` and `1e-11` relative (either side of
   the tolerance), and rank-deficient blocks; the per-arm bias R assembly equals the dense
   bias R up to signs, with a mutation (drop the `R1` in the upper-right block) that fails.
8. **Selection equivalence.** `tests/unit/test_atmle_selection_equivalence.py` changes contract:
   it compared bit for bit against a reference from the public helpers, which now share the new
   path. It keeps the dense `bcf54f01` algorithm written out in the test as the reference and
   compares selected sets exactly, penalty index exactly, risks to `1e-10` relative and
   coefficients to `1e-8`, on its existing fixtures plus a near-tie fixture where two penalties'
   risks differ by `1e-9` relative. The memory bound test there is tightened to the streamed
   bound.
9. **End-to-end equivalence.** On the fixtures of `test_atmle_engine.py` and
   `test_atmle_workflow.py`: estimate, standard error, selected names and diagnostics equal the
   values recorded from `bcf54f01` to `1e-8` absolute (the values are pinned in the test with
   the commit they came from).
10. **Guard.** `max_memory_bytes` below the estimate refuses before any learner (a counting
    learner records zero fits) with the text of section 1; the alternative's figures match a fit
    of `WorkingBasis(interactions=False)`; a budget above the estimate fits;
    `planned_fits(...).peak_bytes` equals the guard's figure. A mutation that drops the
    `q_b^2` term from the estimate fails a check that the estimate is at least the bytes of the
    buffers the fit allocates (measured with `tracemalloc` on a small fit).
11. **Threads.** The solver path runs with BLAS limited to one thread (a probe learner-free
    check through `threadpoolctl.threadpool_info` inside a patched `_lasso`), and the user's
    limit is restored after.

Existing tests whose exact-equality contracts change are edited, not loosened silently: each
edit is listed in the PR body with the reason (the summation order of the moment build and the
LARS warm start change last bits).

## 5. Studies and comparison

No registered study's law or verdict should move. The two registered adaptive TMLE studies are
`adaptive_tmle_trial` and `adaptive_tmle_selective` (`tests/canonical/`). The claim "study moved:
none" is earned by an equivalence comparison, not assumed:

**C1, equivalence on the registered laws.** Baseline `bcf54f01` against the candidate commit, on
each study's declaration (law, n, learners, folds, seeds), for the first 200 replications of
every cell (or all, if fewer). Recorded per replication: selected effect and bias columns,
chosen penalty index, estimate, standard error, interval. Acceptance: identical selections and
penalty indices in every replication, and estimate and SE within `1e-8` absolute. Any mismatch
is investigated; a tie flip with both solutions meeting KKT is reported with its replication and
then the study is regenerated in this PR ("<study> regenerated in #N"). Budget: the studies'
run logs give per-replication fit times; the runner brief computes the CPU hours from them
before running and a pilot of 5 replications per cell confirms them. This is a Python
comparison run by a runner thread per the project rules, after the study-design review.

**C2, scaling cells** (harness law "point", L0 learners, default method, `TrialATE("pooled")`,
4-core 15 GB cloud machine, BLAS at the default and at one thread):

| cell | baseline (`bcf54f01`) | candidate acceptance |
| --- | --- | --- |
| n = 600, p = 10 | 10.5 s (X154) | wall at most 1.25 x baseline + 2 s; result equal per C1 tolerances |
| n = 1,000, p = 20 | over 28 min, censored | under 2 min |
| n = 10,000, p = 20 | over 30 min, censored | under 10 min |
| n = 10,000, p = 100 | 13 GB stop at 43 s | completes, peak under 6 GB |
| n = 100,000, p = 100 (R0) | not attempted (8.7 GB a copy) | completes under 13 GB, wall recorded; target under 2 h |
| n = 100,000, p = 300 | not attempted | refused by the guard before any learner, with the computed alternative |
| any cell | | measured peak RSS between 0.8 and 1.5 times the guard's estimate |

Paired runs: 3 alternating baseline/candidate repetitions for the cells the baseline completes,
1 for censored cells (the baseline cannot give a ratio there; the candidate's capacity is the
result). The first two cells and the guard cells are cheap enough to run in the row thread; the
100k cells go to a runner brief. Records go under `rows/X141/comparison/` with the procedure's
fields (CPU, memory, versions, threads, RSS method). The 1M x 500 cell of the scope is reported
as a guard refusal with its computed peak; no run.

**Rollback.** If C1 fails on more than tie flips, the LARS warm start is removed first (the
feature-sign path with the active-column changes stays) and C1 reruns; the moment build stays
because its tests 1-4 pin it to `1e-12`.

## 6. Plots and assessment

No result class, fitted method, engine, target family, estimand or support key is added. Every
plot and every refutation, validation and sensitivity operation on an `AdaptiveTMLEResult` reads
the fit's selections, estimates and influence values, which this row leaves equal to the C1
tolerances: unchanged. Operations that refit (refutations that rerun the estimator, the
learner-assessment tools of X130) inherit the guard and the faster solver; their tests run in
the fast suite. `max_memory_bytes` is now read by this engine, so `KINDS` and the capability
sweep tests that list which engines accept it (`tests/unit/test_method_*` refusal tables) gain
it; the implementer updates the route table and notes it in the PR as a shared-test edit.

## 7. Docs

- `docs/technical-reference/adaptive-tmle.md`: the "Differences" paragraph ("the default stays
  small") replaced by the widths at p = 10, 20, 100, 300, the memory and time scaling of the
  streamed fit, the guard and its alternative; the solver section names LARS warm start,
  feature-sign polish and the unchanged acceptance.
- `docs/user-guide/trial-with-external-data.md` (path per `tests/docs_map.py`): a short
  "Wide covariate sets" note with the guard and `WorkingBasis(interactions=False)`.
- `AdaptiveTMLEMethod` and `Runtime.max_memory_bytes` docstrings.
- No roadmap item leaves `docs/roadmap.md` (X141 stays open for parts 2 and 3); its section is
  edited to mark part 1 delivered.

## 8. Order of work

1. Solver changes and tests 5, 6, 11 (fixes X154-F2 and F3 on their own; measurable at once).
2. Moments and streamed selection, tests 1-4, 8.
3. TSQR screen and per-arm bias assembly, test 7.
4. Guard, `planned_fits`, method field, test 10; then test 9.
5. C2 small cells in thread; C1 design review, brief, runner; 100k cells by runner.
6. Docs, docs-impact, PR with "study moved: none" or the regenerated study.

Dependencies: none on other rows. X154 reviews the guard's implementation (offered). X155,
X159, X165 feed parts 2 and 3 only.

## 9. Open questions

1. **Default dictionary at wide p.** Even streamed, the default's cost grows as `n p^4` in time
   and `p^4` in memory (the bias Gram), so 100k x 150 is past 16 GB. Screening or an additive
   default changes the analysis. Recommendation: no default change in this row; the guard's
   alternative names the additive basis with its computed cost, and after C2 the row reports the
   measured 100k x 100 time to Eric, who decides whether a wide-p default is wanted (it would be
   a new analysis choice with its own study).
2. **Where the solver work is stated.** Recommendation: `PlannedFits.peak_bytes` (a generic
   optional field other engines can fill), plus the widths in the guard's text; the learner fit
   counts stay as they are.
3. **Block size.** Recommendation: 32 MiB per block, which keeps every registered study's
   problems in one block and the block buffer negligible next to the Gram at wide p.
