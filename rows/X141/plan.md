# X141 plan, part 1: adaptive TMLE at wide dictionaries

Rev 9, 2026-12-07

Part 1 of X141 covers chokepoint 1 of `scope.md` (adaptive TMLE's working dictionary) and the
audit findings handed to this row: X154-F1 (blocker, memory), X154-F2 (major, time) and X154-F3
(minor, BLAS threads). Part 2 (Riesz direct representer), part 3 (`BlipProjection` kron design)
and part 4 (projection TMLE on wide `interactions(...)` bases, X159-F5) get their own plans once
their audit evidence is filed. This is a comparison plan under the
[review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md).

Code is cited at cleverly-tmle `bcf54f01` (main, 2026-12-07). Audit evidence:
`rows/X141/audit-evidence-X154.md` and the three findings in
`external-review/library-audit-2026-12-06/findings/` (plans branch `claude/project-thread-0lvstd`
until X154's plans PR merges). Solver groundwork already on the code branch
`claude/project-thread-dy0om6` is part of this plan's implementation and goes through its review.

## 0. Sources read

| source | locator | gives |
| --- | --- | --- |
| Efron, Hastie, Johnstone, Tibshirani, "Least angle regression", Ann. Statist. 32 (2004) 407-451, doi:10.1214/009053604000000067 (arXiv math/0406456v2, read) | Section 3.1, (3.1)-(3.6), Theorem 1; Section 5 on ties | the lasso modification of LARS yields every lasso solution along a piecewise linear path under the one-at-a-time condition |
| Tibshirani, "The lasso problem and uniqueness", EJS 7 (2013) (arXiv 1206.0313, read) | Lemma 1 (i)-(iii) | every lasso solution has the same fit `X b` and, for lambda > 0, the same l1 norm |
| Demmel, Grigori, Hoemmen, Langou, "Communication-optimal parallel and sequential QR and LU factorizations" (arXiv 0808.2664v1, read) | abstract; Section 2.1 (TSQR as a reduction), sequential TSQR | the R factor of a tall matrix from the R factors of its row blocks, as stable as Householder QR |
| Lee, Battle, Raina, Ng (2007), feature-sign search | as cited at `atmle.py:372` | the current inner solver, kept |
| scikit-learn 1.9.1 `sklearn.linear_model.lars_path_gram` (public API; installed source and the API page) | signature `(Xy, Gram, *, n_samples, max_iter=500, alpha_min, method, copy_Gram, eps, ...)` | the LARS-lasso path from a Gram and `X'y` only |
| van der Laan, Qiu, Tarp, van der Laan, arXiv:2405.07186v2 | Algorithm 1; Appendix C | unchanged: the estimator this row must not change |

## 1. Scope

Ships, all in one cleverly-tmle PR (Eric 2026-11-26: group natural fixes):

1. **Streamed dictionary.** No `(n, q)` dictionary is ever held. Columns are produced in row
   blocks from the raw covariates; every quantity the fit reads from the dictionary is an
   accumulation over blocks or a slice to the selected columns.
2. **Exact R-loss lasso from centered moments.** Each lasso problem (the full selection rows and
   each inner fold's training rows) is built from weighted moments of its own rows, centered on
   the span of its unpenalized columns, streamed in two passes over exactly those rows. Nothing
   is formed by subtracting one fold's moments from another's. The held-out risk and the final
   KKT check stream the rows directly.
3. **Path solver.** Feature-sign search (kept, with its acceptance) works on the active columns
   only and evaluates the objective along a segment in closed form (X154-F2). Each penalty starts
   from the previous penalty's solution as now; when that start's feature-sign search needs more
   than a few active-set iterations, the problem's LARS-lasso path (`lars_path_gram`) is
   computed once and every remaining penalty also tries the path's point, starting from
   whichever of the two meets the optimality conditions better. Active-set solves keep the
   current LU solve, falling back to least squares. Feature-sign search takes at most 64 steps
   per penalty; the pure-Python coordinate-descent fallback is replaced by a semismooth Newton
   augmented Lagrangian method (section 2.2), and every path penalty is checked against the
   KKT tolerance. The solver runs under one BLAS thread (X154-F3).
4. **Collinearity screen by TSQR.** `independent_columns` runs on the R factor of the
   streamed columns, which gives the same pivots as the dense pivoted QR in exact arithmetic
   (section 2.3). The bias dictionary's R factor and moments are assembled from the effect
   columns' per-arm factors and moments.
5. **Byte guard in two checks** (X154-F1's release-gating part, agreed with X154 on
   2026-12-07). Before any learner: for each selection, the fit fits the working basis on that
   selection's rows (already known: `assignment != v`), takes the pre-screen widths, and
   refuses through `check_memory_budget` (`utils/memory.py:237`) when the dictionary and lasso
   stages' predicted peak exceeds `runtime.max_memory_bytes`, or the memory available when that
   is `None`. After selection, before the working units are built: the same function checks the
   units at the actual selected widths (every evaluation and training unit of the form, which
   `form="cv"` holds together: `V n` rows at `V` outer folds, the evaluation units summing to
   `n` rows and the training units to `(V - 1) n`), so a fit never builds units it cannot
   hold. When it refuses, its text names the selected widths and the same alternatives. The fitted bases are passed on to `_select`, so nothing is
   fitted twice. `AdaptiveTMLEMethod` starts reading `runtime.max_memory_bytes`.
   `planned_fits` reports the same peak in `PlannedFits.peak_bytes` (new optional field) and the
   widths and the lasso work in `PlannedFits.notes` (existing field).

Refused, through `check_memory_budget` (`MethodConfigurationError`, `INVALID_DECLARATION`, the
shared wording "above the arrays already held" and its `factor`), with `what` naming the stage
and this appended alternative:

> selecting adaptive TMLE's working models on {q_e} effect and {q_b} bias dictionary columns.
> The default WorkingBasis adds a product for every pair of covariates, so its width grows with
> the square of their number. Pass working_basis=WorkingBasis(interactions=False) ({q_b'} bias
> columns, about {peak'}), or a transformer with fewer columns, or raise
> runtime.max_memory_bytes.

`{q_b'}` and `{peak'}` are computed from a fit of the cheaper basis on the same rows. A frozen
`working_models` refit (X130 Part D) is sized from its own dictionaries.

Out of scope: any change of the default dictionary, screening or an additive dictionary. These
change the working model's projection and so the estimand's approximation; they are an analysis
choice for Eric (open question 1). Parts 2 to 4. Adaptive IPTW, which runs no R-loss lasso (no
other estimator calls `select_working_model` or `WorkingDictionary`).

## 2. Theory

No estimand, influence function or remainder changes. Every change computes the same
quantities as `bcf54f01` in exact arithmetic, except the path solver, which returns a solution
of the same convex problem to the same acceptance, and the collinearity screen, which, inside
a group of columns dependent at or below the tolerance, keeps a rounding-determined member, as
the dense code does too. The linear-remainder
verdict of the estimator is unchanged (not affected by this row).

### 2.1 The R-loss problem from centered moments

`_RLoss` (`atmle.py:198-330`) builds, on its rows, `x = m phi`, weights `m^2`, total
`N = sum m^2`, centers `c_j` and scales `s_j` of the penalized columns under `m^2`, the QR
`(Q, R)` of the `k` unpenalized columns of `x`, `y = r - Q Q' r` and
`z = (x_u - Q Q' x_u) / s`, then the lasso on `G = z'z / N`, `b = z'y / N`.

Projection onto the unpenalized span removes any shift of `phi` that lies in that span. So each
problem centers its penalized columns on the span of its own unpenalized columns before forming
moments, which is what keeps the moment form as accurate as the dense one:

- **k = 1** (the constant, every effect problem and the default bias problem): `phi~ = phi - c`
  with `c` the problem's own `m^2`-weighted column means. Then `S_uk = 0` up to rounding, the
  Schur complement is `S = sum m^2 phi~ phi~'` itself, and `s_j^2 = S_jj / N`, the current
  centered form.
- **k = 2** (`force_arm`, unpenalized `[1, A]` in the bias model): center each column on its
  per-arm `m^2`-weighted means, which lie in the span of `[m, mA]`. Global centering is not
  enough here: review 1 measured a `2.8e-4` relative error on the diagonal entry of an
  `A * (2026 + 1e-3 noise)` column with global centering against `1.3e-15` with per-arm
  centering and `4e-10` for the dense code.

The `k` unpenalized columns of `x` are an `n x k` array (k is 1 or 2), so they are held densely
and factored exactly as now: `Q, R = qr(x[:, :k])`, the collinear-unpenalized `ValueError`
(`atmle.py:237-238`) on `R`'s diagonal unchanged (review 2 showed a Cholesky of `S_kk` misdecides
an exactly collinear k = 2 problem), and `y = r - Q Q' r` as now. Pass 1 over the problem's rows
accumulates `N`, `X_k' x_u` (the coefficients of each penalized column on the unpenalized span,
`R^-1 R^-T X_k' x_u`, which are the weighted means for k = 1 and the arm means for k = 2), the
weighted column means and the running min and max on informative rows (the `np.ptp` screen,
`atmle.py:231`; min and max decompose over blocks). Pass 2 forms the centred columns
`x~ = m (phi_u - Phi_k C)` per block and accumulates `S = x~'x~`, `S_uk = X_k' x~` (zero up to
rounding), `x~' r`, and the scales as the dense two-pass formula `sum m^2 (phi - c)^2` at the
global weighted mean `c` (`atmle.py:228-229`). Then `G = D^-1 (S - S_uk' (R'R)^-1 S_uk) D^-1 / N`
and `b = D^-1 (x~' r - S_uk' (R'R)^-1 X_k' r) / N`: the Schur correction is applied to both, since
`b` without it loses accuracy on offset columns whenever the response has a component in the
unpenalized span (review 2: `3.4e-5` relative without, `4.6e-14` with). The grid ratio rule
(`atmle.py:271`) reads the problem's row count and full column count, as now, not `N`. The
`lambda = 0` branch (`lstsq` of `z` on `y`) is solved from `G` and `b` by least squares on the
Cholesky or eigen factor of `G`; `b = 0` there, so it gives zero as now.

Original-scale coefficients (`coefficients`, `atmle.py:276`): `b_u = c_std / s`, and
`b_k = R^-1 Q'(r - x_u b_u) = R^-1 R^-T (X_k' r - X_k' x_u b_u)` from the uncentred pass-1
products, so no centring offset needs translating back.

Each inner fold's problem streams its own training rows (two passes), exactly as the dense code
builds a new `_RLoss` per fold (`atmle.py:716`). The full problem is built first for the grid,
released while the folds run, and built again for the final path, so one problem is held at a
time; each problem scales its moments into its Gram in place. Cost: `K + 2` problem builds per
model (the full problem twice), each `O(n q^2)`; no fold moments are subtracted, so no cancellation enters through the folds, and one
problem's buffers are held at a time.

What stays row-wise, streamed:

- **Held-out risk.** For each fold the path's coefficient vectors are deduplicated first
  (identical vectors are common: at the top of the grid every penalized coefficient is zero and
  the intercept is the same at every penalty), and each distinct vector's residual sum of squares
  is accumulated over the held rows with one matrix-vector product per block in a fixed block
  order. Identical solutions therefore get bit-identical risks, and `risk == risk.min()`
  (`atmle.py:728`) keeps its "largest penalty among exact ties" rule. A batched
  `(rows, q) @ (q, 100)` product is not used: review 1 measured unequal risks for identical
  columns in 3 of 200 trials.
- **Final KKT.** `kkt` (`atmle.py:285`) in its current form on the original columns, streamed;
  it stays an independent check of the moment algebra.

### 2.2 The path solver

Feature-sign (`atmle.py:372`) solves `min c'Gc/2 - b'c + lambda |c|_1`. Changes:

- The gradient `G c - b` uses `G[:, A] @ c_A`.
- Along a segment `c + t d` (d on the active set `A`) the quadratic part is
  `f(c) + t g'd + t^2 d'G_AA d / 2` with `g` the gradient at `c`, so one `G_AA d` product per
  iteration replaces one full `c'Gc` per crossing (`atmle.py:426`); the l1 term is evaluated at
  each crossing with the crossing coordinate set to exactly zero, as now. Ties among steps go to
  the earliest, as now. The step points are processed in chunks of at most 64 MiB.
- Active-set solves: `np.linalg.solve` (LU), then `lstsq` when it fails, as now. A Cholesky
  solve was tried on the branch and was slower (its factorization failed often on the
  near-singular active blocks, so most solves paid for two factorizations).

LARS warm start. `lars_path_gram(b, G, n_samples=1, method="lasso", alpha_min=min(grid > 0),
max_iter=q)` minimizes `(1/(2 n_samples)) |y - X w|^2 + alpha |w|_1` given
`Gram = X'X`, `Xy = X'y`; with `n_samples = 1` that is the same objective up to `y'y/2`
(Efron et al. 2004, Theorem 1: the path is linear in `lambda` between knots, so a grid point is
the interpolation of the knots around it). It is computed lazily: only when feature-sign from
the previous solution takes more than 8 active-set iterations at some penalty, then reused for
every later penalty of that problem, and only for problems of at most `W` columns, where
`W = max(5,800, floor(sqrt(D / 7)))` and `D` is the selection's dictionary-phase prediction in
float64 elements (section 3, without its `2 B` bytes), computed from the pre-screen widths. The
path takes at most `q` LARS steps (one per column): scikit-learn allocates the path array for
`max_iter` steps and grows it with `np.resize` when a longer path needs more, and growing it
held several copies of the old path at once (review 5 measured 9.4 to 10.7 `q^2` at
`max_iter = 2 q + 100` with the kept width near the rows). With `max_iter = q` nothing is grown:
the branch measured LARS's peak, path included, at 4.3 to 5.0 `q^2` over q = 600 to 1,500 with
rows from below to above q, and the starts, `100 q`, held afterwards. It is counted as
`6 q^2`, so `7 q^2` with the problem's Gram. A path stopped by `max_iter` before the grid's last
penalty leaves the penalties below its last knot to the warm start from the previous solution
(30 of 100 on review 5's problem, 55 on test 10's old fixture: it depends on the data),
which costs time only. So above 5,800 columns
LARS never raises the peak above the dictionary phase the guard already counts, and below it
costs at most 1.9 GB. `_select`
computes `W` with the guard's own function and passes it to `select_working_model`, so the
guard and the solver gate on the same rule. The rule reads widths only, not the memory free at
run time, so the solver path does not depend on the memory available (BLAS rounding can still
move the stall trigger, as it moves every iteration count). At n = 10,000, p = 100 `W` is about
9,200, above the kept bias width (at most the 8,000 selection rows), so the regime with more
columns than rows, where feature-sign stalls, keeps LARS. Wider problems keep the warm starts
only. For each later penalty both starts are scored by
`_optimality` and the better one is used. Points above `alpha_max` are zero; points below an
early-stopped path's last knot start from the previous solution. Ties break the one-at-a-time
condition (Section 5 there), and rounding moves the path off the exact solutions (review 1
measured raw points up to `9.6e9` times `_slack` on the X154-F2 problem), so a LARS point is only
a start: the returned point must still meet `_slack` (`atmle.py:336`) or fall through to the
fallback below, and the selection must still pass the KKT tolerance (`atmle.py:732`). A LARS
failure costs time, never the acceptance rule.

**Fallback (rank-deficient problems).** Planned under the project's Fable exception after LARS
starts and Cholesky solves failed to fix it; the plan, its evidence and its rejected options are
in [`solver-plan-fable.md`](solver-plan-fable.md). A default fit at n = 500, p = 14 stalled:
one bias problem (q = 337, Gram rank 307, penalty `1e-4 lambda_max`) made feature-sign search
cycle between supports of 307 and 308 columns, where the active-set LU solve is undefined (LAPACK
returns a meaningless point without raising), and the `20 q + 100` step cap then cost 17 s
before the pure-Python coordinate descent ran 176 s; the bcf54f01 solver did not finish in
15 minutes either. Compiled coordinate descent (scikit-learn `Lasso` with the Gram) reached only
`1.7e-10` after `10^6` sweeps: its rate is set by the condition number in the range of `G`
(about `2e6`). Changes:

- `_feature_sign` stops after `_FEATURE_SIGN_STEPS = 64` steps (a step count, so the hand-over
  does not depend on machine speed). In the n = 500 fit 4,994 of 5,033 solves took fewer than
  48 steps; in a well-conditioned n = 1,500, p = 6 fit none took more than 15.
- `_coordinate_descent`, `_MAX_SWEEPS` and `_UNCAPPED_COLUMNS` are removed. The fallback is
  `_newton`: the semismooth Newton augmented Lagrangian method of Li, Sun and Toh (2018) written
  on `G` and `b` alone, with the proximal point outer loop of Rockafellar (1976). Its only
  factorization is `G_JJ + I / sigma` on the current support `J`, positive definite for any
  support of any rank; `sigma` starts at 1, grows tenfold per outer step to `1e7`; at most 60
  outer steps, 50 Newton steps each, 40 step halvings. After each outer step `_refine` solves on
  the iterate's support and signs by the proximal point iteration with the same shifted factor,
  which removes the outer step's cancellation error, and returns a point only when its signs
  hold and it meets `_slack` on every column. Without such a point after 60 outer steps the
  existing `_support_solution` (one nearly dependent direction) is tried once, then the best
  point is returned and the selection's tolerance judges it. The refinement and the last
  resort are load-bearing, not only a speed-up: with both off, Newton ends 740 times the slack
  away on the stalled problem (review 7). `_support_solution` takes the null direction from one
  eigenvector of the block (`scipy.linalg.eigh` with `subset_by_index`), not a full SVD, and
  releases the block before it recurses: the SVD peaked near `8 |J|^2` (review 7), the
  eigenvector search at 2.7 `q^2` above `G` on the same problem. A Cholesky failure of the
  shifted block inside a Newton step (possible only when `1 / sigma` is below the block's
  rounding) ends that outer step. Both references are read
  first-hand (local research thread if the cloud is blocked) before they enter
  `docs/references.md`; the theorem cited for convergence without full rank (the error bound of
  piecewise linear-quadratic problems) is checked there.
- The inner slack stays `1e-12 * max(lambda, max|b|)`: risk gaps at the cross-validated minimum
  were as small as `8.4e-6` relative, and a point inside `KKT_TOLERANCE` (the `1.7e-10` CD
  point, 1/25 of it) was `1.3e-7` off in fit and `3.4e-5` in l1 norm, enough to move the chosen
  penalty between machines; at the slack, Newton from the stalled start and from zero agree in
  fit to `2.6e-10`.
- `_RLoss.path` checks every penalty's solution against the KKT tolerance at every width and
  refuses through the existing KKT refusal when it misses (fold paths had no check, and an
  inexact fold solution would enter the cross-validated risk silently). In the n = 500 fit no
  solution came within `1e4` of the limit, and over 15 default fits (n = 150 to 800, p = 2 to
  12, about 75,000 solves) the largest residual was `9.5e-5` of it and none missed the slack
  (review 7). Since a point between the slack and the tolerance can move the chosen penalty,
  `Selection` records how many path solutions were accepted there (`inexact`) and the
  largest as a share of the tolerance (`worst`), over the inner folds and the final path.
- At C2 widths the hand-over to Newton is routine: feature-sign enters one column per step,
  so a penalty where more than 64 columns enter goes to Newton. One call costs at most
  `60 x 51` factorizations of a block of at most the support's size, on one BLAS thread (a
  warm call at q = 10,000 took 6.3 s), plus the last resort's least-squares solves (one at the
  support and one per column on its near-null direction). C2 records Newton's share of each
  cell's wall and the count of last-resort calls.

Measured (`solver-plan-fable.md`, section 6): the stalled problem in 0.24 s through `_lasso`
(KKT `1.1e-13` against slack `4.2e-13`); the n = 500, p = 14 fit in 65 s, killed at 590 s with
one of ten selections done before; the n = 1,500, p = 6 fit bit-identical (feature-sign never
reaches the cap there). The fallback's buffers (`gram[:, J]`, the shifted block and its factor,
at most `3 q^2`, measured 2.0 to 2.8 `q^2`, the last resort included) fall inside the lasso
phase's `5 q^2` of section 3.

With more columns than rows the solution need not be unique (Tibshirani 2013, Lemma 1): the fit
and the l1 norm are unique, the coefficients and so the selected columns may not be. The current
solver then returns whichever solution its iteration reaches, and so will the new one; tests in
that regime compare the fit and the l1 norm.

Threads (X154-F3): the path runs inside `thread_limit(1)` from `cleverly/learners/_threads.py`,
which avoids the save/restore race that module documents. Moment and TSQR builds outside the
solver keep the user's setting.

Groundwork measured on the branch (one BLAS thread, harness law "point", L0 learners):
n = 600, p = 10 went from 13.7 s to 7.6 s with the estimate and SE equal to all printed digits;
n = 1,000, p = 20 completed in 427 s under cProfile (baseline over 28 min, censored), with the
time in dense active-set solves (140 s), 60 eager LARS paths (115 s) and the fallback's least
squares (37 s). The lazy LARS above, and the miss path of section 5, target those three.

### 2.3 The collinearity screen on an R factor

`independent_columns` (`_working_basis.py`, called at lines 447 and 467) scales columns to unit
norm, projects out the fixed columns and runs a pivoted QR with a relative pivot tolerance of
`1e-10`. For `A = Q R` with `Q` orthonormal, `A` and `R` have the same column norms, the same
projections onto the span of any column subset and the same residual norms, so a pivoted QR of
`R` picks the same pivots with the same diagonal in exact arithmetic. `R` comes from sequential
TSQR over row blocks (Demmel et al., Section 2.1). A pivoted Cholesky of the Gram is not used: it
squares the condition number, so it cannot resolve the `1e-10` relative tolerance.

Exactly dependent columns. Inside a group of exactly dependent columns (duplicates, or a
one-hot encoding with equal level counts) the pivoted QR's choice is set by rounding, in the
dense code and here alike (reviews 1 and 2: different kept members in 28 of 300 duplicate trials
and 131 of 300 one-hot trials, with the same span). No tie rule is added: none is defined for the
bias dictionary's assembled R, and a rule would itself change kept sets against `bcf54f01`.
Contract: same rank and same span always; the same kept set on dictionaries without dependence
at or below the tolerance (the default `WorkingBasis` on continuous covariates). C1 counts any kept-set
difference as a mismatch.

Bias dictionary. With external rows in both arms the bias dictionary is `[phi, A phi]` up to a
column permutation (`bias_columns`). On the bias rows split by arm it is `[P0, 0]` on the control
rows and `[P1, P1]` on the treated rows, so its R factor is the R factor of
`[[R0, 0], [R1, R1]]` from the per-arm R factors of `phi`, and its moments are
the arm sums assembled the same way. With controls only it is `phi` on the control rows. The
bias problem thus never streams the `2 q_e`-wide columns.

## 3. Code

`src/cleverly/estimators/_working_basis.py`

- `WorkingDictionary.fit` (lines ~400-485): streamed pass for support counts per group
  (`supported_columns` gains a counts entry point), per-arm TSQR R factors of
  the supported `phi` columns, then `independent_columns` on their stacked copy (which runs
  the pivoted QR on it). The bias factor is filled in place, in its final column order and only
  at its supported columns, from the bias rows' arm factors at the kept `phi` columns. Those are
  the selection rows' factors when every selection row is a bias row (both arms external) or the
  control factor (controls only); otherwise the bias rows' own TSQR. Every arm factor is
  released once the bias factor is filled, before the bias screen runs. It takes an already fitted basis
  from the guard. `supported_columns` and `independent_columns` keep their matrix signatures
  (`tests/unit/test_atmle_engine.py:448` calls them).
- `phi(covariates, columns=None)` / `psi(...)`: row-block generators and column-sliced forms.
  `WorkingBasis.transform_columns(X, cols)` builds only the requested columns; a user transformer
  is transformed by row blocks and sliced.

`src/cleverly/estimators/atmle.py`

- `_RLoss` becomes the moment-based problem of section 2.1 over a block source;
  `penalty_grid`, `lasso_solutions`, `kkt_residual` keep their public signatures (dense arrays
  wrapped as one block).
- `select_working_model(source, ...)`: dense arrays remain accepted. Builds the full problem and
  each fold's problem in turn, streamed risk with deduplicated coefficients, streamed final KKT.
- Solver changes of section 2.2 (`_feature_sign` step cap, `_lasso`, `path`'s KKT check,
  `_newton`, `_refine`, `_shifted_factor`, `_soft`; `_coordinate_descent` removed;
  `_support_solution` kept as the last resort, docstring rewritten).
- `_arm_factors` keeps the first `min(rows, q)` rows of each block's R (`scipy.linalg.qr` with
  `mode="r"` returns the full trapezoid, which would grow with the rows: review 6).
- `_select` (line 2439) and `_unit` (line 2523): block sources; `_unit` builds only the selected
  columns.
- The guard: `_selection_budget(checked, basis, split, form, inner_folds, max_memory_bytes)`
  called in `_fit_kept` before the first `_nuisances_on` (line 2274) and in `plan_trial_effect`
  (`atmle_result.py:922`), both from the same function so `peak_bytes` equals the guard's figure;
  `_units_budget(...)` called in `_fit_kept` after the selections and before the first `_unit`.
  The budget reaches `_fit_kept` and `fit_adaptive_tmle` as a `max_memory_bytes` keyword from the
  method translation.
- Peak models (bytes above the arrays already held), written from the buffers the code holds,
  before any run; `q_e`, `q_b` are the pre-screen widths, `B` the block bytes (32 MiB, a module
  constant), `C` the solver's step chunk (64 MiB, a module constant):
  - dictionary phase: `D` elements, the larger of two stages, plus `2 B` bytes for a TSQR block
    and its QR copy:
    the effect screen, `12 q_e^2` (the two arm factors `2 q_e^2`, their stacked copy `2 q_e^2`,
    and `independent_columns` on that `2 q_e x q_e` input at 4 times its size, which review 4
    measured: scaled copy, residual, `scipy.linalg.qr`'s working copy and its returned factors);
    and the bias screen, `5 q_b^2` (the bias factor `q_b^2` and `independent_columns` on it,
    `4 q_b^2`), the arm factors having been released as above (while the bias factor is
    filled, the arm factors at the kept columns, at most `2 q_e^2`, and the bias factor are
    held: `1.5 q_b^2` with both arms external);
  - lasso phase, for the larger model at `q = min(q_b, rows)`, since the kept width is at most
    the selection rows (`q_e` for the effect model): one problem's Gram `q^2`, the Schur
    product's temporary `q^2`, feature-sign's active-set buffers (`G[:, A]`, `G_AA` and the
    solve's copy, at most `3 q^2`): `5 q^2`; with LARS, `7 q^2` at `min(q, W)` (LARS's buffers
    and its path, `6 q^2`, replace the Schur temporary and feature-sign's buffers while it runs;
    afterwards its starts, `100 q`, and feature-sign's buffers are below that);
    plus the step chunk `C` and a block `B`;
  - units phase (the second check): `4` arrays per unit (`phi`, `psi`, `psi0`, `psi1`) at the
    selected widths over the form's `V n` unit rows (`n` rows for `form="pooled"`).
  The pre-learner prediction is the larger of the dictionary and lasso phases. With `W` defined
  from `D`, the LARS term never exceeds `max(D, 7 x 5,800^2)` elements. Each prediction
  is an upper bound by design; `factor = 1.5` states its looseness in the refusal.
- `methods.py` `AdaptiveTMLEMethod`: read `runtime.max_memory_bytes` (drop it from the refused
  unread fields); docstring; `memory_budget_refusal`'s list of guarded fits (`methods.py:1445`)
  gains adaptive TMLE.
- `_planned_fits.py`: `PlannedFits.peak_bytes: int | None = None`; adaptive TMLE fills it and
  adds to `notes` the widths per selection, the lasso work (`selections x 2 x (K + 1)` problems
  of 100 penalties) and that a second memory check reads the selected widths after the
  learners; the `peak_bytes` docstring says the same.

Block size: rows per block `max(1, 32 MiB // (8 q))`, a module constant. A problem that fits one
block runs as one block (every registered study's problems do: n = 4,000, p up to 3).

## 4. Tests

Fast suite, new `tests/unit/test_atmle_streamed.py` unless noted. Tolerances on matrices are
norm-relative (`||A - B||_F / ||B||_F`); review 1 measured an entrywise relative difference of
`2.5e-11` and a norm-relative one of `1.8e-15` between two correct forms.

1. **Moments equal the dense problem.** Random problems (k = 1 and 2, weights with zeros, a
   column constant on informative rows only, a constant column): `G`, `b`, `usable`, `scale`,
   `lambda_max`, the collinear-unpenalized `ValueError` and the grid match a dense reference
   written out from the `bcf54f01` formulas in the test, `1e-12` norm-relative, for one block and
   for `block_rows = 7`.
2. **Centering witnesses with mutation controls.** (a) k = 1: a transformer emitting
   `2026 + 1e-4 N(0,1)` and `1e4 x` columns; the moment problem matches a long-double reference
   to `1e-9` norm-relative; a mutation that skips centering exceeds `1e-6` (noise scale fixed so
   the gap is several orders). (b) k = 2: an `A * (2026 + 1e-3 N(0,1))` column with
   `force_arm=True`; per-arm centering matches to `1e-9`, and a mutation using global centering
   fails with the `2.8e-4` error review 1 measured. (c) With offset `2026` and noise `1e-4` (fixed), responses with a nonzero component in
   the unpenalized span (`mean(r/m)` and the arm means of `r/m` away from zero), with a mutation
   that drops the Schur correction of `b` and fails. (d) The default k = 1 bias assembly with
   offset columns. (e) An exactly collinear k = 2 problem refuses on every one of 100 seeds.
3. **Unpenalized coefficients.** k = 1 and k = 2 with nonzero centering offsets: original-scale
   coefficients match the dense `coefficients` to `1e-10` norm-relative.
4. **Risk ties.** A fixture whose top 20 penalties have identical fold solutions with a nonzero
   intercept: the chosen penalty index equals the dense reference's exactly, over 3 block sizes;
   a mutation that lowers by one ulp the risk of every tied penalty other than the largest (the
   dense choice)
   (`np.nextafter(risk, -inf)`, a deterministic stand-in for a kernel that splits ties) fails the
   index check.
5. **Path solver.** (a) n > q, well-conditioned fixtures (condition of `G` below 1e6): every
   grid solution meets `_slack`, coefficients match the `bcf54f01` solver's to `1e-8`
   norm-relative, supports equal. (b) q > n: the reference is the `bcf54f01` solver copied verbatim into the test
   helper, run on small q > n problems it finishes, and scikit-learn
   `Lasso(fit_intercept=False, precompute=True, tol=1e-14, max_iter=10**6)` on the equivalent
   least-squares problem; the fits `z c` and the l1 norms match to `1e-8` (Tibshirani,
   Lemma 1); supports are not compared. (c) A tie law (two identical columns, hinges at equal
   knots) exercises the LARS degenerate path and the polish. (d) LARS stopped by `max_iter`
   (forced small through a monkeypatched constant): every penalty still meets `_slack`.
6. **Segment objective.** The closed form equals `_lasso_objective` at every crossing to `1e-12`
   relative on random segments; a mutation dropping the `t^2` term fails.
7. **TSQR screen.** Kept sets equal the dense screen's on matrices without exact dependence,
   including near duplicates at `1e-9` relative (above the tolerance); on matrices with exact
   duplicates, one-hot groups and near duplicates at `1e-11` (below the tolerance, so dependent
   for the screen), rank and span equal (projection residual
   below `1e-10`).
   The per-arm bias R equals the dense bias R up to row signs; a mutation dropping the `R1` in
   the upper-right block fails.
8. **Selection equivalence.** `tests/unit/test_atmle_selection_equivalence.py` changes contract
   (it compared bit for bit against a reference built from the public helpers, which now share
   the new path). Its tests whose subject is gone are removed and named in the PR body: the
   `xu` copied-once test, the slice-count test and the no-column-copy-during-folds test, which
   check the dense implementation's memory behaviour. It keeps the dense `bcf54f01` algorithm
   in `tests/unit/_atmle_dense_reference.py` (the verbatim copy) as the reference and compares
   selected sets exactly on its fixtures (none has exact dependence), the penalty index exactly,
   risks to `1e-10` relative and coefficients to `1e-8`,
   on its existing fixtures plus the tie fixture of test 4. Its memory bound test becomes the
   streamed bound.
9. **End-to-end equivalence, live reference.** On the fixtures of `test_atmle_engine.py` and
   `test_atmle_workflow.py`, one fit with the new code and one with
   `monkeypatch.setattr(atmle, "select_working_model", dense_reference)` (and the dense
   dictionary), on the same nuisances: estimate, SE, selected names and diagnostics equal to
   `1e-8`. No value is pinned from a past commit.
10. **Guard.** `max_memory_bytes` below the prediction refuses before any learner (a counting
    learner records zero fits) with `check_memory_budget`'s text and the alternative, whose
    figures match a fit of `WorkingBasis(interactions=False)`; a budget above fits;
    `planned_fits(...).peak_bytes` equals the guard's figure and `notes` names the widths and the
    lasso work. The second check refuses after selection, with the selected widths, when the
    budget lies between the pre-learner prediction and the units' bytes (fixture: p = 4,
    `form="cv"`, `B` and `C` patched to 1 MiB, so the prediction is about 2.5 MB, and n about
    20,000, so the units' `V n` rows at the selected widths, `V n (sel_e + 3 sel_b) 8` bytes,
    exceed it; the test asserts that ordering before setting the budget between the two
    computed figures). Tightness fixture (p = 14, n = 500, `form="cv"`, so a selection has
    400 rows, more than its pre-screen bias columns, and the test asserts the screen keeps at
    least 0.9 of them; LARS forced by patching `_STALLED_STEPS` to `-1`, and `B` and `C` patched
    to 1 MiB so the `q^2` terms dominate; the fit stops after its first selection, about 25 s):
    the tracemalloc peak of that selection is at most the prediction and at least 1/1.5 of it
    (review 6 measured 0.88 on the larger p = 30 fixture, which took over an hour); a mutation that drops the `q^2`
    terms makes the prediction fall below the measured peak and fails. A per-selection width witness: a covariate with exactly 9
    values on all rows and 8 on one selection's rows gives the selection's own width.
11. **Fold-path refusal.** Feature-sign and `_newton` patched to return their start: the fold
    path raises the KKT refusal; control: the unpatched solver does not refuse on the same data.
    The fold residual is `_optimality` on the fold's standardized `G` and `b`, not a row pass.
12. **Threads.** Inside a patched `_lasso`, `threadpoolctl.threadpool_info` shows BLAS at one
    thread; the user's limit is back after the fit.
13. **Newton fallback** (`test_atmle_engine.py`, from `solver-plan-fable.md` section 8): a
    committed rank-deficient witness on which feature-sign cycles, solved to `_slack` with a
    control patching `_newton` to its start; fit and l1 norm independent of the start, not the
    coefficients; `_refine` from a perturbed exact solution reaches the slack, with a
    sign-flipped correction as control, and refuses a wrong support; the shift is load-bearing
    (`cho_factor` of the unshifted block of a support wider than the rank raises); agreement
    with the reference on the well-conditioned `witness()` to `1e-10`; `_FEATURE_SIGN_STEPS`
    patched to 1 keeps a selection's penalty and columns, with `_newton` disabled as control;
    the existing near-duplicate and dependent-direction tests retargeted to `_newton`; with
    `_refine` and `_support_solution` both off, Newton misses the slack on the witness (they are
    load-bearing); a memory witness: a near-duplicate pair at q = 300 sends `_newton` to its
    last resort, and its tracemalloc peak stays within `4 q^2` (the lasso share less `G`; a full
    SVD reads about 8); `Selection.inexact` and `worst` are zero on clean data and positive when
    `_lasso`'s solutions are nudged by `1e-10` relative; a `LinAlgError` from the shifted
    factor ends the outer step without raising.
14. **TSQR factor shape.** `_arm_factors` on 3,000 rows returns `q x q` factors.

Shared tests whose entries change, noted in the PR body: `test_atmle_refusals.py:381` (adaptive
TMLE no longer refuses `max_memory_bytes`) and the engine-option table in
`tests/unit/test_method_engine_options.py`.

## 5. Studies and comparison

No registered study's law changes. The two registered adaptive TMLE studies are
`adaptive_tmle_trial` (2,800 replicates, 17 scenarios, 24,739 s wall in its run log) and
`adaptive_tmle_selective` (2,400 replicates, 83,323 s wall).

**C1, full regeneration run with an in-process equivalence check.** Both studies are run in
full with the candidate code from their declarations (law, n, learners, folds, seeds). Inside
each replicate, every call of `select_working_model` and `WorkingDictionary.fit` also runs the
dense `bcf54f01` reference on the same inputs. The reference is
`tests/unit/_atmle_dense_reference.py`: `_RLoss`, the feature-sign and coordinate-descent
solvers and `select_working_model` copied verbatim from `bcf54f01` (imports adapted only), plus the
`bcf54f01` dictionary screen (`WorkingDictionary.fit`, `supported_columns`,
`independent_columns`, `bias_columns`, with the helpers `fit` calls, `minimum_support`,
`_with_constant` and `_names`: the whole `bcf54f01` module copied verbatim into
`tests/unit/_atmle_dense_basis_reference.py`, imports adapted only), so it shares no solver or screen code with the candidate. The hook
(`tests/canonical/atmle_equivalence.py`) returns the candidate's result or raises the
candidate's error, so the study's values are the candidate's; its timing columns include the
reference's seconds, which the run log's hook note states with the sha256 of the hook and both
reference modules. Before the run, the row thread checks this: one `--fresh` replicate of each
scenario run with and without the hook gives identical per-replicate rows (the run scratch's
`python-rows.csv.gz`) apart from their timing columns `fit_seconds`, `truth_seconds` and
`cell_seconds`; checked on trial (34 rows, `progress.md` 2026-12-07) and by implementation review
2 on five scenarios. The hook's seconds reach the artifacts only through `reported.csv`'s
`mean_fit_seconds`. The fast test
`tests/unit/test_atmle_equivalence_hook.py` shows the hook detects a dropped selected column, a
perturbed dictionary value and a candidate refusal. Declared before the run:

- A dictionary call matches when the kept and support-dropped column sets and the names are
  identical and the kept columns' values (`phi`, `psi` at the observed arm and at both arms, and
  the `columns=` subsets the working units use) agree to `1e-12` relative.
- A selection call matches when the grids agree to `1e-12` relative, the penalty index and the
  selected set are identical, and the coefficients agree to `1e-8` norm-relative.
- A call where the candidate raises matches only if the reference raises the same class.
- A replicate matches when it raised nothing and every call matches. The run matches when the
  summary is complete (every expected replicate recorded: 47,600 for trial, 4,800 for
  selective), no replicate failed, and `$O` holds no `failures.csv`. An incomplete record is no
  result. Any failure is a moved result, whatever its cause, since neither committed record has
  failures.
- The run matches: "study moved: none", meaning unchanged from `bcf54f01`. The committed
  artifacts stay and the run's own artifacts are discarded. The committed artifacts predate
  later changes to the lasso fallback (review minor 5), so the row thread also diffs the run's
  `replicates.parquet` against the committed one on `estimate`, `std_error`, `ci_lower` and
  `ci_upper`, on the venv the committed runs used. Equal values are end-to-end evidence. For the
  cloud run, the tolerance and baseline attribution of "C1 in the cloud, sharded" below
  replace this leg.
- Any replicate mismatches: the study is regenerated in this PR from this run's artifacts
  ("<study> regenerated in #N"), and each mismatch is listed with its cause. The regenerated
  document states that the timing columns include the hook. For `adaptive_tmle_selective`,
  regenerating changes `replicates.parquet`, which the `s6_cv` acceptance by exception pins
  (`tests/unit/test_red_cell_ledger.py`); the exception is then re-pinned to the new run only
  with Eric's renewed acceptance, asked for at once with the mismatch's cause.
- C1 runs on the final code of the PR, from a frozen run branch. Any later change of library
  code reruns C1 before artifacts are committed.
- C1 is evidence for the selection and the dictionary values on these studies' laws. In them the
  collinearity screen drops no column (review M1 probe), and every call has at most 4,000 rows,
  one 32 MiB block, so the TSQR screen, the multi-block streaming of `_Columns`, the
  arm-dependent case and the controls-only case rest on tests 7 and 9 and
  `tests/unit/test_atmle_streamed.py`; the summary's `solver_paths` counts how
  often the LARS starts and the Newton fallback ran.

**C1 in the cloud, sharded (2026-12-15).** The trial ran on the laptop at `874e935c` and
matched in full (47,600 of 47,600, `claude/x141-c1-results`); the selective stopped there at
1,186 of 4,800 (all matching) and the laptop is offline. The code branch has since merged main
(refusal wording, an outcome-learner refusal, `threads_per_fit` plumbing, and learner and nuisance changes that feed every selection), so both studies rerun
on the final code. Neither driver shards, so the hook's `shard` command fits the declared primary
replicates whose replicate number is `i - 1` modulo `k`, with the hook, on `k` cloud runners
(selective 4, trial 2; `brief-c1-cloud.md`). The C1 rule is unchanged: `summarize` over every
shard's records must be complete at 4,800 and 47,600, with no failure and every call matching.
A shard writes no declared artifacts, so the end-to-end check compares the shards' replicate
rows (`compare`) with main's committed `replicates.parquet` on `estimate`, `std_error`,
`ci_lower` and `ci_upper`. Each gap is measured in the committed row's standard errors, so a bound
near zero does not turn rounding into a large gap, and a key is flagged above `1e-10` standard
errors. The hook covers only the selection and dictionary calls, and main's committed rows
(X148-F11 at `65a9ed7f`) predate later learner and inference changes on main, so flagged keys are
attributed by a baseline: `rows/X141/c1/refit_keys.py` refits them without the hook at
`5535a74b` (the main merged into the branch, without X141) and at the run commit, on one
machine. If every refitted key agrees between the two within the same `1e-10` standard errors,
the gaps are main's own drift, not X141's; a key that differs means X141 moved that study, and
"study moved: none" fails for it (the regeneration route below applies). Above 50 flagged keys,
the 50 largest are refitted as a sample, and the reading says so. The selective smoke already
shows the route: `(s6_cv, 0)` is 5e-8 standard errors from main's parquet, and its refit at
`5535a74b` equals the candidate in every printed digit. There
is no property cell, and every control is fitted inside `_primary`, so the shards record every
call a declared run records. The "no `failures.csv`" leg reads each shard's `failures.csv` and
the summary's `replicates_failed`; `summarize` checks the declared key set and slug, not a count.

Cost: one side of each study, about 110 and 370 CPU hours from the run logs, plus the reference
selection (seconds per replicate at these sizes). It runs where it finishes soonest per
`guide/studies.md` ("Where a study runs"), after the study-design review, in run-only threads
with checkpoints, as the project rules require.

**C2, scaling cells** (harness law "point", L0 learners, default method, `TrialATE("pooled")`,
4-core 15 GB cloud machine; BLAS at the default and at one thread). A noise pilot of 5 paired
runs at n = 600, p = 10 fixes the repetition count before the paired runs. Memory acceptance is
on the selection stage's own increment (tracemalloc peak inside selection, and the high-water RSS
after resetting `VmHWM` at the stage marker through `/proc/self/clear_refs`, minus the RSS at the
marker); whole-process high-water RSS is recorded beside it. Every cell must have its measured
increment at most the prediction (the guard's contract: the prediction is an upper bound); the
ratio is recorded. The tightness bound `prediction <= 1.5 x measured` is tested where the model's
terms can all be exercised, in test 10. Thresholds:

| cell | baseline (`bcf54f01`) | candidate acceptance |
| --- | --- | --- |
| n = 600, p = 10 | 10.5 s (X154) | paired wall at most 1.25 x baseline + 2 s; results equal per test 9 tolerances |
| n = 1,000, p = 20 | over 28 min, censored | library overhead (wall minus learner time) at most 2 min, X154-F2's bar |
| n = 10,000, p = 20 | over 30 min, censored | overhead at most 5 min |
| n = 100,000, p = 20 | not attempted | completes; overhead at most 15 min |
| n = 300,000, p = 20 | not attempted | completes; overhead at most 45 min |
| n = 1,000,000, p = 20 | not attempted | completes; overhead at most 2.5 h |
| n = 10,000, p = 100 | 13 GB stop at 43 s | completes; stage increment at most the prediction (about 4.8 GB from the section 3 model at the pre-screen widths `q_e` 5,449 and `q_b` 10,898 of `audit-evidence-X154.md`: dictionary phase `5 q_b^2` x 8 bytes plus `2 B`, LARS admitted at the kept bias width of at most 8,000 since `W` is about 9,200). Wall recorded, no bar: the kept bias width sits near the selection rows, the regime where feature-sign stalls and LARS runs, and a LARS path at q = 1,232 took about 3 s untraced, so by its `q^3` cost a q = 8,000 path may take on the order of 15 minutes; the fit has 5 `cv` selections of up to `K + 1` bias paths each plus the effect paths and the polishing after LARS, so several hours are plausible; a wall over 24 h is a miss, reported to Eric with its profile. A fold-path KKT refusal, if one occurs, is recorded as the cell's outcome and treated as a miss |
| n = 100,000, p = 100 (R0) | not attempted (8.7 GB a copy) | completes on the 15 GB machine (the same 4.8 GB pre-learner prediction plus the units' `V n` rows at the selected widths), or a second-check refusal naming the selected widths, recorded as the outcome; wall recorded |
| n = 100,000, p = 300 | not attempted | refused before any learner, with the computed alternative |

Paired runs (count from the pilot, at least 3) alternate baseline and candidate for the cells
the baseline completes; censored cells run once (no ratio; the candidate's capacity is the
result). The n up to 10,000 cells run in the row thread; the others go to a runner brief. Records
go under `rows/X141/comparison/` with the procedure's fields. The 1M x 500 scope cell is
reported as a guard refusal with its computed peak; no run.

**If a cell misses.** n = 1,000, p = 20 and n = 10,000, p = 20 missing their bars: profile, then
in order (i) a Cholesky factor kept across feature-sign iterations with rank-one updates, (ii)
LARS only for the penalties below the first stall instead of the whole path, (iii) a lower
`_FEATURE_SIGN_STEPS` so stalls reach `_newton` sooner; X154-F2 stays open
until its cell passes, and a remaining miss is reported to Eric with the measured profile. A
memory cell missing: the peak model is corrected from the measured buffers and the guard
re-checked. **If C1 mismatches** beyond the study regeneration it already causes: each
mismatching selection call's inputs are in `$R/mismatch/` (dense basis, multiplier, response,
unpenalized count, inner folds, LARS limit) and its record holds both codes' risks at both
chosen indices. The diagnosis goes in this order: (1) a near-tie, where the two risks at the two
indices agree to `1e-10` relative and both solutions meet the optimality conditions, so the flip
is rounding and the regeneration stands with that cause; (2) a replay of the call with the
candidate, the candidate with `lars_columns=0`, and the reference, which locates a LARS-start
effect; (3) the Newton fallback and its refinement, from the call's `counts`.

## 6. Plots and assessment

No result class, fitted method, engine, target family, estimand or support key is added. Every
plot and every refutation, validation and sensitivity operation on an `AdaptiveTMLEResult` reads
the fit's selections, estimates and influence values, which this row leaves equal to the test 9
and C1 tolerances: unchanged. Operations that refit (refutations that rerun the estimator, the
X130 learner-assessment tools) inherit the guard and the faster solver, and their fast-suite
tests run unchanged. `max_memory_bytes` becomes read by this engine: the refusal tables of
section 4 change.

## 7. Docs

- `docs/technical-reference/adaptive-tmle.md`: the "Differences" paragraph ("the default stays
  small") replaced by the widths at p = 10, 20, 100, 300, the streamed fit's memory and time
  scaling, the guard and its alternative; the solver paragraph (lines 131-140) names the
  closed-form segment objective, the lazy LARS start and the unchanged acceptance; the evidence
  table (about line 577) gains `tests/unit/test_atmle_streamed.py`.
- `docs/user-guide/trial-with-external-data.md`: a "Wide covariate sets" note with the guard and
  `WorkingBasis(interactions=False)`.
- `docs/user-guide/run-time-and-memory.md`: adaptive TMLE joins "Two kinds of fit check their
  memory" and the table of guarded fits.
- `docs/user-guide/settings.md` (line 158): adaptive TMLE reads `max_memory_bytes`.
- `docs/technical-reference/scope-and-refusals.md`: the new refusal.
- Docstrings: `AdaptiveTMLEMethod`, `Runtime.max_memory_bytes`, `PlannedFits.peak_bytes`,
  `memory_budget_refusal`'s list (`methods.py:1445`).
- `docs/roadmap.md` has no X141 section; the delivery is recorded in the technical reference and
  in the plans TRACKER. `python -m tests.docs_impact` decides any further page.

## 8. Order of work

1. Solver changes and tests 5, 6, 11 (X154-F2 and F3); C2 cells at n up to 10,000, p = 20.
2. Moments and streamed selection, tests 1-4, 8.
3. TSQR screen, duplicate rule and per-arm bias assembly, test 7.
4. Guard, `planned_fits`, method field, test 10; then test 9.
5. C1 design review, briefs, runners; remaining C2 cells by runner.
6. Docs, docs-impact, PR with "study moved: none" or the regenerated studies.

Dependencies: none on other rows. X154 reviews the guard's implementation (offered).

## 9. Open questions

1. **Default dictionary at wide p.** Even streamed, the default's cost grows as `n p^4` in time
   and `p^4` in memory (the bias Gram), so 100k x 150 is past 16 GB. Screening or an additive
   default changes the analysis. Recommendation: no default change in this row (review 1
   agrees); after C2 the row reports the measured 100k x 100 time to Eric, who decides whether a
   wide-p default is wanted (a new analysis choice with its own study).
2. **Where the solver work is stated.** Settled: `PlannedFits.peak_bytes` and the existing
   `notes` field.
3. **Block size.** Settled: 32 MiB.
