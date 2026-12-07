# X141 plan rev 6, review 6

Verdict: **amend then implement**

- Plans commit read: `321c628` (plan rev 6). Diff read:
  `git diff 74a345c 321c628 -- rows/X141/plan.md`, against `rows/X141/plan-review-5.md` and its
  remediation table. Only the changed text and what it touches were checked. Code read and run
  at cleverly-tmle `claude/project-thread-dy0om6`, `6a96dc74` (the working tree, read-only).
- Counts: blocker 0, major 2, minor 1, nit 2.
- Scratch: `/tmp/claude-0/-home-user/f935d3b4-3588-519d-b6a5-621bd462ab68/scratchpad/review6/`
  (`S` below). numpy 2.5.3, scikit-learn 1.9.1, float64, 4 cores.

## Review 5 findings

| finding | closed? | note |
| --- | --- | --- |
| major 1 (LARS above `7 q^2`) | closed | `_lars_starts` passes `max_iter = _LARS_STEPS_PER_COLUMN * q` with the constant at 1, so the path array `(q + 1) x q` is never grown. Measured 4.26 to 4.93 `q^2` without `G`, 5.93 at most with it, against the counted `7 q^2` (check 1). On the tightness fixture the LARS stage is 5.58 `q^2` with `G` and everything else held (check 2). `W` = 9,210 at 10k x 100, 1.88 GB at 5,800 (check 4) |
| minor 1 (release order, `2q x 2q` QR) | **partly** | Section 3 now matches the code (`_working_basis.py:497-524`): the bias factor is filled from the arm factors at the kept columns, and they are deleted before `independent_columns(bias_factor)`. Section 2's "(a `2q x 2q` QR)" is still there (nit 1) |
| minor 2 (10k x 100 wall) | closed in form | The row states a wall expectation and a 24 h miss rule. The arithmetic behind it is off (new minor 1) |
| nit 1 (`q_e` 5,449) | closed | |
| nit 2 (`W` about 8,700) | closed | Now "about 9,200" under the new count; `lars_columns(5449, 10898)` = 9,210 |
| nit 3 (`D` units) | closed | `D` in elements, `2 B` in bytes outside it, as `_dictionary_bytes` computes |

The other change of rev 6 (feature-sign keeps the LU solve, Cholesky dropped) matches the code:
`_active_solve` is `np.linalg.solve`, then `lstsq` (`atmle.py:614-619`).

## Checks

1. **LARS at `max_iter = q`, review 5's worst shapes.** `S/lars_branch.py` calls the branch's
   `atmle._lars_starts` on standardized Gaussian Grams with the problem's 100-point grid, down to
   `1e-4 alpha_max` (or `1e-2`), under tracemalloc started after `G` and `b` exist:

   ```
   $ cd S && python lars_branch.py
   gaussian rows=600 q=600 ratio=0.0001: peak=4.70 q^2 (+G 1 = 5.70), held after=0.181 q^2, grid points at/below last knot=29, 4.1s
   gaussian rows=480 q=600 ratio=0.01: peak=4.26 q^2 (+G 1 = 5.26), held after=0.171 q^2, grid points at/below last knot=1, 0.8s
   gaussian rows=480 q=600 ratio=0.0001: peak=4.54 q^2 (+G 1 = 5.54), held after=0.171 q^2, grid points at/below last knot=30, 4.5s
   gaussian rows=800 q=800 ratio=0.0001: peak=4.64 q^2 (+G 1 = 5.64), held after=0.128 q^2, grid points at/below last knot=31, 8.8s
   gaussian rows=640 q=800 ratio=0.0001: peak=4.54 q^2 (+G 1 = 5.54), held after=0.128 q^2, grid points at/below last knot=30, 8.9s
   gaussian rows=1000 q=1000 ratio=0.0001: peak=4.63 q^2 (+G 1 = 5.63), held after=0.102 q^2, grid points at/below last knot=30, 13.7s
   gaussian rows=1280 q=1232 ratio=0.0001: peak=4.66 q^2 (+G 1 = 5.66), held after=0.082 q^2, grid points at/below last knot=25, 24.6s
   gaussian rows=1600 q=1232 ratio=0.0001: peak=4.78 q^2 (+G 1 = 5.78), held after=0.082 q^2, grid points at/below last knot=19, 21.6s
   gaussian rows=1200 q=600 ratio=0.0001: peak=4.93 q^2 (+G 1 = 5.93), held after=0.171 q^2, grid points at/below last knot=21, 3.4s
   gaussian rows=1500 q=1500 ratio=0.0001: peak=4.64 q^2 (+G 1 = 5.64), held after=0.067 q^2, grid points at/below last knot=30, 36.9s
   ```

   The structure agrees (`sklearn/linear_model/_least_angle.py`): `Gram.copy()` (line 566), `L`
   (614-617), `Gram_copy` (633), the path `(q + 1) x q` (592) and `L_` (782) give at most
   `5 q^2 + q`; the resize branch (836-841) needs `n_iter >= q + 1`, which `max_iter = q` excludes.
   So `6 q^2`, `7 q^2` with `G`, is an upper bound for the call, and the count with `G` holds
   with at least 1.07 `q^2` to spare. The times above are under tracemalloc; without it the
   capped path at q = 1,231 takes about 3 s on one thread (check 3).

