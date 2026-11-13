# Fix-10 plan: the step search reports false nonconvergence

Rev 2.2, 2026-11-13. Base: cleverly-tmle `main` at `0ffb28e5`. Every `file:line` below is at that
commit. Diagnosis: [diagnosis.md](diagnosis.md). Prototypes run for this plan are in this folder
(section 0.3). Review of rev 1: [plan-review.md](plan-review.md).

## Rev 2 changes

| finding | fix |
| --- | --- |
| B1. The OSP step-bound cell is result-determining, and rev 1 filed it as a result-neutral edit | Row-owner decision: a targeted regeneration of `binary_ss_newton_step_bound__widened` under "Targeted regeneration record". Section 5.2 is now a declaration for design review: the cell, the keys, unchanged seeds, a paired base and head refit, acceptance, budget, commands, what the runner commits, and what forces a complete regeneration. The `provenance-revisions.md` row is gone. Q7 flags a fact the decision may want to weigh: the complete study run took 1,168 s wall |
| M2. Two `test_x22_derivative_strategy.py` tests pin the floor | Added to 4.2 and reworked at `max_iter=50`. The declared walk stops at 25 iterations and the relative walk is still at 1.25e-6 (12,500 times `tol`) under both the old and the new step, so they still test the derivative strategy's rule and not the floor (measured) |
| M3. The literal `walk_loss` split raises `RuntimeWarning` (`0 * -inf`) | `_walk_weights` returns `(counted, base)` with the weight unzeroed. `walk_loss`, the slope and `mass()` all compute `where(counted, base * x, 0)`, the shipped product and mask. X70's hook is `base = inputs.node_weights()`. Test 4.3 check 6 adds a full cell with a not-at-risk unit (3.2, 4.3) |
| M4 / Q3. The acceptance cannot be met as written | The definition of done becomes the row owner's text (2.6), with every measured count including the reviewer's `GridLaw(causes=2)` numbers. The row owner updates TRACKER and tells Eric. The default `max_iter` and the direction do not change. A two-cause no-stall test with a window envelope is added (4.4) |
| m5. The exit rewrite reaches `step_search=False` | The new exit applies under `step_search` only, and the fixed step keeps `max|step| <= tol`. Fixed-step bit-identity test added (3.1, 4.2) |
| m6. The "`-inf` mask dropped" mutation is equivalent | Dropped, with the reason. Replaced by "`moved` forgets the `-inf` hold" (4.3) |
| m7. The `rtol=1e-6` control does not fail the 1e-20 root | The `rtol` control now targets the 0.3 and 1e-9 roots (4.1) |
| m8. The hazard call's descent check is not under test | A spy test that the hazard step passes `loss` and a positive `mass`, and a `mass=0.0` mutation against the 4.4 walk (4.4) |
| m9. The OSP refit compared head with committed rows at `rtol=0` | Paired base and head refit in one environment, compared at `rtol=0`. Base against committed rows is a separate stack check at the replay tolerance (5.2) |
| m10. The contraction gate had 1.6 times margin | One-cause: strict decrease plus a decades-per-iteration gate at 10 times margin. Two-cause: window maxima falling at least 6.5 times per 10 iterations against a measured 65 (4.4) |
| nits 1-4 | updater 9 added (0.1); 3e-11 is absolute (0.3); the call is `collaborative.py:553` (3.2); the no-change exit compares `current.observed[mask]` (3.1) |
| Rev 2.2, review 2 majors 1 and 2, minors 1 and 3, nits 1 and 2 | 5.2: clause 3 has per-column absolute limits (estimate 1e-6, SE 1e-9, residual 1e-5) and clause 4 is exact (the baseline rows with the regenerated cell swapped in, re-summarised, must give the regenerated `properties.csv` byte for byte; verdicts and counts exact). Clause 5 adds `dependency_lock_sha256` and the configuration. `check_osp_regeneration.py` is written, with its own controls (`controls` mode); after the implementation review, clause 3 also requires at least 50% of the cell's estimates to move, and the controls add the restamped baseline and clause 5's commit and clean-tree checks. The runner brief names the checker's path, pulls the plans repo, captures the background run's exit code, gives the polling command, states the expected wall time and a stop rule, and restores tracked files on relaunch. 4.3: the "`moved` forgets the `-inf` hold" mutant is equivalent too; it is replaced by "the slope's own moved state forgets the hold" while the loss keeps it, which fails check 1 (implementation) |
| Rev 2.1, Q7 (row-owner decision) | `option-stopping-point` gets a complete regeneration with its own declared driver. Every row outside the step-bound cell must be byte-identical to the committed artifacts, and the step-bound cell may differ only at the 1e-8 scale with no flag flips. The targeted-regeneration tooling of rev 2 (5.2.1 to 5.2.4) is dropped, and 5.2 is now a runner-brief draft |
| Rev 2.3, clause 5 (after the run) | The run failed clause 5 only: the manifest's `study` reads "Stopping rules on point TMLE" where the baseline reads "stopping rules ...". Main capitalised the record's display name after the baseline run (baseline code `51c8758a`, main `0ffb28e5`); our diff does not touch it and it moves no result. Clause 5 now compares `study` with `STUDY.name` read by git from the declared module at the run commit, the restamp control writes that name, and a renamed-study control fails clause 5. All 12 controls OK at `3f6ece6` (`check_osp_controls.log`) |

## Summary

`step_bound=` with `step_search=True` takes the step length as the minimiser of the loss along the
normalised score `d` over `[0, delta]`. Both sites find it with SciPy's bounded Brent minimiser
on loss values. That search cannot place the minimiser closer than about `sqrt(eps)` (section 2.1),
so the walk stalls at a relative score of 1e-9 to 1e-8 and reports `converged=False` at the default
`tol=1e-10`. This row keeps the semantics (the length is still the minimiser over `[0, delta]`) and
changes how it is found: the length becomes the root of the exact slope of the loss along `d`,
found by a bracketing root finder to machine precision. The walk then contracts linearly down to a
round-off floor near 1e-16, and the false nonconvergence goes away. Prototypes reproduce this at
both sites (section 0.3).

## 0. Sources read

### 0.1 tmle3 semantics, as the code and the fixture record them

- `src/cleverly/fluctuation/iterative.py:939-955` (`_bounded_step` docstring): the step is `t* d`
  with `d = s / ||s||_2`, and `t*` minimises the weighted mean quasi-loss
  `-sum_i w_i [y_i log p_i + (1 - y_i) log(1 - p_i)] / sum_i w_i`,
  `p_i = expit(offset_i + t (H d)_i)`, over `t in [0, delta]`. Without the search, `t* = delta`.
- `tests/canonical/option_fixtures/tmle3_updater.R:104-114` (tmle3 0.2.0, commit `ed72f8a`):
  `fit_submodel` under `constrain_step` calls `optim(method = "Brent")` on `[0, delta_epsilon]`
  (or uses `delta_epsilon` itself when `optim_delta_epsilon` is FALSE). `collapse_covariates` is
  `H %*% (ED / norm(ED, "2"))`.
- `tests/canonical/option_fixtures/tmle3_updater.json`, `updaters[4]`, `[5]`, `[8]` and `[9]`
  (`optim_delta_epsilon = TRUE`, `delta_epsilon = 0.01`): every recorded tmle3 step has length
  `0.009999991303221028`. That is 8.7e-9 short of the bound, so tmle3's own `optim` carries the
  same `sqrt(eps)` resolution. The exact step lands on `0.01` exactly, which is the minimiser
  `tmle3` describes. The parity tolerance on cumulative epsilon is 1e-6
  (`tests/canonical/option_fixtures/parity.py:74-75`), 50 times this gap.
- `src/cleverly/longitudinal/hazard.py:1698-1708` (`_bounded_hazard_step` docstring): the same
  step on the per-horizon hazard fluctuation, with `walk_loss` as the loss and `h` held fixed.

### 0.2 SciPy (installed 1.18.1, read from the package)

- `scipy.optimize.minimize_scalar(method="bounded")` is `_minimize_scalar_bounded` in
  `scipy/optimize/_optimize.py`. Its step tolerance is `tol1 = sqrt_eps * abs(xf) + xatol / 3`, and
  every new trial point is at least `tol1` from the current best: `x = xf + si * max(abs(rat), tol1)`.
  So the method cannot resolve below `sqrt(eps) * |x| + xatol / 3`, whatever `xatol` is. With the
  shipped `xatol = 1.49e-8`, `xatol / 3 = 4.97e-9`, which is the 5.04e-9 to 9.26e-9 grid the
  diagnosis saw.
- `scipy.optimize.brentq` docstring: the root satisfies `np.isclose(x, x0, atol=xtol, rtol=rtol)`.
  `xtol` must be positive. `rtol` cannot be below its default `4 * eps`. `maxiter` defaults to 100.
  With `full_output=True, disp=False`, non-convergence is reported in `RootResults.converged`
  instead of raising. Brent's method keeps a bracket with a sign change at every iteration, so on
  a function with jumps it converges to a point where the computed sign changes. A scratch check
  with `xtol=np.finfo(float).tiny, rtol=4*eps` found roots 0.3, 1e-9 and 1e-20 of
  `expm1(5 (t - r))` on `[0, 0.5]` to a relative error of at most 1.5e-16, in 5 to 11 calls.

### 0.3 Prototypes in this folder

Run from the cleverly-tmle root with `PYTHONPATH=.` and `.venv/bin/python`.

| script | what it shows |
| --- | --- |
| `diag_step_search.py` | the diagnosis (stall of the shipped search) |
| `proto_step_point.py old\|new` | the point fit with the exact step on the six fits of `TestRelativeReachability` |
| `proto_step_point_reference.py` | the exact-step walk against an independent bisection reference |
| `proto_step_hazard.py <law> <causes> old\|new <max_iter>` | the exact slope of the hazard walk, its check against differences, and the walk |
| `proto_osp_paired.py K` | the `option-stopping-point` step-bound cell refitted with the old and the new step |

