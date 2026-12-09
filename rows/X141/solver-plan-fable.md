# Plan: a rank-robust fallback for the working-model lasso (audit finding X154-F2, time)

Status: plan only. Nothing in `/home/user/cleverly-tmle` was edited. A working prototype of the
change is in `prototype.diff` next to this file (135 lines, against
`src/cleverly/estimators/atmle.py` on `claude/project-thread-dy0om6`); every number below was
measured with it. All experiment scripts are in the same directory
(`/tmp/claude-0/-home-user/f935d3b4-3588-519d-b6a5-621bd462ab68/scratchpad/fable/`).

## 1. Summary

Replace the pure-Python coordinate-descent fallback of `_lasso` with a semismooth Newton
augmented Lagrangian method written on the Gram matrix (`_newton`), followed by a fixed-support
refinement (`_refine`). Cap feature-sign search at 64 active-set steps per penalty instead of
`20 q + 100`. Keep feature-sign search as the primary solver, keep the `1e-12` inner slack, keep
`_support_solution` as a last resort only.

| | before | after (prototype) |
| --- | --- | --- |
| captured problem `cd1.pkl` (q = 337, rank 307), from its start | CD 176 s; feature-sign > 15 min | 0.11 s Newton alone, 0.24 s through `_lasso`; KKT 1.1e-13 vs slack 4.2e-13 |
| default fit n = 500, p = 14 (10 selections, 5,033 lasso solves) | killed at 590 s with 1 of 10 selections done | 65 s wall, 46 s in the lasso; every path solution within the slack |
| well-conditioned fit n = 1500, p = 6 (q about 100) | 28.0 s | 30.7 s (run concurrently); selections, risks, coefficients and estimate bit-identical |
| existing tests (`test_atmle_streamed.py`, lasso tests of `test_atmle_engine.py`) | pass | 49 pass, 2 fail; both failures monkeypatch `_coordinate_descent` and need retargeting |

## 2. Diagnosis

Measured on `cd1.pkl` (`look.py`, `fsprobe.py`, `cd_sk.py`):

- `G` has unit diagonal, largest eigenvalue 21.6, 307 eigenvalues above `1.1e-5` and 30 at
  `1e-15`. The gap is clean: the dictionary has 30 exact linear dependencies. Inside its range
  the condition number is about `2e6`.
- The penalty is `1.0e-4 * lambda_max`, the bottom of the grid. The solution has 306 nonzeros,
  one below the rank, so the optimum sits on a degenerate vertex.
- Feature-sign search **cycles**. From the captured start the KKT residual repeats
  `2.54e-5, 2.09e-5, 2.09e-5` with period about 78 steps, while the support alternates between
  307 and 308 columns. A support of 308 columns exceeds the rank, so `_active_solve` calls
  `np.linalg.solve` on a numerically singular block. LAPACK does not raise there; it returns a
  huge, meaningless target, and the segment logic then drops a column again. At 2.5 ms a step
  the `20 q + 100 = 6,840` step cap costs 17 s per penalty before the fallback even starts.
- Coordinate descent is the wrong tool for the tail. A compiled CD through the public
  `sklearn.linear_model.Lasso(precompute=G)` on a rank factor of `G` runs 1,000,000 sweeps in
  27.5 s and still stops at KKT `1.7e-10`, 400 times the slack. Its rate is governed by the
  condition number in the range of `G`. A faster sweep does not fix a linear rate of
  `1 - 1e-6`. This rules out the "compiled CD" option, and screening or working-set rules with
  it: 306 of 337 columns are active, so there is nothing to screen.
- The slack itself is attainable. The rounding floor of the gradient,
  `eps * max_j (|G| |c|)_j`, is `1.6e-14` here against a slack of `4.2e-13`. Only a method that
  ends with a linear solve on the right support gets there.
- LARS starts do not help because the path has ties at every exact dependency, and they hand
  feature-sign a start with the same degenerate support.

So the fault is two-fold: an active-set method whose linear solve is undefined on a singular
block, and a first-order fallback on a problem with condition number `2e6`.

## 3. Proposed algorithm

### 3.1 Semismooth Newton augmented Lagrangian on the Gram