2. **Test 10's tightness fixture, by stage.** The whole forced-LARS fit did not finish:
   `S/t10_measure.py` ran 80 minutes, and was then stopped (major 2 says why). Three shorter
   runs measure each stage of the first selection under tracemalloc started inside `_select`, with
   `_STALLED_STEPS = -1` and `atmle._BLOCK_BYTES`, `atmle._SEGMENT_BYTES` and
   `_working_basis._BLOCK_BYTES` at 1 MiB. The guard's prediction is 87.1 MB (`lars_columns` =
   5,800, so the lasso phase `7 x 1232^2 x 8 + 2 MiB` sets it); 1/1.5 of it is 58.1 MB.

   ```
   $ python S/t10_stages.py     # cwd /home/user/cleverly-tmle; stops after the first bias LARS call
   WorkingDictionary.fit: held at entry 0.4 MB, peak 76.4 MB, above entry 76.0 MB; held after 0.5 MB
   _RLoss build: held at entry 0.6 MB, peak 37.6 MB, above entry 36.9 MB = 3.05 q^2 at q=1231; held after 12.8 MB
   _RLoss build: held at entry 0.6 MB, peak 37.5 MB, above entry 36.9 MB = 3.04 q^2 at q=1231; held after 12.8 MB
   LARS: held at entry 12.8 MB, peak 67.7 MB, above entry 54.9 MB = 4.53 q^2 at q=1231; held after 13.8 MB
   peak in _select so far 76.4 MB
   $ python S/dict_stages.py    # inside WorkingDictionary.fit
   _arm_factors: entry 0.7 MB, peak 17.7 MB (above entry 17.0), after 8.6 MB; earlier peak 3.5
   independent_columns input (1600, 616) = 7.9 MB: entry 16.5 MB, peak 43.1 MB (above entry 26.7), after 16.5 MB; earlier peak 17.7
   independent_columns input (1600, 1232) = 15.8 MB: entry 16.5 MB, peak 76.0 MB (above entry 59.4), after 16.6 MB; earlier peak 43.1
   fit done: peak 76.0 MB; q_b^2 x 8 = 12.14 MB
   ```

   The effect model's six LARS calls (q = 615) peak at 18.6 MB (`S/t10_upto.out`). After the
   first bias LARS call, the fold paths hold `G` and feature-sign's buffers, below the LARS stage.
   So the selection peak is about 76.4 MB: within the prediction (0.88 of it) and above 1/1.5 of
   it. Both assertions of test 10 hold at the branch, but the peak is the dictionary phase at
   6.26 `q_b^2`, where the model counts `5 q_b^2` (62.8 MB). The upper bound holds only because the
   LARS term (85 MB) is larger. The cause is a code defect that no planned test catches (major 1).
   With it fixed, the peak would be the LARS stage, 67.7 MB (0.78 of the prediction), still inside
   the band.