Measured on this machine (4 vCPU):

| fit | shipped search | exact step |
| --- | --- | --- |
| point fits of `TestRelativeReachability` (2 frames x 3 bounds), default `max_iter=20` | 0 of 6 converge; final relative score 1.3e-9 to 8.2e-9; with `max_iter=1000`, 35 to 145 iterations | 6 of 6 converge in 5 to 8 iterations, the same walk at `max_iter=1000` |
| point walk `setting()` of `test_step_bound.py` against a bisection reference | not compared (the shipped reference is the same bounded search) | largest gap 2.5e-12 in `epsilon` and `Q*` over 8 steps at `delta` 0.15 and 0.3; 2.2e-16 at 0.05 |
| point walk `setting()`, `tol=1e-300` | | ends by the zero-length rule at a relative score of 5e-18 to 8e-18 |
| hazard, `PointLaw("survival", 2)` (n = 2,048), one cause, `step_bound=0.5`, `tol=1e-10` | horizon 1 converges by chance at 39 iterations; horizon 2 unconverged at 60 (2.7e-9) | horizons 1 and 2 converge in 6 and 12 iterations |
| hazard, `survival_law()` (n = 32,768), one cause | horizons 1, 2 converge by chance at 34, 42; horizon 3 unconverged at 60 (8.6e-9) | 6, 12, 17 iterations |
| hazard, `survival_law(causes=2)` | (not run) | horizons 1, 2, 3 converge in 38, 43, 78 iterations (linear rate, section 2.6) |
| hazard, small law, two causes, horizon 2 | | 43 iterations; window-of-10 maxima fall 68, 846, 65, 91 times; median two-step ratio 0.42 |
| hazard, X70 `GridLaw(causes=2)` at `953fe59` (reviewer, `max_iter=1000`) | | `{"one": 1}`: horizons 1, 2 in 24, 72; `{"zero", "one", "two"}`: 33, 101; every fit `failure=None`; two-step ratios 0.2 to 0.72 |
| point, X22 derivative walk (`derivative_fit(step_bound=1.0)`) | relative unconverged at 100 (4.07e-9); declared rule stops at 25 | relative converges at 98; declared at 25; relative at iteration 50 is 1.25e-6 under both |
| hazard, small law, `tol=1e-16` | | relative score falls to 2.6e-16 to 2.7e-16, then the step finds no descent and the walk stops |
| hazard slope against central differences of `walk_loss` (h = 1e-6) | | agree to 3e-11 absolute (5e-10 relative at worst) at three lengths, both laws, one and two causes; `g(0) = -||s||` to 1.5e-14 relative |
| cost per step (hazard) | 37 to 38 loss evaluations | 16.5 to 20.5 slope evaluations (24 to 33 at the round-off floor); 0.52 s per iteration against 0.66 s on `survival_law()` |
| cost per step (point) | 8 to 37 loss evaluations (median 32) | 8 to 13 slope evaluations |

## 1. Scope

### 1.1 What ships

1. A shared step-length routine `_line_step` in `src/cleverly/fluctuation/iterative.py` that takes
   the slope of the loss along the direction and returns the minimiser over `[0, delta]` as the
   root of the slope, to machine precision (section 3.1). It replaces `_STEP_SEARCH_XATOL` and the
   two `minimize_scalar` calls.
2. The point fit's `_bounded_step` (`iterative.py:930-996`) supplies the exact slope of its
   quasi-loss.
3. The hazard walk's `_bounded_hazard_step` (`hazard.py:1690-1727`) supplies the exact slope of
   `walk_loss` through the clip, including the ratio-keeping shift, bounded nodes, full and empty
   cells, and per-node weights. Because clipping can make the hazard line loss non-unimodal, the
   hazard call also passes the loss, and `_line_step` checks descent (section 2.5).
4. `walk_loss` reads its per-(unit, node) weights and its terms through two helpers that the slope
   also reads (section 3.2). The refactor is bit-identical. X70 part (c) then changes only the
   weights helper.
5. The point walk's "step moves nothing" exit (`iterative.py:1105`) compares the step with `tol`, a
   relative-score quantity. With an exact length the step shrinks with the score, so that exit can
   end a walk unconverged before the score reaches `tol`. Under `step_search` it becomes a literal
   test: the length is zero, or no observed prediction on the fitted rows changed. The fixed step
   keeps the shipped test (section 3.1).
6. Tests (section 4), docs (section 6), and the study check and record (section 5).

### 1.2 Out of scope

- The direction. The walk stays steepest descent along `s / ||s||_2`, as `tmle3` does. With several
  targets the rate depends on the spread of curvatures across the score columns, and two-cause
  hazard fits can need 40 to 80 iterations (section 2.6). That is honest slow convergence, not a
  false report, and a different direction would change the method `tmle3` defines.
- Loosening `tol`, or any change to the default `max_iter` (decision, not reopened).
- The shrink of `apply_logistic` (`iterative.py:1238-1249`) after a point step, and the clip of
  `quasi_loglik` at 1e-15 (`fluctuation/_score.py:165-168`). The line search ignored both before,
  and still does (section 2.3).
- `step_bound=None` paths: the Newton point solver, `_secant_step` and the inner fallback of the
  hazard walk, and the one-step walk. They do not call the changed code.
- `SurvivalCTMLE` and `SurvivalDRTMLE`, which refuse `step_bound=`
  (`longitudinal/collaborative.py:1666`, `longitudinal/drift.py:1211`).

No refusal is added or changed.

## 2. Numerics

### 2.1 Why minimising loss values floors at `sqrt(eps)`

Near its minimiser `t*` the line loss is `L(t* + u) = L(t*) + L'' u^2 / 2 + O(u^3)`. A computed
`L` carries rounding of about `c eps |L|` (a sum of n terms, `c` a small multiple of `log2 n`). Two
lengths whose loss difference is below that rounding are indistinguishable, so any method that
compares loss values places `t*` only to `|u| ~ sqrt(2 c eps |L| / L'')`. For the mean losses here
(`|L|` and `L''` of order 0.1 to 1) that is 1e-8 to 1e-7. SciPy's bounded method adds its own floor
`sqrt(eps) |x| + xatol / 3` (section 0.2). No `xatol` removes either.

The score left along `d` after such a step is `L'(t* + u) = L'' u`, of order
`sqrt(2 c eps |L| L'')`, about 1e-8 in relative-score units. The next direction is nearly the same
`d`, so the walk wanders at that level. This is the 1e-9 to 1e-8 band of the diagnosis.

### 2.2 The slope-root step and its floor

The minimiser is the root of `g(t) = L'(t)`. The slope is computed without differencing, so its
rounding is `eps` times the absolute mass of its terms, `eps sum |w G tau| / total` (notation in
2.4). A bracketing root finder decides by the sign of the computed `g`, so it places `t*` inside the
band where `|g|` is below that rounding: the score left along `d` is of order
`eps sum |w G tau| / total`, which is `eps` times the score scale up to a small factor. With
`brentq(rtol=4 eps, xtol=tiny)` the length is resolved to `4 eps |t*|` relative, with no absolute
floor, so a step of 1e-20 is still exact (section 0.2).

Measured floor (section 0.3): the hazard walk's relative score falls to 2.6e-16 and the point walk's
to 5e-18. Below that the computed `g(0)` is no longer negative, `_line_step` returns 0, and the
walk ends by its no-move rule. That is 6 orders of magnitude below `tol = 1e-10`.

### 2.3 The point fit's slope

With `c = x d` (the fit's own covariate, `x = fit_submodel.observed[mask]`, so the weighted form's
signs under `target_weights`) and `p(t) = expit(offset + t c)`,

`L(t) = -sum_i w_i [y_i log p_i + (1 - y_i) log(1 - p_i)] / sum_i w_i`,

`g(t) = -sum_i w_i (y_i - p_i(t)) c_i / sum_i w_i`, `g'(t) = sum_i w_i p_i (1 - p_i) c_i^2 / sum_i w_i >= 0`.

Weights are non-negative (`check_weights`, `data/validate.py:567-568`; the weighted form multiplies
them by `|h|`), so `L` is convex in `t` and `g` is non-decreasing. Hence: `g(0) >= 0` means no
descent (length 0); `g(delta) <= 0` means the minimiser is `delta`; otherwise the root is the unique
global minimiser over `[0, delta]`. At `t = 0`,
`g(0) = -(1/total) sum_i w_i (y_i - p_i) (x_i d) = -n ||s|| / total < 0` when `s != 0`, with
`total = sum` of the fit weights over the observed rows, as the docstring at `iterative.py:948-950`
already states.

This is the slope of the unclipped quasi-loss. `quasi_loglik` clips `p` to `[1e-15, 1 - 1e-15]`
(`_score.py:167`) only to keep `log` finite; the clipped loss is flat, and so not convex, past that
point. The test reference already uses the unclipped loss (`tests/unit/test_step_bound.py:125-128`).
The two agree wherever every prediction along `[0, t]` stays inside `[1e-15, 1 - 1e-15]`. The slope
needs no `log`, so it needs no clip.

### 2.4 The hazard walk's slope

Notation at one horizon: the state's clipped logits `eta` (`HazardState.logits`, `(n, T, L, J)`),
the move `m = sum_r d_r basis_r` (`hazard.py:1715`), and the moved state
`state.moved(t m) = clip_logits(eta + t m)` with `-inf` kept (`hazard.py:625-642`). `walk_loss`
reads each unit at its observed level only (`hazard.py:1314-1325`). Write `z = eta_obs + t m_obs`,
`(n, T, J)`, the weight `W[i, k] = w_i` where unit `i` is counted at node `k` (at risk, `w_i != 0`)
and 0 elsewhere, and `total = sum_i w_i` (`hazard.py:1717`). Then

