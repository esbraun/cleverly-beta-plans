# X141 plan rev 7, review 7

Verdict: **amend then implement**

- Plans commit read: `b29263c` (plan rev 7). Diff read:
  `git diff 321c628 b29263c -- rows/X141/plan.md`, against `rows/X141/plan-review-6.md` and its
  remediation table, with `rows/X141/solver-plan-fable.md` for the new fallback. Only the changed
  text and what it touches were checked. Code read and run at cleverly-tmle
  `claude/project-thread-dy0om6`, `da833a10` (read-only): `_lasso`, `_feature_sign`,
  `_newton`, `_refine`, `_shifted_factor`, `_soft`, `_support_solution`, `_RLoss.path`,
  `_lasso_bytes` in `atmle.py`, and `_arm_factors` in `_working_basis.py`. The baseline is
  `tests/unit/_atmle_dense_reference.py`.
- Counts: blocker 0, major 1, minor 3, nit 4.
- Scratch: `/tmp/claude-0/-home-user/f935d3b4-3588-519d-b6a5-621bd462ab68/scratchpad/review7/`
  (`S` below). numpy 2.5.3, scipy 1.18.1, scikit-learn 1.9.1, float64, 4 cores.
- The literature (Li, Sun and Toh 2018; Rockafellar 1976) was not read here. The plan already
  makes reading both first-hand a precondition for `docs/references.md`. The derivation below
  is checked on its own terms.

## Review 6 findings

| finding | closed? | note |
| --- | --- | --- |
| major 1 (TSQR keeps every row) | closed | `_arm_factors` keeps `r[: min(r.shape)]` (`_working_basis.py:657-660`). Section 3 says so, and test 14 asserts `(width, width)` on 3,000 rows. With the old line, the factor would have about 1,500 rows, so the test is a real witness. It passes (check 6) |
| major 2 (test 10 fixture does not finish) | closed | The cause, feature-sign cycling on a rank-deficient support, is fixed: `cd1.pkl` takes 0.30 s through `_lasso` (check 1). The fixture is now p = 14, n = 500 and stops after the first selection. It passes with three other tests in 22 s (check 6) |
| minor 1 (wall arithmetic) | closed | Untraced 3 s; `3 x (8000/1232)^3` = 821 s, about 14 min; 5 selections of `K + 1` bias paths, which matches `select_working_model`: K fold paths and one full path. The below-knot share is now called data-dependent |
| nit 1 (`2q x 2q` QR) | closed | |
| nit 2 (`100 q`) | closed | |

## Checks

1. **The branch's fallback on the captured problems** (`S/newton_probe.py`, one BLAS thread):

   ```
   cd0.pkl q=337 lam/lmax=1.2e-04 _lasso: 0.27s KKT=1.39e-13 slack=4.19e-13 nnz=307 counts={'_shifted_factor': 25, '_refine': 7}
   cd1.pkl q=337 lam/lmax=1.0e-04 _lasso: 0.30s KKT=1.10e-13 slack=4.19e-13 nnz=306 counts={'_shifted_factor': 35, '_refine': 7}
   cd1.pkl q=337 _newton(0): 0.20s KKT=2.93e-14 nnz=306 l1=562.133268 (start: l1=562.133268)
   slow.pkl q=799 lam/lmax=9.7e-03 _lasso: 1.24s KKT=1.68e-14 slack=1.11e-13 nnz=616 counts={'_shifted_factor': 70, '_refine': 6}
   slow.pkl q=799 _newton(start): nnz=615, _newton(0): nnz=616, l1 32.906006 both
   ```

   These reproduce `solver-plan-fable.md` section 6, including the non-unique coefficients on
   `slow.pkl` with a common l1 norm. `_support_solution` is not reached on any of them.