3. **Where the fixture's time goes.** `S/capture.py` saves the first bias fold problem of the
   fixture (q = 1,231 usable, 1,280 rows, grid down to `1e-4 lambda_max`). `S/fold_time.py` runs
   the branch's `_RLoss.path` on it with LARS forced, at 1 and 2 steps per column, one BLAS thread,
   no tracemalloc, with a 1,500 s timeout:

   ```
   fold_time_1.out:  LARS 6.5s (incl. a second path for its knots): 1232 knots, last knot/lmax=1.52e-02
   fold_time_2.out:  LARS 23.3s (incl. a second path for its knots): 2463 knots, last knot/lmax=2.14e-04
   fold_time_1.out (last line):  lam/lmax=1.45e-04 0.66s cd=0 wall 75s
   fold_time_2.out (last line):  lam/lmax=1.45e-04 0.45s cd=0 wall 33s
   ```

   Both runs finish 96 penalties (75 s capped, 33 s uncapped). Both then spend the remaining 24
   minutes on the 97th (`1.32e-4 lambda_max`) and are killed by the timeout. `S/fold_where.py`
   dumps the stack at 100, 200 and 300 s. It is inside `_feature_sign` (`atmle.py:707` and
   `713`, the active-set solve) each time, so this is feature-sign's `20 q + 100` iteration loop
   and not the coordinate-descent fallback. The capped path stops at `1.52e-2 lambda_max`, so
   55 of the 100 grid points lie below its last knot on this problem, not about 30.

4. **Rev 6's numbers.** `lars_columns(5449, 10898)` = 9,210; `_dictionary_bytes` = 4.818 GB;
   `_lasso_bytes(8000, 9210)` = 3.651 GB; `7 x 5800^2 x 8` = 1.884 GB. At the fixture,
   `lars_columns(616, 1232)` = 5,800, `_dictionary_bytes` = 62.8 MB, `_lasso_bytes(1232, 5800)` =
   87.1 MB, equal to the guard's figure that the spy recorded.

## New findings

### Major 1: the branch's TSQR keeps every row, so the arm factors are `n_arm x q` and not `q x q`. No planned test catches this, and the dictionary phase is under-counted

`_arm_factors` (`_working_basis.py:642-657`) reduces each block with
`scipy.linalg.qr(stacked, mode="r")`. In SciPy, `mode="r"` returns the full `M x N` R, with zero
rows below row `N` (`qr(rand(50, 10), mode="r")[0].shape == (50, 10)`). So each factor grows by
every block's rows, and at the end it holds all of its arm's rows. At the fixture the stacked
effect input is `1600 x 616` and the bias factor `1600 x 1232`, not `1232 x 1232`. The dictionary
phase measures 6.26 `q_b^2` against the counted `5 q_b^2` (check 2). The repeated QRs also cost
`O(n^2 q)` time. At the R0 cell (n = 100,000, p = 100), each arm factor would be about
80,000 x 5,449 doubles, which is O(GB) per arm and outside the guard.

This is a code defect, but the plan's tests let it through. Test 7 compares Grams, kept sets and
"R up to row signs", and an R padded with zero rows has the same Gram and pivots. Test 10's
tightness fixture still passes, because the LARS term is larger than the inflated dictionary
phase (check 2). The second-check fixture asserts no peak. Only the C2 memory and time cells
would show the defect, after hours of runs. This is the exact-law blindness that CLAUDE.md asks
a witness for.

Remediation: fix `_arm_factors` to keep `R[: min(M, N)]` (or `mode="economic"` on the
`R`-only path). In section 3 or test 7, state that each factor has at most `q` rows, and add a
witness that fails on the padded factor: assert the factor's shape, or assert that the
dictionary-phase tracemalloc peak at n = 20,000, p = 4 with `B` = 1 MiB does not grow with `n`
(for example, it equals the peak at n = 5,000 within a few `B`).