`g(t) = -(1 / total) sum_{i, k} W[i, k] sum_j G[i, k, j](t) tau[i, k, j](t)`,

with `G` the derivative of the node's log-likelihood term in the clipped logit, and `tau` the
derivative in `t` of the clipped logit.

**`G` at an unbounded node.** The term is `sum_j dN_j log h_j + (1 - sum_j dN_j) log h_0`.

- Ordinary cell: `h_j = e^{eta_j} / (1 + sum_l e^{eta_l})`, so the term is
  `sum_j dN_j eta_j - log(1 + sum_l e^{eta_l})` and `G_j = dN_j - h_j`.
- Full cell (`HazardState.full`, `hazard.py:542-546` and 566-570): `h_j = e^{eta_j} / sum_l e^{eta_l}` and
  `h_0 = 0`. Every counted unit of a full cell holds an event (`hazard.py:381-384`), so
  `1 - sum dN = 0`, the term is `sum_j dN_j eta_j - (sum dN) log sum_l e^{eta_l}`, and
  `G_j = dN_j - h_j sum_l dN_l = dN_j - h_j`.

So `G_j = dN_j - h_j` at every unbounded node, with `h` read from the moved state, which applies
the full-cell denominator. (The parent's draft `y_j - h_j sum_l y_l` is wrong in an ordinary cell
for a unit without an event: the derivative there is `-h_j`, not 0.) In a full cell a common shift
`c` of the logits gives `sum_j G_j c = c (sum dN - sum h) = 0`, matching the invariance the
`HazardState` docstring states (`hazard.py:545-546`).

**`G` at a bounded node** (`_quasi_terms`, `hazard.py:1278-1288`). The term is
`sum_j [y_j log p_j + (1 - y_j) log(1 - p_j)]` with `p_j = expit(theta_j)` and
`y_j = (dN_j - l_j) / s_j`, so `G_j = y_j - expit(theta_j) = (dN_j - lambda_j) / s_j`. The term's
second derivative is `-p (1 - p) < 0` for every `y`, including `y < 0` when `l_j > 0` and no event,
so it stays concave in `theta`.

**`tau`, the tangent of `clip_logits`** (`hazard.py:457-494`), taken one-sided from the right
(convention below). Per unit and node, over the causes:

1. The top index `k*`: the largest `z_j`, ties broken toward the largest `m_j` (the one that stays
   largest for `t` just above). `-inf` logits never count.
2. `over`: `top > high`, or `top == high` and `m_{k*} > 0`. A bounded node is never `over`
   (`hazard.py:487-489`).
3. Before the clip: `shifted = z - top + high` and `slope_j = m_j - m_{k*}` where `over`, else
   `shifted = z` and `slope_j = m_j`. The top cause then has slope 0 at `high`.
4. The clip into `[low, high]`: `tau_j = slope_j` where `low < shifted_j < high`, or
   `shifted_j == low` and `slope_j > 0`, or `shifted_j == high` and `slope_j < 0`; `tau_j = 0`
   otherwise (held at a bound, or pushed past it).
5. `tau_j = 0` where `eta_j = -inf` (an empty cell, held at zero). `G_j` there is `dN_j = 0` on
   counted units, and the `where` keeps `0 * finite` with no `nan`.

**One-sided convention.** `g` has kinks where a coordinate reaches a bound or the top cause changes.
Between kinks the active set is fixed, `clip_logits(eta + t m)` is affine in `t`, and `L` is convex.
Kinks in the open interval are a set of measure zero, which the root finder meets only by accident,
so any convention gives the same root. The kink that matters is `t = 0`: clipped logits sit exactly
at `low` or `high` (`clip_logits` writes `high` exactly, `hazard.py:491-493`), so many coordinates
start on a bound. The step moves to `t > 0`, so the right derivative is the one that says whether
moving forward descends. The left derivative would count a coordinate at `high` with `m > 0` as
moving, although the clip holds it, and could report descent where there is none.

**Relation to the score.** With no coordinate held at a bound in the direction of the move,
`g(0+) = -(n / total) d . s = -||s||` (weights have mean one, so `total = n`). The prototype gives
`g(0) = -0.21614520582238236` against `-||s|| = -0.21614520582238556`. A coordinate held at a bound
with an outward move drops out of `g(0+)` and not out of the score, so `g(0+)` can be larger than
`-||s||`, and even non-negative. The docstring at `hazard.py:1705-1706` ("The derivative ... at
zero is `-n ||s||`, so the minimiser lies in `(0, delta]`") is then wrong, and is corrected
(section 6).

### 2.5 Unimodality under clipping, and the descent check

The point line loss is convex (2.3). The hazard line loss is piecewise convex with kinks (2.4), and
it need not be unimodal. A coordinate that reaches a bound drops its term from `g`. If that term
was positive (the coordinate moved toward a bound while its loss rose, `w G tau < 0`), `g` jumps
down at the kink. Constructed example: one unit's contribution rises with slope 0.3 + t until its
logit pins at `t = 1`, and a second unit's slope is `(t - 2) / 2`. The sum descends on `[0, 0.5]`,
rises to `t = 1`, and descends again to `t = 2`.

What a bracketing root finder does then: it keeps `g(a) < 0 < g(b)` and converges to a point where
`g` changes sign from negative to positive, which is a local minimum of `L`. It need not be the
first or the global one. The shipped bounded Brent search is also local, and so is `tmle3`'s
`optim(method = "Brent")`. So neither the semantics nor the old behaviour promise more.

The one property worth guaranteeing is descent: the step must not end above where it started. A
local minimum found by bracketing can sit above `L(0)` when an earlier valley is followed by a
higher plateau. So for the hazard walk `_line_step` checks

`L(t*) <= L(0) + 64 eps A`, with `A = sum |W term| / total`, the absolute mass of the line loss at
`t = 0`.

The slack is needed. On every converged prototype walk the accepted `L(t*) - L(0)` was +1.1e-16 at
the last steps (round-off at a step of 1e-11), so a check without slack would fail at convergence.
`A` and not `|L(0)|` scales it, because a bounded node's quasi-terms can be positive when `y < 0`,
so `L` can cancel. The factor 64 covers `eps log2 N` for N up to 2^64 terms.

If the check fails, the length halves until it passes, at most 64 times, and is 0 if it never
passes. Because `g(0+) < 0`, `L(t) < L(0)` for every small enough `t`, so the halving ends with a
descent step. This step is not stationary, and the next iteration searches again from it. The
fallback runs only when a clip engages inside the step and makes the line loss non-unimodal, which
no prototype walk met. Alternatives considered:

- Falling back to the old bounded search: it is just as local, it reintroduces the constant, and it
  doesn't guarantee descent.
- A first-root search over the kink times: exact, but kinks number up to `n T L J` per step.

The point fit has no check, because its loss is convex.

### 2.6 Rate of the walk, and what Fix-10 does not change

Steepest descent with an exact line search converges linearly. Near the root the factor per
iteration is about `((kappa - 1) / (kappa + 1))^2`, with `kappa` the condition number of the loss
Hessian in `epsilon` restricted to the targets. One target per column with similar curvature (the
one-cause hazard fits, the arm means) gives factors of 3 to 100 per iteration (prototype traces).
Several causes give zig-zag steps: on `survival_law(causes=2)` (six targets), horizon 3 contracts by
about 0.8 per iteration and needs 78 iterations at `tol = 1e-10`. At iteration 20 its relative score
is about 1e-3, so the default `max_iter = 20` reports `converged=False` there, correctly.

**Definition of done (row-owner decision, rev 2).** The row owner updates TRACKER row 1c and tells
Eric. It replaces "fits on the X70 static arms converge at `tol=1e-10`", which no two-cause fit
meets at the default budget. Each clause is backed by measured counts and pinned by a test:

1. No walk stalls above the round-off floor. Tests 4.2 (`test_the_walk_falls_to_the_round_off_floor`)
   and 4.4 (both envelope tests).
2. One-cause fits on the diagnosis law converge within the default `max_iter=20`:
   - `survival_law()` (n = 32,768): horizons 1, 2, 3 in 6, 12, 17 iterations.
   - The small law `PointLaw("survival", 2)`: 6 and 12 iterations.
   - The six point fits of `TestRelativeReachability`: 5 to 8 iterations.
   Test 4.4 (`test_a_searched_walk_reaches_tol_within_the_default_budget`) and 4.2.
3. Several-cause fits converge with a `max_iter` set from the measured rate:
   - `survival_law(causes=2)`: 38, 43, 78 iterations.
   - The small law with two causes: 43 at horizon 2.
   - X70's `GridLaw(causes=2)` at `953fe59` (reviewer's run, `max_iter=1000`): `{"one": 1}` in 24
     and 72, and `{"zero", "one", "two"}` in 33 and 101, at horizons 1 and 2. Every fit has
     `failure=None`, and the two-step ratios are 0.2 to 0.72.
   Test 4.4 (`test_a_two_cause_walk_converges_linearly`).

The consequence for X70: its `step_bound=` two-cause cases need `max_iter` of at least about 150,
or a declared stopping rule. The default `max_iter` and the direction stay as they are.

### 2.7 Cost

| site | before | after |
| --- | --- | --- |
| point, per step | 8 to 37 loss evaluations, median 32 (O(n) each) | `g(0)`, `g(delta)`, and 6 to 11 brentq calls (8 to 13 in all, O(n) each) |
| hazard, per step | 37 to 38 `walk_loss(state.moved(.))` | `g(0)`, `g(delta)`, 14 to 18 brentq calls, plus `L(0)`, `A` and `L(t*)` for the check |
| hazard, per slope call | | one `state.moved` (the dominant cost, as for a loss call), the tangent and the reduction at the observed level, `(n, T, J)` |