Reference: Li, Sun and Toh (2018), "A highly efficient semismooth Newton augmented Lagrangian
method for solving Lasso problems", SIAM Journal on Optimization 28(1), 433-458. The outer loop
is the proximal point algorithm of Rockafellar (1976), "Augmented Lagrangians and applications
of the proximal point algorithm in convex programming", Mathematics of Operations Research 1(2),
97-116. I cite both from memory; the implementer must check them first-hand before they enter
`docs/references.md`, which records how each source was read.

Write `G = Z'Z`, `b = Z'y`. Neither `Z` nor `y` is ever formed.

Outer step, from `x`: `x+ = argmin_c  c'Gc/2 - b'c + lambda |c|_1 + |c - x|^2 / (2 sigma)`.

The inner problem is solved through its dual in the residual `xi`. Parametrize `xi = Z u - y`
(the iterates stay in that set). With `S_t` the soft threshold and
`p(u) = S_{sigma lambda}(x - sigma (G u - b))`:

    psi(u) = u'Gu / 2 + |p(u)|^2 / (2 sigma)            (up to a constant)
    grad_xi psi = Z (u - p),     |grad|^2 = w'Gw,  w = u - p
    generalized Hessian in xi:  I + sigma Z_J Z_J',   J = support of p

By the Woodbury identity the Newton direction is `Z delta` with

    z = (G_JJ + I / sigma)^{-1} (G w)_J,    delta = -w + E_J z,    G delta = -G w + G[:, J] z

and the slope for the Armijo line search is `w' G delta`. At the inner optimum `x+ = p`.

Why this fits the problem:

- The only matrix ever factored is `G_JJ + I / sigma`, which is positive definite for any
  support, of any rank. A Cholesky factorization either succeeds or raises; it never returns
  garbage. That removes the failure mode of feature-sign search.
- Each Newton step changes many coefficients at once, so a degenerate vertex costs a few steps,
  not a cycle.
- Convergence needs neither full rank nor a unique solution. The lasso's KKT map satisfies the
  error bound the theory needs because the objective is piecewise linear-quadratic (Li, Sun and
  Toh 2018, Section 2 and Theorem 3.3 as I recall them; verify the numbering).
- It uses `G` and `b` only, so it fits `_RLoss`, which streams moments and holds no `(n, J)`
  matrix. No eigendecomposition and no rank threshold are needed. I first built it on a rank
  factor of `G` from `eigh` (`ssnal2.py`); the Gram form gives the same iterates without the
  `O(q^3)` factorization or the rank decision.
- Dependencies: `numpy` and `scipy.linalg.cho_factor` / `cho_solve`. No private API.

Schedule (all dimensionless because `diag(G) = 1`): `sigma` starts at 1, grows tenfold per
outer step, and is capped at `1e7`. At most 60 outer steps, 50 Newton steps per outer step, 40
halvings.

### 3.2 Fixed-support refinement

The outer update computes `x - sigma (G u - b)` and subtracts `sigma lambda`. That cancellation
loses about `sigma * eps` digits. In the factor form with `sigma` up to `1e12` the plain method
stalled near KKT `1e-8` (`ssnal.py`). In the Gram form with `sigma <= 1e7` the plain method
still reached the slack on `cd1.pkl` and on all 39 fallback calls of the n = 500 fit, but took
10.4 s for them against 5.9 s with the refinement, and on `slow.pkl` it missed the slack in 60
outer steps and was rescued by the last resort's SVD (`replay2.py`). The refinement is therefore
a speed-up of about 1.8 and the normal route to the slack, not the only one. After each outer
step, on `J = support(x)` with signs `s`:

    repeat (at most 60 times):
        rho = b_J - lambda s - G_JJ c_J          # the residual, computed directly
        stop when max |rho| <= slack
        c_J += (G_JJ + I / sigma)^{-1} rho

This is the proximal point iteration for the equality-constrained quadratic on that support. It
contracts by `1 / (1 + sigma mu)` along each eigen-direction of `G_JJ` with eigenvalue `mu > 0`
and does not move along its null space, so a dependent support is harmless. The point is
returned only if no sign changed and `_optimality <= slack` on all columns. Otherwise the outer
loop continues from the unrefined iterate. A wrong support guess therefore costs one Cholesky
and cannot return a wrong answer.