2. **The derivation, by hand, against the code** (`atmle.py:292-370`). The inner problem is
   `min_c c'Gc/2 - b'c + lambda|c|_1 + |c - x|^2/(2 sigma)`. Its optimality condition is
   `c = S_{sigma lambda}(x - sigma(Gc - b))`. The gradient of `psi(u) = u'Gu/2 + |p(u)|^2/(2 sigma)`
   is `G(u - p) = G w`, because `d|S_t(v)|^2/2 / dv = S_t(v)` and `dv/du = -sigma G`. So
   `Z w = 0` makes `p` the inner minimizer. `psi` depends on `u` only through `Z u`, and it is
   1-strongly convex there: the Hessian is `I + sigma Z_J Z_J'`. Woodbury gives
   `(I + sigma Z_J Z_J')^{-1} Z w = Z(w - E_J (G_JJ + I/sigma)^{-1} (Gw)_J)`, which is the code's
   `delta = -w + E_J z`, with `gdelta = G delta` and slope `w'G delta = -|Zw|^2_{H^{-1}} < 0`.
   `gu` is `G u` (`_gradient(...) + linear`), and `gw = gu - G[:, J] p_J` is `G w`. The Armijo
   test, the halving and the break on no decrease are standard. `x <- p` after the inner loop is
   an inexact proximal step. It needs no inner accuracy for correctness, because nothing is
   returned without a check (next point). The inner stop at `|Zw| <= 1e-14 scale` is a fixed
   tolerance, not the summable one of the theory. With 60 outer steps that does not matter,
   because the result is certified by `_optimality` and not by the convergence theorem.
   `_refine` is the proximal point iteration on the fixed-sign quadratic. Its update
   `c += (G_JJ + I/sigma)^{-1}(target - G_JJ c)` is the exact prox step.

   **What can be returned.** `_refine` returns only a point with unchanged signs and
   `_optimality <= slack` on every column (`atmle.py:282-289`). `_support_solution` returns
   only a point that meets the slack. The `best` iterate after 60 outer steps is returned
   unchecked. `_lasso` keeps the smaller residual, and `_RLoss.path` now refuses any penalty
   above `KKT_TOLERANCE * lambda_max` (`atmle.py:452-455`). So a point that is not optimal
   reaches the risk only if it lies between the slack and the tolerance, and then nothing
   records that it happened (minor 2).

3. **Mutations of `_newton`: which witnesses see them** (`S/mutations.py`; `witness()` from the
   test helper, the captured problems, and `_duplicate_problem(1e-8)`; KKT as a multiple of the
   slack):

   ```
   [none] witness(): 0.43 |c-ref|=1.1e-11; cd1.pkl: 0.27; slow.pkl: 0.065; dup 1e-8: 0.00035
   [z sign flipped] witness(): 7e+08 |c-ref|=8.9e-03; cd1.pkl: 1e+07; slow.pkl: 8.6e+10; dup 1e-8: 0.00035
   [z dropped (gradient step)] witness(): 7e+08; cd1.pkl: 1e+07; slow.pkl: 8.6e+10; dup 1e-8: 0.00035
   [gdelta inconsistent] witness(): 7e+08; cd1.pkl: 3.8e+07; slow.pkl: 2.2e+10; dup 1e-8: 0.00035
   [no refine] witness(): 0.0012; cd1.pkl: 0.15; slow.pkl: 0.0075; dup 1e-8: 0.00035
   [no refine, no last resort] witness(): 5.6 |c-ref|=7.1e-11; cd1.pkl: 7.4e+02; slow.pkl: 7.3e+02; dup 1e-8: 4e+02
   [sigma not grown] witness(): 0.0012; cd1.pkl: 1.8e+07; slow.pkl: 2.1e+10; dup 1e-8: 0.00035
   [soft threshold sign] witness(): 7e+08; cd1.pkl: 6.1e+07; slow.pkl: 1.4e+11; dup 1e-8: 7.8e+02
   ```

   Test 13's agreement on `witness()` to `1e-10` catches a sign error in the direction, a missing
   or inconsistent Woodbury term and a wrong soft-threshold sign, as the fable claims. The
   duplicate test does not catch them, because the last resort hides them. A `sigma` that never
   grows is caught only by the rank-deficient witness, which test 13 includes. Without
   `_refine`, the last resort still brings every problem to the slack. Without both, the plain
   method ends 5.6 times the slack away on `witness()` and 740 times away on `cd1.pkl` (minor 1).

4. **The unconditional path check on ordinary data.** `S/fits.py` runs 15 default fits
   (`_guarded_fit(_trial(seed, n, p))`, linear and logistic learners, `form="cv"`) at
   n = 150 to 800 and p = 2 to 12. It records every `_lasso` solve:

   ```
   seed=1 n=200 p=2 2s solves=5014 newton=0 capped=0 over_slack=0 max KKT/tol=4.5e-06 -> ok
   ...
   seed=8 n=250 p=8 10s solves=5022 newton=0 capped=0 over_slack=0 max KKT/tol=1.4e-05 -> ok
   seed=10 n=300 p=10 19s solves=5017 newton=19 capped=19 over_slack=0 max KKT/tol=9.5e-05 max KKT/slack=0.95 -> ok
   seed=13 n=200 p=12 15s solves=5039 newton=23 capped=23 over_slack=0 max KKT/tol=9.2e-05 -> ok
   seed=14 n=150 p=10 27s solves=5031 newton=19 capped=19 over_slack=0 max KKT/tol=9.1e-05 -> ok
   seed=15 n=400 p=10 37s solves=5068 newton=0 capped=0 over_slack=0 max KKT/tol=2.7e-05 -> ok
   ```

   (`S/fits_all.out` has all 15 lines.) No fit refused. No solution of about 75,000 missed the
   slack, and the largest residual was `9.5e-5` of the tolerance, so the check has a margin of
   10^4 on ordinary data. Every capped solve went to Newton and met the slack.
   `S/compare.py` runs each selection of seed 10 (n = 300, p = 10) through both the branch and
   the bcf54f01 reference. The selections that do not reach Newton agree in kept set and
   penalty index, with risks within `1.1e-10` relative. The bias selection with 4 Newton calls
   took 3.3 s on the branch, and the reference did not finish it in 240 s. So bcf54f01 stalls
   on ordinary small data too, and this fit could not be compared.