On `survival_law()` one cause, an iteration costs 0.52 s against 0.66 s. Walks also take far fewer
iterations (17 against 60 or more at horizon 3).

## 3. Code

### 3.1 `src/cleverly/fluctuation/iterative.py`

- Line 29: import `brentq` instead of `minimize_scalar`, unless something else in the file still
  needs it (grep).
- Lines 925-927: delete `_STEP_SEARCH_XATOL`. Add, with `#:` comments giving the reasons of
  section 2:

  ```python
  #: brentq's smallest admissible relative tolerance, so the root is exact to the last bits.
  _ROOT_RTOL = 4.0 * float(np.finfo(float).eps)
  #: The smallest positive float, so that only the relative tolerance stops brentq.
  _ROOT_XTOL = float(np.finfo(float).tiny)
  #: brentq's iteration cap; the prototypes took 5 to 31 calls.
  _ROOT_MAXITER = 200
  #: The descent check's rounding slack, in eps times the absolute mass of the loss.
  _DESCENT_SLACK = 64.0
  ```

- New `_line_step(slope, delta, *, loss=None, mass=0.0) -> float`, placed above `_bounded_step`,
  with a numpydoc docstring. Sketch:

  ```python
  def _line_step(
      slope: Callable[[float], float],
      delta: float,
      *,
      loss: Callable[[float], float] | None = None,
      mass: float = 0.0,
  ) -> float:
      start = slope(0.0)
      if not start < 0.0:  # no descent, or a nan slope
          return 0.0
      end = slope(delta)
      if not np.isfinite(end):
          return 0.0
      if end <= 0.0:
          length = float(delta)
      else:
          length, _ = brentq(
              slope, 0.0, delta, xtol=_ROOT_XTOL, rtol=_ROOT_RTOL,
              maxiter=_ROOT_MAXITER, full_output=True, disp=False,
          )
          length = float(length)
      if loss is None:
          return length
      ceiling = loss(0.0) + _DESCENT_SLACK * float(np.finfo(float).eps) * mass
      for _ in range(64):
          if loss(length) <= ceiling:
              return length
          length *= 0.5
      return 0.0
  ```

  A brentq result that reports `converged=False` is still a point inside a bracket that changes
  sign, so it is used. The test of section 4.1 asserts convergence on every fixture.
- `_bounded_step` (lines 930-996): keep the signature and the return value. Replace the `loss`
  closure and `minimize_scalar` (lines 984-995) with

  ```python
  def slope(t: float) -> float:
      return -float(np.sum(weights * (y - expit(offset + t * covariate)) * covariate)) / total

  length = _line_step(slope, delta)
  ```

  Rewrite the docstring paragraph at lines 943-950: the length is the root of the slope of the
  loss along `d`, found to machine precision; `delta` when the slope there is not positive; the
  loss is convex because weights are non-negative.