### 3.3 Last resort

If 60 outer steps end without a point inside the slack, call the existing `_support_solution`
once on the best iterate's support and signs, then return the better point. This keeps the
near-duplicate-pair behaviour that `test_atmle_engine.py` pins: two columns `1e-8` apart have
curvature `1e-16` along their difference, and no proximal method with `sigma <= 1e7` crosses
that in 60 steps. Measured: noise `1e-8` reaches the slack through the last resort with 3
`lstsq` calls, noise `1e-6` through Newton alone with none.

I tried calling `_support_solution` earlier (whenever the support was stable). It was correct
but its one-column deletion search cost 27 s of a 117 s profile, 1,980 SVDs in 53 calls. As a
last resort it is not reached in any of the 39 fallback calls of the n = 500 fit.

### 3.4 Feature-sign budget

`_feature_sign` loops `range(_FEATURE_SIGN_STEPS)` with `_FEATURE_SIGN_STEPS = 64`. In the
n = 500 fit, 4,994 of 5,033 solves took fewer than 48 steps and the other 39 hit the cap; in the
n = 1500 fit none exceeded 15. A step count is deterministic and machine-independent, unlike a
stall test on the objective. The cap costs at most `64 * 2.5 ms = 0.16 s` per stalled penalty at
this width. Newton steps cost about the same as feature-sign steps (one factorization of the
active block each), so handing over at 64 never loses much.

### 3.5 Options considered and rejected

| option | finding |
| --- | --- |
| compiled CD via `Lasso(precompute=G)` on a factor of `G` | 27.5 s for 1e6 sweeps, KKT 1.7e-10; rate set by condition 2e6 |
| strong rules, gap-safe screening, working sets | 306 of 337 columns active at the solution; nothing to remove |
| accelerated proximal gradient with restart | same condition-number dependence as CD, about `sqrt(2e6)` iterations per digit; cannot reach 1e-12 without the same final solve |
| reduced-rank reparametrization (`eigh` of `G`) | works (`ssnal2.py`, 0.1 s) but needs an `O(q^3)` factorization per problem and a rank threshold that is a machine-dependent decision; the Gram form needs neither |
| minimum-norm or QR active-set solves inside feature-sign | fixes the garbage solve but not the degenerate cycling, and changes the primary solver, which risks requirement (d) |
| LARS starts, Cholesky active-set updates | already tried |

## 4. Tolerance

Keep the inner slack at `1e-12 * max(lambda, max|b|)` and the acceptance at
`KKT_TOLERANCE * lambda_max = 1e-8 * lambda_max`. Reasons:

1. The estimator's asymptotics do not need it, but the selection's reproducibility does. The
   chosen penalty is `argmin` of the cross-validated risk. In the 20 selections I ran, the
   relative gap between the smallest risk and the runner-up was as small as `8.4e-6`
   (median `1.7e-4` and `6.0e-4`), and nothing bounds it below.
2. A point accepted at the outer tolerance is not close enough to keep that argmin stable. On
   `cd1.pkl` the compiled-CD point with KKT `1.7e-10` (that is `4e-10 * lambda_max`, well inside
   the acceptance) differs from the solution by `1.3e-7` in fitted values (`sqrt(d'Gd)`) and by
   `3.4e-5` in l1 norm. At the acceptance limit the error would be 25 times larger, the same
   order as the smallest risk gaps. Two machines stopping at different points inside `1e-8`
   could choose different penalties.
3. At the slack the fit is pinned: Newton from the captured start and from zero agree to
   `2.6e-10` in fitted values on `cd1.pkl`, `4e-11` on `cd0.pkl`, `4e-12` on `slow.pkl`.
4. Requirement (d): feature-sign already stops at this slack, so keeping it means
   well-conditioned results do not move at all.
5. It is attainable here with a margin of about 25 over the rounding floor.