### Major 2: test 10's tightness fixture does not finish. Feature-sign runs for more than 23 minutes on a single penalty of its first bias fold path, with or without the cap

On the fixture's captured first bias fold problem, the path solves 96 penalties in 75 s. Its
97th penalty then runs past the 25-minute timeout inside `_feature_sign`, both at
`max_iter = q` and at `2 q` (check 3). The fixture has 5 selections, each with `K + 2 = 7` bias
paths of this shape, so the test as written cannot fit the fast suite or `tests/ci-budget.json`.
The upper-bound and 1/1.5 assertions could not be checked end to end. They hold stage by stage
(check 2). The stall does not come from rev 6's cap, but it lies in the regime that rev 6 says
LARS serves: kept width near the rows, and the grid reaching `1e-4 lambda_max`. Up to `20 q + 100`
active-set LU solves at one penalty is a time defect in the X154-F2 sense. It also bears on the
10k x 100 cell's wall (minor 1).

Remediation: profile the stall (iteration count reached, whether the active set cycles), and
either fix it under X154-F2 or record it as a known miss in section 5. Also give test 10's
tightness fixture a bounded run time. For example, stop the fixture's grid at `1e-2 lambda_max`
by patching the grid ratio. The capped path still takes its full `q` steps at this fixture,
because its last knot is at `1.52e-2`, so the LARS stage and the peak are unchanged. Alternatively,
use fewer outer or inner folds. State the measured test time in the plan.

### Minor 1: the 10k x 100 wall expectation is computed from a tracemalloc timing and leaves out the `V` selections and the polishing

The C2 row says "LARS at q = 1,232 took 21 to 24 s on the branch, so a q = 8,000 path may take on
the order of an hour and a selection runs up to `K + 2` bias problems". The 21 to 24 s is the
tracemalloc-instrumented figure (check 1). Without tracemalloc, the capped path at q = 1,231
takes about 3 s (check 3). Two things are missing. With the default `form="cv"`, there are
`V = 5` selections, so up to `V (K + 2)` = 35 bias paths, plus the effect paths. And the time
after LARS is not counted: the warm-started polishing of the 55 points below the capped path's
last knot more than doubled the path's time at the fixture (75 s against 33 s), and one penalty
did not finish at all (major 2). Restate the expectation from an untraced timing and from the
count of `V (K + 2)` paths. Say that the cap costs path time where its last knot lies above the
grid's bottom ("costs time only" stays true). Replace "about 30 of 100 such points" with "data
dependent: 19 to 31 of 100 on Gaussian problems, 55 on the test 10 fixture".

### Nits

1. Section 2, "Bias dictionary": "(a `2q x 2q` QR)" still describes a QR that neither section 3
   nor the code runs. Say that `[[R0, 0], [R1, R1]]` is itself the factor passed to the screen.
2. Section 2.2, "about 0.1 `q^2` held afterwards (the starts)": the starts are `100 q`, which is
   0.07 to 0.18 `q^2` over the measured range (check 1). Write `100 q`, as section 3 does.

## Remediation (plan rev 7)

| finding | adopted / rejected | section changed | note |
| --- | --- | --- | --- |
| major 1 | adopted | 3 (code), 4 (test 14) | `_arm_factors` keeps `R[:min(rows, q)]`; code at cleverly-tmle `da833a10`; 80-fit kept-set check against bcf54f01 still 0 mismatches; shape test added |
| major 2 | adopted | 2.2, 4 (test 10) | The stall is the rank-deficient cycling that `solver-plan-fable.md` diagnoses; fixed by the 64-step cap and the Newton fallback. Fixture now p = 14, n = 500, stopping after the first selection (23 s on the branch, both bounds pass) |
| minor 1 | adopted | 2.2, 5 (C2) | Untraced 3 s LARS timing, `q^3` scaling, the 5 selections and polishing counted; the below-knot share stated as data-dependent (30 and 55) |
| nits | adopted | 2.3, 2.2 | "(a `2q x 2q` QR)" removed; starts written as `100 q` |