- `_solve_fluctuation_bounded` (lines 999-1140): at lines 1076-1084 keep the length
  (`step, length = _bounded_step(...)`), and keep `before = current.observed[mask]` from before
  the step. At lines 1105-1106, under `step_search`, replace
  `if not met and float(np.max(np.abs(step))) <= tol: break` with: break when `not met` and
  (`length == 0.0`, or `np.array_equal(current.observed[mask], before)`). Only the fitted rows
  enter the score. Under `step_search=False`, keep the shipped test unchanged, so fixed-step walks
  stay bit identical (test in 4.2). Update the docstring sentence at lines 1022-1023 ("when a step
  moves nothing") to say what each mode tests.

### 3.2 `src/cleverly/longitudinal/hazard.py`

- Line 81: drop `minimize_scalar`. Line 102: import `_line_step` instead of `_STEP_SEARCH_XATOL`.
- New `_walk_weights(inputs, *, last_node=None) -> tuple[BoolArray, FloatArray]`: the counted
  mask and the unzeroed per-(unit, node) weight, both `(n, T)`. This is the per-node weight hook
  X70 asked for. On `main`:

  ```python
  base = np.broadcast_to(inputs.weights[:, None], inputs.at_risk.shape)
  counted = inputs.at_risk & (base != 0.0)
  if last_node is not None:
      counted = counted & (np.arange(inputs.n_times) < last_node)[None, :]
  return counted, base
  ```

  The weight is not zeroed outside `counted` on purpose. A term can be `-inf` or `nan` there (a
  not-at-risk unit at a full cell has `none = 1 - sum h` near 0), and `0 * -inf` raises
  `RuntimeWarning`, which `pyproject.toml:122-124` turns into an error (review finding 3). Every
  reader computes `np.where(counted, base * x, 0.0)`, which is the shipped product under the
  shipped mask. X70 part (c) replaces the first line with `base = inputs.node_weights()` and keeps
  `counted = at_risk & (base != 0)`. It then deletes its own `inputs.weighted` branch in
  `walk_loss`, and the slope and `mass()` read its node weights with no further edit
  (section 7).
- New `_walk_terms(state, inputs) -> FloatArray`, `(n, T)`: the log-likelihood terms, lines
  1314-1325 moved unchanged.
- `walk_loss` (lines 1291-1328) becomes
  `counted, base = _walk_weights(inputs, last_node=last_node)` then
  `-float(np.sum(np.where(counted, base * _walk_terms(state, inputs), 0.0)))`. This is bit
  identical and warning identical. The mask is the shipped `counted`. `base * terms` multiplies
  the same `w_i` by the same terms on the same entries as `inputs.weights[:, None] * terms`
  (broadcast or materialised, the elementwise products are equal). The sum runs over the same
  array in the same order. The docstring is unchanged.
- New `_clip_tangent(logits, move, bounds, bounded) -> FloatArray`: the right derivative of
  `clip_logits(logits + t move, bounds, bounded)` at `t = 0`, for `(n, T, ..., J)` arrays, by
  steps 1 to 5 of section 2.4. Its docstring states the one-sided convention and why.
  `proto_step_hazard.py:clip_tangent` is a working draft.
- New frozen dataclass `_WalkLine` (private), built once per step from `state`, `move` and
  `inputs`. It holds the observed-level logits and move, `counted` and `base` from
  `_walk_weights(inputs)`, `total`, and the bounded-node mask. Its methods:
  - `loss(t)`: `walk_loss(state.moved(t * move, bounds), inputs) / total`, exactly the shipped
    closure (`hazard.py:1719-1720`).
  - `slope(t)`: section 2.4. `moved = state.moved(t * move, bounds)`;
    `z = eta_obs + t * m_obs` with `-inf` kept; `tau = _clip_tangent(z, m_obs, bounds, bounded)`;
    `G = events - moved.hazards[rows, :, levels]`; at bounded nodes
    `G = (events - l) / s - expit(moved.logits[rows, :, levels])`; then
    `-sum(where(counted[..., None], base[..., None] * G * tau, 0)) / total`.
  - `mass()`: `sum(abs(where(counted, base * _walk_terms(state, inputs), 0))) / total` at
    `t = 0`, the same form as the loss.
- `_bounded_hazard_step` (lines 1690-1727): under `step_search` build the line and call
  `_line_step(line.slope, step_bound, loss=line.loss, mass=line.mass())`. Keep the `None` returns
  for a zero score and a zero length; a zero length now also covers `g(0+) >= 0`, so the walk in
  `solve_per_horizon` breaks (line 1468-1469) and `_classify` labels it. Rewrite the docstring:
  the root of the exact slope, the right derivative at kinks, the descent check, and when
  `g(0+) = -||s||`.
- `solve_per_horizon` docstring (lines 1395-1402) still holds. Check the "Under `step_bound`"
  sentence and leave it unless a claim moved.

`_bounded_hazard_step` is the only caller of the new helpers. `walk_loss` keeps its callers
(`walk_curve` at `hazard.py:1795` and 1824, and the collaborative selector at
`longitudinal/collaborative.py:553`, imported at :92) at bit-identical values.

### 3.3 Interfaces that do not change

The public API, `Targeting`, `TargetingSpec`, `HazardFit`, `Fluctuation`, the refusals, and the
`step_search=False` path all stay as they are. The fixed step keeps its exit test, and test 4.2
holds it bit identical. `_line_step`, `_clip_tangent`, `_WalkLine`,
`_walk_weights` and `_walk_terms` are private.

## 4. Tests

Tolerance rule throughout: each gate sits at least 10 times above the measured value on this
machine. The implementer measures on the final code and records the measured values in the test
docstring. No gate uses `atol=0` near zero (guide/studies.md, "Design rules").

### 4.1 `_line_step` on synthetic lines (new class in `tests/unit/test_step_bound.py`)

- A smooth convex slope `g(t) = expm1(5 (t - r))` with roots `r` in {0.3, 1e-9, 1e-20} and
  `delta = 0.5`: `|t - r| <= 8 eps r`, and brentq reports convergence. The 1e-20 root is the
  nonzero witness that no absolute floor is left.
- `g(delta) <= 0`: the result `== delta` exactly. `g(0) >= 0` and `g(0) = nan`: the result is 0.0.
- Non-unimodal line with the descent check: a piecewise slope with a negative jump, built so that
  brentq's raw root has `L(root) > L(0) + slack`. The fixture asserts that precondition first.
  `_line_step(..., loss=L)` returns `t` with `L(t) <= L(0) + slack` and `t > 0`.
- Mutation controls (`tests/unit/_source_mutation.mutate` on `_line_step`):
  - `rtol=1e-6`: fails the 0.3 root (relative error 1.15e-10) and the 1e-9 root (1.67e-9). It
    does not fail the 1e-20 root, where brentq's last superlinear step lands within 1.5e-16 anyway
    (review finding 7).
  - `xtol=1.4901161193847656e-08`: fails the 1e-9 and 1e-20 roots.
  - The descent loop removed: fails the non-unimodal fixture.

### 4.2 The point walk against an independent exact reference (`tests/unit/test_step_bound.py`)

- `reference_walk` (lines 87-141): replace `minimize_scalar` (lines 129-133) with an exact length
  by bisection on the analytic slope, written in the test with numpy only, as in
  `proto_step_point_reference.py:bisect_length`. The reference returns 0 when `g(0) >= 0` and
  `delta` when `g(delta) <= 0`. Otherwise it halves `[lo, hi]` until the midpoint equals an end,
  which is machine precision. It stays independent of the solver: no brentq, no shared helper.
  Drop the `XATOL` constant (line 70) and the `minimize_scalar` import (line 26). The module
  docstring (lines 1-12) loses the `1e-7` / `xatol` paragraph and states the new tolerance and
  why.
- Existing tests whose expectation changes:

| test | today | after |
| --- | --- | --- |
| `TestEachStepAgainstTheReference::test_the_searched_walk_takes_the_reference_step_at_every_iteration` (196-197) | `< 1e-7` | `< 1e-10` (measured 2.5e-12) |
| `::test_the_witnesses_the_exact_tests_sit_above` (219-238) | `lengths[0] == approx(DELTA, abs=1e-6)` | `lengths[0] == DELTA` |
| `::test_a_bounded_walk_reaches_the_relative_tolerance_when_the_search_is_on` (256-263) | `n_iter < 100`, `epsilon` against Newton at `2e-6` | `n_iter <= 12`; tighten the Newton comparison to what is measured (expected near 1e-9) |
| `TestMutationControls.clean` (305-309) | `< 1e-7` | `< 1e-10` |
| `TestMutationControls::test_a_loose_line_search_fails` (330-334) | `xatol=1e-3` edit | replaced by `test_the_bounded_loss_search_fails`: the `_line_step(slope, delta)` call in `_bounded_step` replaced by the shipped `minimize_scalar(loss, bounds=(0.0, delta), method="bounded", options={"xatol": 1.4901161193847656e-08})` (the loss written inline), `deviation > 1e-9` (measured 1.7e-8 to 2.2e-8). Also `test_a_loose_root_tolerance_fails`: `_line_step` with `rtol=1e-4`, `deviation > 1e-9` |
| `::test_an_upper_bound_of_twice_the_step_bound_fails` (336-340) | anchor `bounds=(0.0, delta)` | anchor `_line_step(slope, delta)` to `_line_step(slope, 2.0 * delta)` |
| `::test_a_search_that_reads_the_wrong_weights_fails` (355-366) | clean `< 1e-7`; anchor in the loss closure; `> 1e-8` | clean `< 1e-10`; the anchor is the slope line, with weights replaced by `np.ones_like(weights)` in numerator and total; gate `> 1e-8` kept |
| `TestWeightsAndMissingOutcomes` (373-418) | `atol=1e-7` | `atol=1e-10` |
| `TestTheLongitudinalNode::test_the_node_steps_along_the_sign_of_its_score` (455-465) | `atol=1e-7`; `approx(0.05, abs=1e-6)` | `atol=1e-10`; `record["t"] == 0.05` |
| `assert_node_walks` (496-524) | `atol=2e-7` | `atol=1e-10`, or the measured gap times 10 if larger |
| line 993 (`TestPlumbing`) | `approx(0.05, abs=1e-6)` | `abs=1e-15` |
| `TestRelativeReachability` (762-843) | docstring and `test_the_search_reaches_the_tolerance_with_a_sufficient_iteration_budget` pin the floor: default walk unconverged with `1e-10 < relative < 1e-7`, recovery at `max_iter=1000` | becomes `test_the_search_reaches_the_tolerance_within_the_default_budget`: all six fits converge at default `max_iter`, `failure is None`, `n_iter <= 12` (measured 5 to 8), and the `max_iter=1000` fit equals the default fit bit for bit. New mutation control in the class: the bounded loss search makes at least one of the six fail (measured: all six). Docstring rewritten (no platform noise). `test_an_exhausted_walk_recovers_with_a_larger_iteration_budget` keeps its assertions |

Two tests outside `test_step_bound.py` pin the floor (review finding 2):

| test | today | after |
| --- | --- | --- |
| `tests/unit/test_x22_derivative_strategy.py::test_a_declared_rule_judges_the_derivative_score_and_stops_the_bounded_walk` (85-99) | `settings = {"step_bound": 1.0, "max_iter": 100}`. The declared walk meets `sample_size`, and the relative walk must raise "did not converge in 100 iterations". Under the old step it ends at the floor (4.07e-9). Under the exact step it converges at 98, so the raise is gone | `max_iter=50`. The declared walk stops at 25 iterations (measured, old and new) and passes the existing threshold assertions. The relative walk at the same budget must raise "did not converge in 50 iterations": it sits at 1.25e-6 after 50 iterations under the exact step and 1.21e-6 under the old one, 12,500 times `tol`. The test still says what it claims: the declared rule stops a bounded derivative walk that `relative` cannot finish in the same budget. Its docstring gains that contrast, the measured counts, and the note that the budget sits at twice the declared stop. The relative walk's slowness there is linear convergence (98 iterations exact), not the floor |
| `::test_substituting_the_relative_rule_fails_the_bounded_walk_witness` (118-138) | expects the same raise at 100 after the mutation | the raise text becomes "did not converge in 50 iterations". The mutation (the derivative solve judged by `relative`) still makes the declared fit raise, because the relative walk cannot finish in 50 |

`test_a_step_bound_that_stops_short_of_the_derivative_equation_is_refused` (`max_iter=20`) keeps its
assertions (the walk is at 4.9e-4 at 20 under both steps).
`docs/technical-reference/collaborative-tmle.md:291` stays true.

`test_the_fixed_step_never_reaches_the_tolerance`, the fixed-step tests and the refusal and plumbing
tests do not change. New `test_the_fixed_step_walk_is_unchanged`: for `delta` in {0.1, 0.3} on
`setting()` and the reachability frames, `step_search=False` walks give the same `epsilon`,
`trace`, `n_iter` and `failure` as a copy of the shipped `_solve_fluctuation_bounded` exit kept in
the test, compared with `==`. This holds the fixed step bit identical (review finding 5).

- New `test_the_walk_falls_to_the_round_off_floor`: `setting()`, `tol=1e-300`, `max_iter=40`. The
  walk ends by the zero-length rule before `max_iter`, and the smallest relative score in the trace
  is at most 1e-14 (measured 5e-18 to 8e-18). Mutation: the bounded loss search leaves the minimum
  above 1e-12.
- New `test_a_step_shorter_than_tol_does_not_end_the_walk`: a point walk where some iterate has
  relative score above `tol` and an exact length below `tol`, so the shipped exit (line 1105) ends
  it unconverged while the new rule lets it converge on the next step. Recipe: on `setting()` the
  length runs about 1.8 times the relative score, so the witness needs a covariate with more
  curvature along `d` than the score scale. Raise `|H|` (for example `g1` near 0.03 on most rows)
  until a walk shows `length < relative`, then put `tol` between them. The test asserts that
  precondition. Mutation control: restoring `float(np.max(np.abs(step))) <= tol` makes it fail.

`tests/unit/test_best_iterate.py` imports this module's reference. Its search tests
(`test_a_searched_walk_that_descends_reports_its_last_iterate`, 195-201) keep their assertions, and
its fixed-step tests do not read the search.

### 4.3 The hazard slope, exactly (new `tests/unit/test_hazard_step_slope.py`)

Crafted inputs, built directly as `HazardInputs` (`hazard.py:357-455`) and `HazardState`, and small
enough to read by hand: about 8 units, `T = 2`, `L = 2`, `J = 2`. The move `m` is crafted, not taken
from `direction`, so each component can be placed. Two states:

- State A (softmax nodes). A logit at `high` with `m > 0` (held, `tau = 0`). A logit at `high` with
  `m < 0` (released). A group whose top is at `high` with `m_top > 0`, so the shift is active from
  `0+`, with a second cause free. A logit at `low` pushed further down by the shift (held), and
  one at `low` with `m > 0`. A full cell `(k, a)` whose counted units all hold an event, one of them
  on the shift. An empty cell with `-inf` logits and a finite `m`. A zero-weight unit and
  non-uniform weights.
- State B (bounded node). `node_bounds` at node 2 with `l_j > 0` for one cause (so `y < 0` without
  an event), one `theta` at `high` moving out, and one at `low` moving in.

Checks:

1. Away from kinks: at three lengths `t` on each state, `line.slope(t)` equals a Richardson-extrapolated
   central difference of `walk_loss` (steps `e` and `e/2`, `e = 1e-3`). The test first asserts that
   the clip pattern is the same at `t - e` and `t + e`: the top index, the `over` flag and the
   held flags, all from `_clip_tangent`'s inputs. Coordinates move affinely in `t`, so equal
   patterns at both ends mean the pattern is constant between them, and `L` is smooth there.
   Gate `rtol=1e-8` (prototype agreement with a plain central difference: 3e-11 absolute, 5e-10
   relative at worst; Richardson tightens it).
2. At `t = 0` (on the bound): `line.slope(0.0)` equals the forward Richardson difference
   `(4 D(e/2) - D(e)) / 3` with `D(e) = (L(e) - L(0)) / e`, at the same tolerance. This tests the
   right-sided convention.
3. Nonzero witnesses: each component group contributes more than 1e-3 of `|slope|`, with the
   contribution read from the summand restricted to that group. The groups are held coordinates
   (contribution of `W G m` that the clip removes), the shift, the full cell, the bounded node,
   and the weighted rows.
4. Mutation controls (each changes one line of `_clip_tangent` or `_WalkLine.slope` with `mutate`,
   and makes check 1 or 2 fail):
   - `tau = move` (clip ignored): check 1 fails.
   - The shift drops `- m_top`: check 1 fails.
   - Left-sided `over` (`top > high` only) and held flags that count an outward move: check 2
     fails.
   - Bounded `G` without the scale (`events - hazards`): check 1 fails on state B.
   - Weights replaced by ones: check 1 fails.
   - The full cell's units left out of the sum: check 1 fails on state A.
   - The slope's own moved state forgets the `-inf` hold (rebuilt with `clip_logits` and no
     hold) while `line.loss` keeps it: the other causes' hazards in the empty cell's group
     change in the slope only, and check 1 fails on state A (measured gap 3.0e-3). Rev 2.1's
     "`moved` forgets the hold" was equivalent: both sides read the same mutated `moved`
     (review 2 minor 1).

   No control drops the `-inf` mask in `_clip_tangent`. That mutant is equivalent: at an empty
   cell `shifted = -inf` already gives `tau = 0`, and `G = dN - h = 0` on counted units, so the
   term is identically zero (review finding 6). The test docstring says so.