The floor `eps * max_j (|G| |c|)_j` grows with the l1 norm of the solution. For a standardized
l1 norm above roughly 10,000 the slack falls below it and no solver can meet it. That case does
not occur in the captured problems (l1 norm 562). I recommend not adding a floor-aware slack
now: it would be an untested branch. When the slack is unattainable the new fallback ends after
its 60 outer steps (well under a second at this width) and returns its best point, which the
`1e-8` acceptance then judges. The old fallback spent 100,000 sweeps in that situation.

## 5. Code changes, by function

All in `src/cleverly/estimators/atmle.py` unless stated. `prototype.diff` has working code for
items 1 to 4; remove its `_NEWTON_STATS` instrumentation.

1. **Constants.** Add `_FEATURE_SIGN_STEPS = 64`, `_SIGMA_START = 1.0`, `_SIGMA_GROWTH = 10.0`,
   `_SIGMA_MAX = 1e7`, `_NEWTON_OUTER = 60`, `_NEWTON_INNER = 50`, `_NEWTON_HALVINGS = 40`,
   `_REFINE_STEPS = 60`, each with a `#:` comment. Delete `_MAX_SWEEPS` and
   `_UNCAPPED_COLUMNS`. Keep `_DEPENDENT` and `_DEPENDENT_SHARE`.
2. **`_feature_sign`.** Change the loop bound to `_FEATURE_SIGN_STEPS`. Add one sentence to the
   docstring on the budget. No other change, so its iterates are unchanged step for step.
3. **`_newton(gram, linear, penalty, start)`** (new), **`_refine(gram, linear, penalty, x,
   sigma, slack)`** (new), **`_soft`** (new). As in section 3. Numpydoc docstrings with the
   derivation of 3.1 and the reason for 3.2.
4. **`_lasso`.** `fallback = _newton(gram, linear, penalty, c)`; update the docstring.
5. **`_coordinate_descent`.** Delete. CLAUDE.md asks for removal of the old thing with its
   callers, tests and docs in the same change.
6. **`_support_solution`.** Keep the code. Rewrite the docstring paragraphs that describe the
   descent and `_MAX_SWEEPS`; its `searched` argument is now always a fresh set.
7. **`_RLoss.path`.** Replace `if self.usable.size > _UNCAPPED_COLUMNS:` by an unconditional
   check of each penalty's solution against `self.tolerance()`. The width rule existed because
   the sweeps were capped above 1,000 columns; the Newton method has the same iteration caps at
   every width, so the rule has no basis left, and CLAUDE.md asks for a refusal over a silent
   approximation. This is the one behaviour change beyond the solver: a fold path that misses
   `1e-8 * lambda_max` now refuses at any width, where below 1,000 columns it used to be scored
   silently. In the n = 500 fit no solution came within a factor 1e4 of that limit. If you would
   rather not widen the refusal in this change, drop the check entirely for now; do not keep the
   width constant.
8. **`_lasso_bytes`.** Recount. Feature-sign's buffers are counted in the `5 q^2`. The Newton
   step holds `gram[:, J]` (`q |J|`), the shifted block and its factor (`2 |J|^2`); the
   refinement holds the block, the shifted block and the factor (`3 |J|^2`). With `|J| <= q`
   that is at most `3 q^2` on top of the Gram, inside the present `5 q^2`, but only if the code
   avoids extra copies: pass `overwrite_a=True` to `cho_factor`, and free the Newton step's
   block before the refinement. `test_the_selection_peak_is_within_its_prediction` passed with
   the prototype as is; add a direct `tracemalloc` test (section 7).
9. **Docstrings.** `lasso_solutions` ("Where the search stalls ... coordinate descent ...").
10. **Docs.** `docs/technical-reference/adaptive-tmle.md` lines 131-141 describe the CD
    fallback and cite Tseng 2001; rewrite for the Newton fallback. `docs/references.md`: add
    Li, Sun and Toh (2018) and Rockafellar (1976); keep Tseng (2001) only if another page still
    cites it (`test_riesz_direct.py` suggests the Riesz solver does). Then run
    `python -m tests.docs_impact --worktree --body-file <draft body>` and `nox -s docs`.
11. **Not touched.** `tests/unit/_atmle_dense_reference.py` stays verbatim. `_lars_starts` stays
    in this change. With one earlier prototype version the n = 500 fit spent 68 s in the lasso
    with LARS starts and 89 s without, but the second run shared the machine with a profiler
    run, so this is weak evidence that LARS still helps. Removing it is a separate question.