5. **Memory of the fallback** (`S/mem.py`, `S/wide_dup.py`, `S/mem_lastresort.py`). The figures
   are tracemalloc peaks above an existing `G`, in `q^2` doubles. tracemalloc sees numpy's
   LAPACK buffers: `np.linalg.svd` of `1000 x 1000` peaks at 8.02 `n^2`.

   ```
   cd1.pkl q=337: _newton 2.69, _lasso 2.63, _refine 2.58
   slow.pkl q=799: _newton 1.98, _lasso 2.18, _refine 1.96
   wide near-duplicate problem, q=600 (n=2400, one pair 1e-8 apart, started on the wrong column):
     _newton: 5.2s KKT/slack=0.00084 last-resort calls (support sizes)=[562, 561] peak 7.96 q^2 above G
   direct _support_solution, |J|=530 of q=600, one near-null direction: peak 7.06 q^2 above G
   ```

   The Newton step and the refinement stay within the plan's `3 q^2` and so, with `G`, within
   the lasso share of `5 q^2`. The last resort does not (major 1).

6. **Targeted tests at `da833a10`** (`-p no:cacheprovider`, no bytecode written):

   ```
   $ python -m pytest -q tests/unit/test_atmle_streamed.py -k "peak_is_within or fold_path or arm_factors or blas"
   4 passed, 136 deselected in 21.97s
   $ python -m pytest -q tests/unit/test_atmle_engine.py -k "lasso or newton or duplicate or feature_sign or fallback or dependent or kkt"
   15 passed, 88 deselected in 0.38s
   ```

## New findings

### Major 1: the last resort's SVD holds about `8 |J|^2` on top of `G`, so the fallback exceeds the lasso share it is said to fit, and the guard can under-predict

The plan says: "The fallback's buffers (`gram[:, J]`, the shifted block and its factor, at most
`3 q^2`) fall inside the lasso phase's `5 q^2` of section 3". That holds for `_newton`'s steps and
for `_refine` (check 5). It does not hold for `_support_solution`, which `_newton` calls as its
last resort, and which the plan keeps. That function holds `sub` (`|J|^2`), runs `lstsq`, then
runs the full `np.linalg.svd(sub)`, which peaks at about `8 |J|^2` (U, Vt, a copy and the gesdd
work). It keeps `Vt` alive through `null = ...[2][-1]`, a view, while it recurses into a child
`lstsq` on `|J| - 1` columns. On a 600-column problem with one near-duplicate pair, `_newton`
reaches the last resort at `|J|` = 562 and peaks at 7.96 `q^2` above `G`, about 9 `q^2` in all.
The plan counts `5 q^2`, or `7 q^2` where LARS is admitted. Where the screen keeps most of the
bias columns, which is the regime test 10 exercises, the lasso phase sets the prediction, and
the guard's upper bound fails by about 30 to 80 %. Test 13's memory witness ("one `_newton`
call on a rank-deficient Gram") does not reach the last resort (2.69 `q^2` on `cd1.pkl`), so no
planned test would show this. The single-direction search is reachable: the AMD EPYC regression
behind `_duplicate_problem` produced exactly this kind of start, and the wide version above
triggers it.

Remediation: make the last resort fit the share, or count it. For example, take the null
direction without a full SVD, by `scipy.linalg.eigh(sub, subset_by_index=[0, 0])` or by inverse
iteration with `_shifted_factor`. Read the count of near-null directions from the singular values
that `lstsq` already returns. Copy the null vector and release `sub` and the factors before the
recursion. Then state the last resort's buffers in section 2.2's count. To test it, add to
test 13 a tracemalloc witness on a wide near-duplicate problem that reaches `_support_solution`
(assert that it was called), bounded by `_lasso_bytes`'s share minus `G`. If the SVD stays,
raise the lasso factor to cover it and recheck test 10's 1/1.5 lower bound.

### Minor 1: `_refine` and the last resort are load-bearing, not a speed-up; the fable's evidence for "plain method reaches the slack" does not hold on the branch, and test 13 lacks an end-to-end control for them

`solver-plan-fable.md` section 3.2 says that without refinement "the plain method still reached
the slack on `cd1.pkl` and on all 39 fallback calls", which makes the refinement "a speed-up of
about 1.8". On `da833a10`, with `_refine` disabled, `cd1.pkl` reaches the slack only through
`_support_solution`. With both disabled, it ends at 740 times the slack, and `witness()` at 5.6
times (check 3). Every problem tried here needs the two finishing steps, and in particular the
final linear solve on the support. Correct the fable's 3.2 (or mark it as a prototype
measurement). Add to test 13 the control that is now free: with `_refine` and
`_support_solution` both patched out, `_newton` on `witness()` misses the slack. With the
unpatched code, it meets it.