5. Tie to the score: on the small law (`PointLaw("survival", 2)`, `ArmOnly` learner, the fixture of
   `tests/unit/test_hazard_targeting_rules.py:48-65`), along the walk's first direction,
   `line.slope(0.0) == -||s||` at `rtol=1e-12` (measured 1.5e-14), and a coordinate held with an
   outward move is asserted absent. This is the sign and scale witness: a reversed or unscaled
   slope fails it.
6. `walk_loss` bit identity: on states A and B, on a state C, and on the small law, the refactored
   `walk_loss` equals a copy of the shipped body (kept in the test) with `==`, for `last_node` in
   `None, 1, 2`. State C has a full cell and a unit that is not at risk there, so its term is
   `-inf` outside the mask. The test runs under the repository's `error::RuntimeWarning`, so the
   rev 1 split (`0 * -inf`) fails it (review finding 3). `line.mass()` and `line.slope(0.0)` on
   state C must be finite and raise no warning.

### 4.4 The hazard walk converges (in `tests/unit/test_hazard_targeting_rules.py`, step_bound section)

- New `test_a_searched_walk_reaches_tol_within_the_default_budget`: the small law with `ArmOnly`,
  `step_bound=0.5`, default `max_iter=20` and `tol=1e-10`. Every horizon is `converged`, with
  `n_iter <= 15` (measured 6 and 12). From the first iterate below 1e-6 to the last, the trace
  strictly decreases (measured smallest cut 2.9), and the mean rate is at least 0.08 decades per
  iteration (measured 0.79 at horizon 2 and 1.65 at horizon 1, so the gate has 10 times margin;
  review finding 10). The strict decrease catches the floor's wander even when one lucky iterate
  lands under `tol`. Mutation control: `_bounded_hazard_step` with the shipped bounded loss search
  (via `mutate`) fails it (measured: horizon 1 converged only at 39, horizon 2 unconverged at 60,
  with rises in the trace).
- New `test_the_hazard_step_checks_descent`: a spy on `_line_step` during that walk records that
  `_bounded_hazard_step` passes a `loss` and a finite `mass > 0` on every step (review finding 8).
  Mutation control: `mass=0.0` in the call. The accepted +1.1e-16 rises at the last steps then trip
  the check and halve those steps, and the walk above must fail its count or rate gate. The
  implementer confirms that it does. If it does not, the spy test alone carries the claim, and the
  docstring says so.
- New `test_a_two_cause_walk_converges_linearly`: `PointLaw("survival", 2, 2)`, horizon 2 through
  `solve_per_horizon` (the `_internals` helper of `tests/unit/test_hazard_survival_law.py:133-143`),
  `max_iter=100`. It converges (measured 43 iterations, 3.7 s). The no-stall envelope: split the
  trace into windows of 10 iterations, and require each window's maximum to be at most one 6.5th
  of the previous window's (measured cuts 68, 846, 65 and 91, so 10 times margin). The relative
  score of a two-cause walk rises inside a zig-zag, so the gate reads window maxima and not single
  steps. A walk at the floor (window maxima flat near 1e-8) fails it. Mutation control: the shipped
  bounded loss search. This test pins clause 1 of the definition of done on a two-cause law
  (section 2.6), exercises the shift in a real walk, and documents the linear rate.
- `test_a_step_bound_changes_the_per_horizon_walk` (320-329): drop `max_iter=100` for the search
  case. Check that `record.n_iter != plain[horizon].n_iter` still holds. If the exact walk and the
  Newton walk take the same count at some horizon, compare the traces instead. That is a weaker
  witness, so say so in the docstring.
- `test_best_on_the_per_horizon_fit_is_the_fit_capped_at_its_iterate` and
  `test_a_step_bound_is_replayed` run `step_search=False` or a declared rule and keep their
  assertions. Run them anyway.

### 4.5 Other suites to run

- `tests/unit/test_option_fixtures.py` and `tests/unit/test_longitudinal_option_fixtures.py`: the
  `tmle3` parity on the committed JSON (section 5.4).
- `tests/unit/test_longitudinal_node_bounds.py::test_the_x22_settings_reach_the_bounded_node`
  (`step_bound=5.0`).
- `tests/unit/test_stopping_rule_engines.py`, `test_best_iterate.py`, `test_mtp_tuned_caps.py`,
  `test_x22_derivative_strategy.py`, `test_longitudinal_repeats.py`: they pass a bound.
- `tests/unit/test_hazard_block_pin.py` (hazard values pinned at 1e-9): the `walk_loss` refactor
  must not move them.
- The fast suite `pytest -q -n auto --dist loadgroup`, and
  `pytest -q tests/unit/test_documentation_runtime.py -k randomized -m slow` (the test id is `randomized-pilot.ipynb`, so `-k randomized_pilot` selects nothing and exits 5) (the notebook
  fits `Targeting(step_bound=0.5, iterate="best", max_iter=1000)`).

## 5. Studies

### 5.1 Which registered studies run the changed code

Grep `tests/studies/` for `step_bound`. Only `canonical_option_stopping_point.py` and
`_option_stopping_laws.py` hit, plus the description and document files under `evidence/`. No
registered study runs the hazard walk with `step_bound=` (X70's pending studies will, on the new
code). `src/cleverly/_support_rows.py` has no row with `step_bound="search"`, and the support key
keeps bounded fits `experimental` (`tests/studies/evidence/descriptions.py:9332`). So no
validation-grid row reads a bounded fit.

The `walk_loss` refactor is bit identical but touches hazard code that eleven studies run. Section
5.3 checks it.

### 5.2 `option-stopping-point`

The step-bound cell is `binary_ss_newton_step_bound__widened`, a `diagnostic` row that turns no
cell red (`tests/canonical/option_stopping_point/regenerate.py:43-45`). Its fits are
`stopping="sample_size"`, `step_bound=0.05` (`tests/studies/canonical_option_stopping_point.py:89`,
112-113), in the property phase only, at 16,400 replicates. The primary phase (`replicates.parquet`)
fits no bound.

Paired prototype on the first 1,000 replicates (`proto_osp_paired.py 1000`):

- The old step reproduces the committed `estimate` exactly (max gap 0.0).
- 970 fits take one step and 30 take none. Every step is interior. No step count changes. The rule
  ratio is at most 0.975, a margin of 0.025 from the stop.
- The step length moves by at most 3.0e-8. ATE `psi` moves by at most 1.3e-8, and its SE by at most
  1.1e-11.

The change is result-determining for this cell: a regeneration writes different bytes in
`property-replicates.parquet`, whose hash is gated (`docs/development/method-benchmarking.md`
"What makes a study stale"). So no `provenance-revisions.md` row is written. Row-owner decision
(rev 2.1, Q7): a complete regeneration with the study's own declared driver
(`tests/canonical/option_stopping_point/regenerate.py`, which calls `tests.canonical.declared_run`),
plus a by-code check that only the step-bound cell moved. The committed run took 1,168 s wall at 4
jobs on this same stack (`run.log`: Python 3.13.14, numpy 2.5.4, scipy 1.18.1, pandas 3.1.1,
scikit-learn 1.9.1, joblib 1.6.0). Off the moved cell, a same-stack rerun must therefore write
identical bytes.

The study's declared reading (`regenerate.py:1-46`) stays as it is. The step-bound row is
`diagnostic` and turns no cell red. A design review of this brief comes first (guide/studies.md
step 2), and then a smoke (step 3):
`python tests/canonical/option_stopping_point/regenerate.py --replicates 2 --output <new empty dir outside the repo>`.

#### Runner brief (draft)