No study needs regenerating on the evidence so far: on a well-conditioned problem the result is
bit-identical. `docs/development/method-benchmarking.md` decides this formally; a committed study
whose selection hits the fallback (rank-deficient dictionary at a low penalty) could move by
rounding, and by more where the coefficients are not unique (section 6, risk 1).

## 6. Evidence

Machine: 4 cores, one BLAS thread inside the path, numpy 2.5.3, scipy 1.18.1, scikit-learn 1.9.1.

**Captured problems, single call** (`t3.py`; "slack" is `_slack`, "KKT" is `_optimality`):

| problem | q / rank | call | time | KKT | slack | nonzeros |
| --- | --- | --- | --- | --- | --- | --- |
| `cd1.pkl` | 337 / 307 | `_newton` from the captured start | 0.11 s | 1.13e-13 | 4.19e-13 | 306 |
| `cd1.pkl` | | `_lasso` (64 feature-sign steps, then Newton) | 0.24 s | 1.10e-13 | 4.19e-13 | 306 |
| `cd0.pkl` | 337 / 307 | `_newton` | 0.15 s | 1.43e-13 | 4.19e-13 | 307 |
| `slow.pkl` | 799 / 639 | `_newton` | 1.0 s | 7.4e-15 | 1.11e-13 | 615 |
| `slow.pkl` | | `_lasso` | 1.3 s | 1.7e-14 | 1.11e-13 | 616 |

For comparison on `slow.pkl`, the present feature-sign search converges in 344 steps and 3.3 s.

**Agreement of the fit and the l1 norm** (`t1.py`, `cd_sk.py`). The reference asked for,
scikit-learn's `Lasso` at tight tolerance, cannot reach the slack on this problem (1e6 sweeps,
KKT 1.7e-10), so the agreement with it is limited by its own error:

| comparison on `cd1.pkl` | fit difference `sqrt(d'Gd)` | l1 difference |
| --- | --- | --- |
| Newton vs `Lasso` (1e6 sweeps, KKT 1.7e-10) | 1.3e-7 | 3.4e-5 (of 562.13) |
| Newton from the captured start vs from zero | 2.6e-10 | 8.5e-8 |

The objective agrees with the CD reference to 1.6e-14 (`-2.303675374374118` against
`-2.303675374374102`). On `slow.pkl`, warm and cold starts reach different coefficient vectors
(615 and 616 nonzeros, largest difference 6.6e-3) with the same fit to 4e-12 and the same l1
norm to 2e-11, which is Tibshirani (2013, Lemma 1) observed. The KKT conditions are sufficient
for this convex problem, so a point inside the slack is certified by `_optimality` alone.

**Whole fit, n = 500, p = 14** (`e2e.py`, `tests.unit.test_atmle_streamed._trial(3, 500, 14)`
through `_guarded_fit`): 64.9 s wall, 46.4 s in `_lasso` over 5,033 calls, 39 Newton calls with
971 Newton steps in total (replayed alone: 5.9 s for all 39, slowest 0.21 s), no last-resort
call, largest KKT over all path solutions 0.93 of the slack. The branch as it stands was killed
at 590 s having finished one of ten selections. The remaining 40 s is ordinary feature-sign
stepping (about 27,000 `np.linalg.solve` calls on supports near 300) and is not addressed here.

**Requirement (d), n = 1500, p = 6** (widths 51 to 103): penalty, selected columns,
coefficients, the risk curve and the estimate are bit-identical between the branch and the
prototype for all ten selections. Feature-sign never exceeds 15 steps there, so the new code is
not reached.

**Width** (`scale.py`, `scale2.py`; synthetic hinge-product dictionary with exact dependencies):