### Minor 2: a path solution accepted between the slack and the tolerance is silent, though the plan argues that such a point can move the chosen penalty

Section 2.2 keeps the slack at `1e-12` because a point accepted only near `KKT_TOLERANCE` could
change the cross-validated argmin between machines. But when Newton misses the slack, `_newton`
returns its best point, and the path accepts anything up to `1e-8 * lambda_max` with no record
(check 2). The plan's argument then predicts a reproducibility hazard that no output reveals. Add
to the selection's `notes` (the lasso-work entry of section 3) the count of path solutions
outside the slack and their largest residual as a share of the tolerance, and say so in 2.2. In
check 4 the count was 0 over about 75,000 solves, so the entry costs nothing on ordinary data and
marks the cases the argument is about. On the 64-step cap and the slack as statistical choices:
both are sound. Every accepted point is certified by the KKT conditions, which are sufficient
for this convex problem. The fit and the l1 norm are unique (Tibshirani 2013), and the cap only
changes which solver returns a point inside the slack. The residual effect is the choice among
non-unique coefficients, which risk 1 of the fable already states.

### Minor 3: at large widths the hand-over is routine, not a fallback, and the plan gives no per-call work bound

`_FEATURE_SIGN_STEPS` counts active-set steps, and feature-sign enters one column per settled
step. A penalty where more than 64 columns enter therefore always goes to `_newton`. At the C2
widths (kept bias width up to about 8,000, support growing over 100 grid points), that is
expected for many penalties, but the plan's evidence for 64 comes from fits with q at most 337.
One `_newton` call can factor `|J| x |J|` up to `60 x (50 + 1)` times, plus the last resort's
`lstsq` calls, all under the path's one BLAS thread. The fable measured 6.3 s warm and 37 s cold
at 9,993 columns, and has no captured stall above 799 columns. State this bound in section 2.2,
and in the C2 row record the Newton calls, the factorizations and Newton's share of the wall.
The miss rule then has a profile to report.

### Nits

1. `_refine`'s docstring (and section 3.2 of the fable): the iteration "does not move along
   [the] null space" only when `b_J - lambda s` lies in the range of `G_JJ`. Otherwise it drifts
   by `sigma` times the null component on each step. The result is still safe (it ends `None` or
   certified), but the sentence overclaims.
2. `_newton`'s inner `_shifted_factor` is not guarded for `LinAlgError`, though `_refine` is. A
   Gram that is non-PSD by more than `1e-7` after the Schur partialling-out would escape as a raw
   numpy error and not as the KKT refusal. That is unlikely, but one `try` would keep the
   refusal path uniform.
3. Section 2.2: "a point accepted only at `KKT_TOLERANCE` (the `1.7e-10` CD point)". That point
   is `4e-10 lambda_max`, which is 1/25 of the tolerance. Say "well inside the tolerance", as the
   fable does.
4. Section 4: tests 13 and 14 come before test 12.

## Remediation (plan rev 8)

| finding | adopted / rejected | section changed | note |
| --- | --- | --- | --- |
| major 1 | adopted | 2.2, 4 (test 13) | `_support_solution` takes the null direction from one `eigh` eigenvector and releases the block before recursing (cleverly-tmle `ed2674ed`); on review 7's q = 600 probe the peak fell from 7.96 to 2.67 `q^2` above `G`; memory witness at q = 300 added (peak within `3 q^2`, last resort reached) |
| minor 1 | adopted | 2.2, 4 (test 13) | Stated as load-bearing; control test with both off added |
| minor 2 | adopted | 2.2 | `Selection.inexact` and `Selection.worst` record the solutions accepted between the slack and the tolerance |
| minor 3 | adopted | 2.2, 5 (C2) | Per-call bound stated; C2 records Newton's share of each wall |
| nits 1-4 | adopted | 2.2, 4 | `_refine` docstring corrected; `LinAlgError` guard in the Newton step; "inside `KKT_TOLERANCE` (1/25 of it)"; tests reordered |