```text
PRIORITY: fix study
Study: option-stopping-point, complete declared regeneration (Fix-10).
Branch: <row branch>   Commit: <COMMIT>  (pushed; HEAD must equal its upstream)
Baseline (committed artifacts): 7833316a48167b5330bf8fa3718682f8b204a0a6
Checker: /home/user/cleverly-beta-plans/rows/Fix-10/check_osp_regeneration.py at plans commit <PLANS>

Setup
  cd /home/user/cleverly-beta-plans && git fetch && git checkout <PLANS>   # holds the checker
  test -f rows/Fix-10/check_osp_regeneration.py
  cd /home/user/cleverly-tmle
  git fetch && git checkout <row branch> && git reset --hard <COMMIT>   # only on a fresh clone
  git status -s                      # must print nothing
  git rev-parse HEAD @{u}            # both <COMMIT>
  JOBS=$(nproc --all)
  export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
         VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
  OUT=$(mktemp -d /tmp/fix10-osp-XXXX)          # new, empty, outside the repository

Run (the command of the committed run.log, with this machine's job count), in the background
with its exit code captured:
  ( .venv/bin/python tests/canonical/option_stopping_point/regenerate.py --output $OUT \
        --jobs $JOBS > $OUT.console 2>&1; echo $? > $OUT.exit ) &
Poll in the foreground until $OUT.exit exists (one command per poll):
  sleep 240; tail -n 3 $OUT.console; cat $OUT.exit 2>/dev/null
  Do not end the turn mid-run: an idle cloud session is reclaimed and kills the job.
  Expected wall time: about 20 minutes at 4 cores (the committed run took 1,168 s). If the run
  has not finished after 2 hours, stop and report the console tail.
  The run succeeded only if $OUT.exit holds 0.

Checkpoints and relaunch
  The declared run keeps its scratch directory and its checkpoints, and prints both paths.
  Record them in the report. After a stop:
    1. git checkout -- tests/canonical/option_stopping_point   # undo a partial copy into the tree
    2. Move every untracked file under tests/canonical/option_stopping_point/ out of the tree.
    3. Check that `git status -s` is empty.
    4. Rerun the same background command with a NEW empty --output (never --fresh).
    5. Confirm that run.log says it reused the checkpoints.

Acceptance (by code; exit status 0 required)
  PYTHONPATH=. .venv/bin/python /home/user/cleverly-beta-plans/rows/Fix-10/check_osp_regeneration.py \
      check --baseline 7833316a48167b5330bf8fa3718682f8b204a0a6 \
      --study-dir tests/canonical/option_stopping_point --commit <COMMIT> > $OUT.check 2>&1
  echo "check exit $?"; cat $OUT.check

Commit (only when $OUT.exit holds 0 and the check exits 0), to <row branch>:
  every file the declared run copied into tests/canonical/option_stopping_point/
  (property-replicates.parquet, properties.csv, replicates.parquet, summary.csv,
  performance-tests.csv, equivalence.csv, manifest.json, run.log, and any property-failure
  file it wrote), in one commit "Regenerate option-stopping-point at <COMMIT> (Fix-10)".
  `git status -s` must then be empty. Push it. If git push fails server-side ("commit_refs"),
  push the same files with the GitHub push_files tool.
  Change no code, threshold, seed, test or artifact by hand. Do not rerun to change a result.
If the run or the check fails: commit nothing, and run step 1 of the relaunch list so the tree is
clean. Report the console tail, run.log and the check output to the row thread, and stop.
Report: the exit codes, the scratch and checkpoint paths, wall time, and the check's summary lines.
```

#### Acceptance check (`rows/Fix-10/check_osp_regeneration.py`, plans repo)

The row thread wrote this script before the brief. It is not committed to cleverly-tmle. Run it
from the cleverly-tmle root with `PYTHONPATH=.`. `check` reads each baseline artifact with
`git show <baseline>:<path>` (or from a directory) and the regenerated one from the study
directory, prints every clause, and exits 1 on any failed clause.

1. `replicates.parquet`, `summary.csv`, `performance-tests.csv`, `equivalence.csv`:
   byte-identical files. Primary fits take no bound.
2. `property-replicates.parquet`: the same columns, types, row set and order, keyed by property,
   cell and replicate. Every row outside `binary_ss_newton_step_bound__widened` must be equal in
   every column, with floats compared bit for bit (NaN equal to NaN).
3. In the step-bound cell (16,400 rows):
   - `property`, `role`, `replicate`, `covered`, `rejected`, `rule_met`, `failed_replicates`,
     `requested_replicates`, `n` and `truth` exactly equal;
   - per row, `|delta estimate| <= 1e-6`, `|delta std_error| <= 1e-9` and
     `|delta residual| <= 1e-5`, absolute. Each limit is about 10 times the paired maximum that
     review 2 measured on 200 replicates (1.2e-8, 9.7e-12, 5.9e-7). `residual` is
     `score / std_error` (`_option_stopping_cells.py:164`), and the exact step changes the
     score left after the stop, so it moves about 50 times as much as the estimate.
   - at least 50% of the cell's rows moved in `estimate`. The exact step moves about 96% of
     them; a run whose bounded step never took effect moves none and would otherwise pass
     (impl review minor 3).
   It prints the three maxima and the moved share. A delta above a limit means a changed stop
   iteration or a changed fit: fail, and the row thread diagnoses it.
4. `properties.csv`, exactly. The baseline replicate rows with the regenerated step-bound rows
   swapped in, re-summarised by `summarize_properties` and written by `write_csv` (the recipe of
   `tests/canonical/property_summary_identity.py`, which reproduces the committed bytes), must
   equal the regenerated file byte for byte. Every line other than the step-bound row equals the
   baseline line. In the step-bound row, `passed`, `property_passed`, `failed_replicates`,
   `replicates`, `n`, `truth`, `coverage`, `rejection_rate` and `rule_met_share` are unchanged;
   the moment and quantile columns follow exactly from the rows that clause 3 bounded, and the
   check prints those that moved. No property-failure file may be present.
5. `manifest.json`: `generated_with.subject` names `<COMMIT>` and a clean tree; the six versions
   and `dependency_lock_sha256` (which covers pyarrow, the writer of the parquet bytes), the
   schema version, study, slug and `configuration` equal the baseline's; and every `sha256`
   entry is the hash of its file. A stack difference makes clauses 1 to 4 meaningless, so it
   fails.

**The checker's controls** (`controls --out <new dir> --jobs 4`; recorded in
`rows/Fix-10/check_osp_controls.log`). The converse case comes first: the baseline with every
step-bound replicate (16,400, `--swap` to change it) refitted at the row's head and swapped in,
re-summarised, and the manifest restamped with the head commit. Each mutation is applied to a
copy of that directory, so the expected set of failed clauses is exact:

| control | expected failed clauses |
| --- | --- |
| the whole cell refitted at head and swapped in (the converse) | none |
| committed artifacts against themselves | 3 (no estimate moved) |
| committed artifacts restamped with the head commit and a clean tree | 3 (no estimate moved) |
| one byte of `summary.csv` changed | 1 |
| one bit flipped in an estimate outside the cell | 2 |
| one `covered` flipped in the cell | 3 and 4 |
| 2e-6 added to one cell estimate | 3 and 4 |
| one verdict flipped in `properties.csv` | 4 |
| `numpy` version changed in the manifest | 5 |
| `cleverly_worktree_clean` false in the manifest | 5 |
| the subject names another commit | 5 |

Run on 2026-11-13 at cleverly-tmle `3f6ece6` against `7833316`: all eleven controls failed
exactly the expected clauses (exit 0). The converse refit is the paired cell refit the
regeneration will produce: 15,755 of 16,400 estimates (96.1%) moved, with maxima 1.80e-8
(estimate), 1.7e-11 (SE) and 8.5e-7 (residual), and the step-bound row of `properties.csv` kept
every verdict and count column.

A failure of clause 1, 2 or 5 means the change is not confined to the bounded step, or the stack
moved. Nothing is committed then, and the row thread diagnoses it before any rerun.

After the commit, the row thread:

- runs `python -m tests.studies.evidence.document` and refreshes the OSP evidence page (section 6);
- runs the fast suite (which recomputes the verdicts from the new artifacts);
- runs `python -m tests.canonical.replay_committed replay --studies option-stopping-point --replicates 5`
  (exit 0).

### 5.3 The hazard studies (bit identity of `walk_loss`)

Run X70's no-movement recipe (X70 plan rev 2.5, section 3.0) on head against `main`:

```text
python -m tests.canonical.replay_committed replay --studies canonical-ltmle-survival \
  canonical-ltmle-competing survival-node-bounds separable-effects canonical-ctmle-selector \
  survival-ctmle survival-dr-tmle eliminated-competing-events point-survival-hazard \
  point-survival-curve point-survival-curve-crossfit --replicates 2 --jobs 4 --write HEAD
python -m tests.canonical.replay_committed compare BASE HEAD --rtol 0
```

Run the base side from a worktree of `0ffb28e5` with `PYTHONPATH=<worktree>/src:<worktree>`. Re-derive
the list first by grepping `tests/studies/` for `survival_model="hazard"`, `SurvivalCTMLE`,
`SurvivalDRTMLE`, `Separable` and importers of `cleverly.longitudinal.hazard`, and record the grep.
`compare` must exit 0. Any movement means the refactor is not bit identical: fix it, and don't
judge it.

### 5.4 The `tmle3` parity fixture

`tests/unit/test_option_fixtures.py` recomputes the cleverly side of `tmle3_updater.json` in the
fast tier. The constrained-search updaters take one or two steps of `0.01`. tmle3 recorded
`0.009999991303221028`, so the cumulative epsilon differs by at most 1.8e-8 against the 1e-6
tolerance, and the step counts stay equal (every step binds). Expected to pass. If a step count
differs, stop and diagnose. The fixture is R output and cannot be regenerated in the cloud.

### 5.5 Notebook

`docs/examples/randomized-pilot.ipynb` cell 34 prints `walk.converged` and four-decimal estimates.
Run `python scripts/execute_notebook.py docs/examples/randomized-pilot.ipynb --check` (network) or
the slow test of section 4.5. A printed change means a re-execution and restamp in the same PR.

## 6. Docs

Grep run for this plan: `xatol`, `sqrt(eps)`, `step_search`, `step_bound`, `line search` and
`1.49` under `docs/`, `README.md` and `src/`.