| n, q | call | time | KKT / slack |
| --- | --- | --- | --- |
| 800, 2,997 | 100-point path through `_lasso` | 3.1 s | 0.001 |
| 800, 2,997 | `_newton` from zero at the grid bottom (311 nonzeros) | 3.1 s | 0.69 |
| 1,500, 9,993 | 100-point path through `_lasso` | 55 s | 0.0014 |
| 1,500, 9,993 | `_newton` warm, grid point 98 to 99 (588 nonzeros) | 6.3 s | 0.56 |
| 1,500, 9,993 | `_feature_sign` for the same step | 2.9 s | 0.001 |
| 1,500, 9,993 | `_newton` from zero at the grid bottom | 37 s | 0.063 |

This synthetic dictionary never stalls feature-sign, so the Newton rows show its cost when
called directly. A warm call at 10,000 columns costs seconds; a cold call costs 37 s because the
early outer steps at small `sigma` activate thousands of columns. The fallback is always called
warm (from feature-sign's last iterate). I have no captured stall wider than 799 columns, so
"fast at 10,000 columns on a stalled problem" is extrapolated, not measured.

**Existing tests against the prototype** (run with `--noconftest`, because the repository's
conftest refuses a `cleverly` imported from another tree): `tests/unit/test_atmle_streamed.py`
30 passed, 1 failed; the lasso tests of `tests/unit/test_atmle_engine.py` 19 passed, 1 failed.
Both failures are `test_a_fold_path_that_misses_the_tolerance_above_the_cap_refuses` and
`test_a_stalled_feature_sign_search_falls_back_to_coordinate_descent`, which disable the
fallback by patching `_coordinate_descent`. The full suite was not run.

## 7. Risks

1. **Non-unique coefficients.** When `q > rank`, feature-sign and Newton can end on different
   solutions with the same fit (seen on `slow.pkl` and at 9,993 columns: one nonzero more,
   coefficients 3e-3 apart, fit 1e-10 apart). The selected column set then depends on which
   solver finished. This is already true today between feature-sign and CD; the change moves
   where it happens. Held-out predictions are equal only when the dependency also holds on the
   held-out rows, which is the case for structural dependencies of the dictionary but not for
   ones that exist only in a training fold.
2. **A problem that needs more than 60 outer steps.** Two near-duplicate pairs at `1e-8` end at
   KKT `4.2e-10` against a slack of `1e-12` (measured), inside the `1e-8` acceptance. The old
   code also leaves such a support "to the descent"; I did not measure where it ends. With the
   unconditional path check (item 7) a case worse than `1e-8 * lambda_max` refuses.
3. **Memory.** Section 5, item 8. A careless implementation can hold `q^2` more than counted.
4. **Cold cost at large width.** 37 s at 10,000 columns from zero. Not on the path today. If it
   ever matters, start `sigma` higher for a warm start; I did not tune this (starting at 100
   changed the 39-call replay from 5.9 s to 5.7 s).
5. **Rounding-dependent hand-over.** Whether feature-sign reaches the slack within 64 steps can
   differ between machines on a near-degenerate problem. Both routes end inside the slack, so
   the fit agrees to about `1e-10`; with unique coefficients so do they.
6. **`sigma` cap of `1e7`.** `G_JJ + 1e-7 I` has condition number up to about `1e7 * q`. Fine at
   10,000 columns in double precision; `1e8` gave the same results and no speed-up.
7. **References.** Cited from memory; theorem numbers must be checked first-hand.
8. **Baseline timing** for the n = 500 fit is a lower bound (killed at 590 s), and the two
   n = 1500 runs shared the machine with each other.

## 8. Tests to add or change

In `tests/unit/test_atmle_engine.py` unless noted. Each new test carries a control that fails
when the component is wrong, as CLAUDE.md requires.

1. **Rank-deficient witness.** A committed small problem with exact dependencies on which
   feature-sign cycles. Preferably a reduced version of `cd1.pkl` (try a subset of its columns
   that keeps the cycle; 337 x 337 doubles is 900 kB, too large to commit raw), else a seeded
   construction with a spline partition of unity times pairwise products. Assert
   `_lasso(...)` meets `_slack`. *Control:* patch `_newton` to return its start and assert the
   result exceeds `KKT_TOLERANCE * max|b|`, which proves the witness reaches the fallback.
   Assert work by count, not by time: at most `_NEWTON_OUTER` outer steps, counted by patching
   `scipy.linalg.cho_factor`.
2. **The fit and l1 norm are start-independent, the coefficients need not be.** On the witness,
   `_newton` from the stalled start and from zero: `sqrt(d'Gd) <= 1e-8` and l1 norms within
   `1e-6` relative. Do not assert equal coefficients.
3. **Refinement.** Do not use "patch `_refine` to `None`, the witness fails" as the control on
   the main witness: measured, Newton alone still reaches the slack on `cd1.pkl`. Test `_refine`
   directly. Take the exact solution, perturb its nonzeros by `1e-9`, and assert `_refine`
   returns a point inside the slack with the same support. *Control:* flip the sign of the
   correction (`c_J -= ...`), by patching `scipy.linalg.cho_solve` to return its negative, and
   assert the result is `None` or outside the slack. If a small problem is found where Newton
   without `_refine` and without `_support_solution` misses the slack (`slow.pkl` is one at 799
   columns), add it as the end-to-end control.
4. **The shift is load-bearing.** Put the `G_JJ + I / sigma` construction in one small helper
   so a test can patch it. On a support wider than the rank, the unshifted block must make
   `cho_factor` raise `LinAlgError`, and the shifted one must not. This guards the presence of
   the regularization term, which vanishes from every check on a full-rank support.
5. **Refinement refuses a wrong support.** Give `_refine` a point whose support contains a
   column that must be zero at the solution: it returns `None` (sign change), never a point
   outside the slack. *Control:* the correct support returns a point inside it.
6. **Agreement on a well-conditioned problem.** On `witness()` (already in the file) `_newton`
   from the start equals `_reference_lasso` to `1e-10`; measured `1.1e-11`. This is the nonzero
   witness that the Newton direction's sign and the soft threshold are right: a sign error in
   `delta` or `gdelta` makes the line search fail and the residual stay above the slack.
7. **Feature-sign budget.** Patch `_FEATURE_SIGN_STEPS = 1` and assert selections on
   `lasso_problem(2, n=400)` keep the same penalty and selected columns and coefficients within
   `1e-8`; this exercises Newton on every penalty of a path and pins requirement (d) by
   construction. Measured with the prototype: same penalty and columns, chosen coefficients
   identical, risk curve within `2.3e-13` relative, 25 Newton calls. *Control:* with `_newton`
   also disabled the selection refuses.
8. **Retarget** `test_a_stalled_feature_sign_search_falls_back_to_coordinate_descent` and
   `test_feature_sign_search_reaches_the_optimum_where_eager_entry_cycles` to patch `_newton`;
   rename the first.
9. **Near-duplicate pair** (`test_the_fallback_leaves_a_wrong_near_duplicate_column...`): call
   `_newton` in place of `_coordinate_descent`. Measured: noise `1e-8` and `1e-6` both reach the
   slack and equal `_lasso` from zero to `1e-14`. The `lstsq` count bound of 10 should hold
   (one last-resort call); re-measure it, and update the comment about `_MAX_SWEEPS`.
10. **`test_a_support_with_several_dependent_directions_is_left_to_the_descent`**: keep the
    `_support_solution` counting assertions, reword "left to the descent".
11. **`tests/unit/test_atmle_streamed.py::test_a_fold_path_that_misses_the_tolerance_above_the_cap_refuses`**:
    drop the `_UNCAPPED_COLUMNS` patch, patch `_newton` to the identity, rename (no cap). With
    item 7 of section 5 this also covers narrow problems; add the control that the unpatched
    solver does not refuse on the same data.
12. **Memory** (`test_atmle_streamed.py`): `tracemalloc` peak of one `_newton` call on a
    rank-deficient Gram of about 600 columns stays within `_lasso_bytes`'s lasso share.
13. **Tiers and budget.** No new module, so `tests/tiers.py` is unchanged. Every new test runs
    in well under a second at these sizes; check `tests/ci-budget.json` after adding them.

Checks before hand-off, per `docs/development/testing-strategy.md`: the fast suite
(`pytest -q -n auto --dist loadgroup`), `ruff` over the whole tree, `mypy`, `nox -s docs`, and
the docs-impact script. `test_the_selection_peak_is_within_its_prediction` takes about two
minutes alone and is the one to watch for the memory recount.