| file | change |
| --- | --- |
| `docs/technical-reference/point-treatment-tmle.md:877` (step 3 of "The step bound") | the length is the root of the slope of the quasi-loss along `d`, found by Brent's root finder to machine precision; `delta` when the slope there is not positive |
| same page, 881-885 | the reference walk is exact (bisection on the analytic slope) and compared at `1e-10`; the mutation list replaces `xatol=1e-3` with the bounded loss search and a loose root tolerance |
| same page, 889-891 | keep "A step that moves nothing also ends the walk". Under the search it is now literal (zero length, or no fitted prediction changed). The fixed step keeps the shipped test |
| same page, 893-916, "Is `relative` reachable under a step bound?" | rewrite from the new `TestRelativeReachability` measurement: the six fits reach `tol=1e-10` within the default `max_iter` (5 to 8 iterations); the search-off row stays; re-measure the LTMLE-node row and the declared-rule row or delete them; delete the platform-noise paragraph and the "32 solver cells" figures unless re-measured; add the linear rate and the several-target case (section 2.6) in two sentences. Reader: a statistician |
| `docs/technical-reference/evidence.md:446` (`step_bound=` row) | `10^{-7}` to `10^{-10}`; mutation controls as above; add `tests/unit/test_hazard_step_slope.py` (slope against differences of the walk loss, with its controls) |
| `docs/technical-reference/longitudinal-tmle.md:1176` | "takes the length that minimises the walk loss with h held fixed" gains "(the root of its slope, to machine precision)" |
| `src/cleverly/methods.py:663-676` (`step_bound` of the targeting options) | delete "Under `stopping="relative"` the walk can need more than the default `max_iter`. Floating-point rounding and the platform affect the iteration count near `tol`." Replace with one sentence: the walk converges linearly, and a walk over several targets can need more than the default `max_iter`. Keep the `TestRelativeReachability` pointer |
| `src/cleverly/fluctuation/iterative.py` | `_bounded_step` and `_solve_fluctuation_bounded` docstrings; the constants' comments |
| `src/cleverly/longitudinal/hazard.py` | `_bounded_hazard_step` docstring (including the `-n ||s||` correction of section 2.4); the new helpers' docstrings |
| `tests/unit/test_step_bound.py` | module and `TestRelativeReachability` docstrings |
| `tests/unit/tutorial_semantics/randomized_pilot.py:140` | the comment "The iteration count near the tolerance depends on the platform" becomes a plain reason for printing no count, or is deleted |

| `tests/unit/test_x22_derivative_strategy.py` | the docstring of the reworked witness (4.2) |
| `docs/technical-reference/method-evidence/option-stopping-point.md` | after the regeneration of 5.2, run `python -m tests.studies.evidence.document` and take any measured value it rewrites (expected none at four decimals: coverage 0.9496, SE ratio 1.0026). Update any run commit or date the page states (lines 135 and 214 name `regenerate.py`) |

Every other hit names the keyword only (refusal tables, scope pages, release notes 0.1.5 and 0.1.6),
and those stay.

Changelog: cleverly-tmle keeps no changelog file. The release PR drafts notes from
`docs/development/release-notes-template.md` (`docs/development/releases.md:52-57`). The PR
description carries the user-visible line: "`step_search=True` now finds the step length to machine
precision, so bounded walks reach `tol=1e-10` instead of reporting `converged=False` at about 1e-9."

Procedure: `python -m tests.prose`, judge each finding, `python -m tests.prose --update`, record
`accepted: <reason>` in `tests/prose-report.md`, and run `nox -s docs` (CLAUDE.md, "Documentation
writing").

## 7. Order of work and dependencies

0. The row owner updates TRACKER row 1c with the definition of done of 2.6 and tells Eric
   (row-owner decision). Implementation does not wait on it.
1. `_line_step` and the point fit (3.1), with tests 4.1 and 4.2, including the x22 rework.
2. The hazard helpers. First the bit-identical `walk_loss` refactor (`(counted, base)` form) with
   test 4.3 check 6 and the replay of 5.3. Then `_clip_tangent`, `_WalkLine` and
   `_bounded_hazard_step`, with tests 4.3 and 4.4.
3. Docs (section 6) except the OSP page, the prose check, `nox -s docs`.
4. Checks: the fast suite, the slow notebook test, 5.3 to 5.5, ruff over the whole tree, mypy.
5. Implementation review.
6. Study (5.2), in the order of guide/studies.md:
   - The acceptance script in `rows/Fix-10/`.
   - Design review of the brief, and fix its findings.
   - The smoke.
   - The "PRIORITY: fix study" runner brief through the coordinator, filled with the pushed
     commit.
   - The run.
   - The row thread reads the check, refreshes the OSP page, and registers.
7. One PR, opened once the regenerated artifacts are committed (guide/process.md step 6). The
   description carries the check's maxima and the user-visible line of section 6.

**X70.** The coordinator expects Fix-10 to land before X70 part (c) (branch `claude/x70-part-c` at
`953fe59`). Part (c) leaves `_bounded_hazard_step` unchanged (identical body on its branch), so it
only has to:

- In `_walk_weights`, replace the broadcast `base` with `inputs.node_weights()`, and keep
  `counted = at_risk & (base != 0)` and the `(counted, base)` return. Its `walk_loss` weighted
  branch disappears, because the shared helper carries it, and the slope and `mass()` pick up the
  node weights.
- Take the import line `_line_step` in place of `_STEP_SEARCH_XATOL`.
- Remove `tol=1e-7` from `SETTINGS` in `tests/unit/test_hazard_mtp.py`, and check that its
  `step_bound=` case converges at the default `tol`. Its two-cause cases need `max_iter` of at
  least about 150, or a declared rule (2.6: 101 iterations measured on `GridLaw(causes=2)`).

`total` stays `sum(inputs.weights)` on both branches, and the slope divides by the same `total` as
the loss.

**X91.** X91 uses the hazard walk. Before opening the PR, check `git log` of X91's open branch for
`src/cleverly/longitudinal/hazard.py` and `fluctuation/iterative.py`. Fix-10 edits only the
functions of section 3.

## 8. Open questions

**Q1. The X70 two-cause case that reached 3.3e-5.** The coordinator is rerunning it: `GridLaw(causes=2)`
of `tests/unit/test_hazard_mtp.py` at `953fe59`, static arms, `targeting="iterative"`,
`step_bound=0.5`. The row thread reran it at `953fe59` with the shipped search (scratch probe,
default `max_iter=20`): the 3.3e-5 is the regimen set `{"one": 1}`, horizon 2, both causes. Its last
six relative scores are 1.1e-4, 8.9e-5, 6.8e-5, 5.4e-5, 4.2e-5, 3.3e-5, a steady contraction of
about 0.79 per iteration, still falling at the cap and far above the `sqrt(eps)` floor. Every other
fit of the probe ended unconverged too: at 4e-9 to 9e-9 (the floor) for every horizon-1 fit and for
`{"two": 2}`, and at 2e-8 to 3.4e-7 while still falling for `{"zero": 0}` at horizon 2 and for
`{"zero": 0, "two": 2}`. On the old search it reads as (a), slow but real linear convergence cut
by `max_iter`, not a stall.

**Settled as (a) on the exact step** (review finding 4, the reviewer's run at `953fe59` with the
plan's step patched in, `max_iter=1000`, `tol=1e-10`):

- `{"one": 1}`: horizon 1 in 24 iterations, horizon 2 in 72.
- `{"zero": 0, "one": 1, "two": 2}`: horizon 1 in 33, horizon 2 in 101.
- Every fit has `failure=None`, no fit stops by `g(0+) >= 0`, and none plateaus.
- The median two-step ratio is 0.2 to 0.72.

The numbers enter the definition of done (2.6). The rule below stays as the way to read any later
case.

Classification, on the Fix-10 code or `proto_step_hazard.py` logic, with `max_iter=1000` and
`tol=1e-10`, recording the trace and `HazardFit.failure`:

- (a) It reaches `1e-10` with a geometric envelope: the zig-zag of 2.6, so slow linear convergence
  and not a defect. Report the rate (the median ratio of relative scores two iterations apart) and
  the iterations needed. X70 sets `max_iter` from it or pairs the bound with a declared rule, as
  `tmle3` does.
- (b) The walk stops early because `g(0+) >= 0`, with logits held at bounds: a real limit, reported
  as `bounds_pinned` or `line_search_exhausted`. Check that the label is right.
- (c) It plateaus above the floor while every step still descends: a real stall. Diagnose it, and
  open a fix row if the cause is a defect.

On `survival_law(causes=2)` the exact walk shows the same pattern: a relative score near 1e-3 at
iteration 20, and convergence at 78.

**Q2. The descent check's fallback.** Halving or the old bounded search? *Recommended: halving*
(section 2.5). It always ends with a descent step, adds no second optimiser, and leaves no
`sqrt(eps)` constant.

**Q3. The definition of done in `TRACKER.md` row 1c.** *Decided by the row owner (rev 2):* the text of
2.6. The row owner updates TRACKER and tells Eric. The default `max_iter` and the `tmle3` direction
do not change. A faster several-target direction would change `tmle3`'s method, so it would need its
own roadmap item, and none is proposed.

**Q4. Clipped or unclipped quasi-loss at the point site.** *Recommended: unclipped* (section 2.3).
It is convex, its slope needs no log, the test reference already uses it, and it differs from the
clipped one only past predictions of 1e-15.

**Q5. A full refit of 16,400 keys or a sample.** *Settled (rev 2.1):* the complete regeneration
refits every key, and the check of 5.2 compares all 16,400 step-bound rows.

**Q6. Rewriting the "step moves nothing" exit (`iterative.py:1105`).** *Recommended: yes, in this
row.* With an exact length the step shrinks with the score, so the old test would bring back a false
nonconvergence when the curvature along `d` exceeds the score scale. Without the change the fix is
incomplete. *Settled (rev 2):* under `step_search` only. The fixed step keeps the shipped test
(review finding 5).

**Q7. Targeted or complete regeneration of `option-stopping-point`.** *Decided by the row owner
(rev 2.1):* complete regeneration with the study's own declared driver, plus the byte-identity check
of 5.2. The rev 2 targeted tooling is dropped. The reason: the complete run costs about 1.3
CPU-hours on this stack, less than the paired targeted refit, and it needs no new generation mode.
