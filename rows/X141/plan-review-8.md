# X141 plan rev 8, review 8

Verdict: **implement**

- Plans commit read: `a348631` (plan rev 8). Diff read:
  `git diff b29263c a348631 -- rows/X141/plan.md`, against `rows/X141/plan-review-7.md` and its
  remediation table. Only the changed text and the code it describes were checked. Code read and
  run at cleverly-tmle `claude/project-thread-dy0om6`, `ed2674ed` (read-only), diffed against
  `da833a10`: `_support_solution`, `_newton`, `_refine`, `_shifted_factor`, `_RLoss.path`,
  `Selection` and `select_working_model` in `atmle.py`, and the six new tests in
  `tests/unit/test_atmle_streamed.py`.
- Counts: blocker 0, major 0, minor 2, nit 4.
- Scratch: `/tmp/claude-0/-home-user/f935d3b4-3588-519d-b6a5-621bd462ab68/scratchpad/review8/`
  (`S` below). Same environment as review 7: numpy 2.5.3, scipy 1.18.1, float64, 4 cores. The
  machine was shared (load about 8), so the timings are loose. The memory figures are not
  affected.

## Review 7 findings

| finding | closed? | note |
| --- | --- | --- |
| major 1 (last resort's SVD at `8 \|J\|^2`) | closed | `scipy.linalg.eigh(sub, subset_by_index=[0, 0])` takes the one eigenvector, and `del sub, rhs` drops the block before the recursion (`atmle.py:981-984`). On review 7's q = 600 probe the peak above `G` is 2.67 `q^2` with eigh and 7.96 with the SVD restored. The null search runs in both (check 2). The direction is the same as the SVD's (check 1). The new memory witness is a real control: it fails with the SVD restored (check 2). See nit 2 for its margin |
| minor 1 (refine and last resort load-bearing) | closed | Section 2.2 says so, and `test_the_refinement_and_the_last_resort_are_load_bearing` is the control. On its witness, `_newton` ends at 0.094 of the slack with both finishers and at 7.6 times the slack with both off (3.9 from zero). With only one of them off, it still meets the slack (check 3), so the test is aimed correctly at the pair |
| minor 2 (silent inexact solutions) | closed in code, untested | `_RLoss.path` counts each accepted solution above `_slack` and keeps the largest `residual / tolerance()`. `select_working_model` sums the counts and takes the maximum over the K fold paths and the final path. The final path runs only to the chosen penalty. The record lives on `Selection`, which reaches users through `AdaptiveTMLEFit.working_models[i].effect/.bias`. The arithmetic is right (check 4). No test ever sees a nonzero value (minor 1) |
| minor 3 (per-call work bound) | mostly closed | The bound `60 x 51` matches the code: 50 inner factorizations and one `_refine` factorization in each of 60 outer steps. C2 records Newton's share of the wall. The bound leaves out the last resort's least-squares solves (minor 2) |
| nit 1 (`_refine` null-space claim) | not closed | The new docstring sentence is still wrong (nit 1 below) |
| nit 2 (`LinAlgError` in the Newton step) | closed | A `try` around `_shifted_factor` breaks the inner loop. That outer step then ends through `x = p`, the residual check, `_refine` and the growth of `sigma`, as section 2.2 says. Later steps at a larger `sigma` fail again cheaply, and the last resort and the caller's tolerance still decide. Untested (nit 4) |
| nit 3 (CD point at 1/25 of the tolerance) | closed | |
| nit 4 (test order) | closed | Tests 11 to 14 are now in order |

## Checks

1. **eigh's null direction compared with the SVD's last right singular vector**
   (`S/direction.py`). The blocks are standardized Gram matrices with one near-duplicate pair or
   one near-dependent triple, perturbations from `1e-12` to `1e-5`, and q from 5 to 120. The
   check keeps only blocks where `_support_solution`'s own test finds exactly one singular value
   at or below `_DEPENDENT * s_max`:

   ```
   cases=186 max(1-|cos|)=1.11e-15 search order differs=0 negative smallest eigenvalue=55
   exact duplicate: eigh shares [0.70710678 0.70710678] svd shares [0.70710678 0.70710678] first tried eigh 5 svd 3
   ```

   In 55 of the cases the smallest eigenvalue is a rounding negative, and the two vectors agree
   to the last digit even there. They agree because eigh's index 0 is the algebraically smallest
   eigenvalue, the SVD's last vector belongs to the smallest `|eigenvalue|`, and the other
   eigenvalues all lie above `_DEPENDENT * s_max = 1.5e-8 s_max` in modulus. The two choices
   could part only if `G_JJ` had a negative eigenvalue below `-1.5e-8 s_max`. A Gram matrix
   cannot have one beyond rounding, and the Newton step's Cholesky would already fail there.
   The sign of the vector does not matter, because only `|null|` is read. One difference is
   real: with an *exact* tie in share (a duplicated column), the stable argsort can try a
   different column first. The returned point can then be a different member of the
   non-unique solution set. That point is still certified to the slack. The pivoted QR removes
   exact duplicates from the dictionary before the lasso, and no near-tie flipped the order in
   the 186 cases. No finding.

2. **The memory witness and the last resort** (`S/memtest.py`, `S/realtest.py`). The figures
   are tracemalloc peaks above `G`, in `q^2` doubles. The first two lines run the witness's own
   problem through the test function as written. The SVD variant patches `scipy.linalg.eigh` to
   return the old `np.linalg.svd(sub)[2][-1]`:

   ```
   test as written, eigh: peak 2.80 q^2  passed
   test as written, SVD:  peak 8.31 q^2  FAILED
   eigh q=600: KKT/slack=0.0011 support_solution |J|=[562, 561] null-search |J|=[562] peak 2.67 q^2
   svd  q=600: KKT/slack=0.0011 support_solution |J|=[562, 561] null-search |J|=[562] peak 7.96 q^2
   ```

   At q = 300 the witness reaches `_support_solution` on 286 columns and runs the null-direction
   search once, then solves one child on 285 columns. The witness therefore covers the finding.
   Its 2.80 `q^2` peak comes from Newton's own step, not from the search. That step holds
   `gram[:, J]`, the shifted block and the Fortran copy that `cho_factor` makes, at
   `|J| / q = 0.95`. The search by itself peaked at 2.3 (`S/split.py`). Section 2.2's "measured
   2.0 to 2.7 `q^2`" therefore understates this witness slightly (nit 2).

3. **The load-bearing control** (`S/bearing.py`, on the `_rank_deficient()` witness, KKT as a
   multiple of the slack, from the stalled start and from zero):

   ```
   both on         0.0937 / 0.0675
   no refine       0.0011 / 0.0011
   no last resort  0.0937 / 0.0675
   both off        7.56   / 3.88
   ```

4. **`inexact` and `worst`, by reading the code** (`atmle.py:463-468`, `1202-1235`). `residual`
   and `_slack(linear, lam)` are on the same standardized scale as `_lasso`'s own stop, so the
   count measures exactly what section 2.2 means. Each `_RLoss` starts at zero. The first
   problem in `select_working_model` is used only for the grid and runs no path. The fold
   problems are summed and maximized before `del sub`, and the final problem is added once. A
   fold's `worst` is relative to that fold's `tolerance()`, which is the tolerance its refusal
   uses, so "share of the tolerance" is consistent. `arm_hierarchy`'s `replace` keeps both
   fields. The `lambda = 0` least-squares branch is not counted, and needs no count, since it
   is not a lasso solve.

5. **`_refine`'s new docstring sentence, in exact arithmetic** (an inline probe: two identical
   columns and a start with opposite signs on them, `sigma = 1e3`, `lambda = 0.1`):

   ```
   null component of b - lam s: -0.1414   of b: -4.1e-17
   step 0 null coordinate -140.9 / step 1 -282.3 / step 2 -423.8
   ```

   `b_J = Z_J' y` lies in the range of `G_JJ`, but `lambda s` does not in general. When the
   signs on a dependent pair disagree, the residual has a null component of
   `-lambda P_null s`, and each step moves `sigma` times that component (nit 1).

6. **Targeted tests at `ed2674ed`** (`-p no:cacheprovider`, `-B`):

   ```
   $ python -m pytest -q tests/unit/test_atmle_streamed.py -k "newton or rank_deficient or shift or refinement or reference or keeps_the_selection or load_bearing or lasso_share"
   7 passed, 32 deselected in 2.67s
   $ python -m pytest -q tests/unit/test_atmle_engine.py -k "lasso or newton or duplicate or feature_sign or fallback or dependent or kkt or selection"
   18 passed, 85 deselected in 6.04s
   ```

## New findings

### Minor 1: `Selection.inexact` and `Selection.worst` have no nonzero witness

Both fields are zero on every fit review 7 ran, about 75,000 solves. Any of these mutations
would pass every planned test:

- never incrementing the count;
- taking the fold paths' counts and dropping the final path's (or the reverse);
- dividing by the slack instead of the tolerance;
- summing `worst` instead of taking its maximum.

The plan's argument for the slack (section 2.2) rests on this record being right when it
matters. That is the case the scientific-changes rule covers, a term that vanishes at the
truth. Add a test to section 4 (with test 11 or 13). One way: monkeypatch `atmle._slack`
inside `_RLoss.path` only, or wrap `_lasso` to return its solution plus a perturbation sized
to land at a known share of the tolerance at one penalty. Then assert:

- the exact `inexact` count over the K folds and the final path;
- `worst` at that share, to a loose relative tolerance.

The control is the unpatched selection, with `inexact == 0`.

### Minor 2: the per-call work bound leaves out the last resort

Section 2.2 says that one `_newton` call costs at most `60 x 51` factorizations. The last
resort then adds one `lstsq` (SVD-based `gelsd`, several times the cost of a Cholesky) at the
support. It adds one more for each column whose share of the null direction exceeds `1e-6` of
the largest share. A near-duplicate pair gives two such solves. A column that is nearly the
sum of `m` others, as hinge and indicator identities in a dictionary can make it, gives up to
`m + 1` such solves, each of size about `|J|`. At C2 widths, such a solve on a support of
several thousand columns is not small next to the Newton steps. State the term, as "plus at
most `m + 2` least-squares solves of the support, `m` the columns of the near-null
direction". Have C2 record the last-resort calls next to Newton's share of the wall, so that
a slow cell can be attributed.

### Nits

1. `_refine`'s docstring (`atmle.py:677-679`): "along its null space the residual has no
   component in exact arithmetic" is false whenever `lambda s` has a null component, as with
   opposite signs on a dependent pair (check 5: a drift of 141 per step). Behaviour is safe,
   because the sign check returns `None`. Say instead that the iteration moves along the null
   space by `sigma` times the null component of `b_J - lambda s`, which vanishes only when a
   solution with these support and signs exists, and that a sign change then ends it.
2. Test 13's memory witness (`test_the_last_resort_stays_within_the_lasso_share`) asserts only
   that `_support_solution` was called. The search is what it guards, and the search runs
   only past the first `lstsq` and the one-near-null-direction test. A later change that ends
   `_support_solution` early would leave the test passing and blind. Spy on the null-direction
   search too, for example by asserting that `searched` gained a key or by wrapping
   `scipy.linalg.eigh`. The bound `3 * 8 * q * q` is the plan's own ceiling, and the witness
   sits at 2.80 of it. Newton's step alone approaches 3 as `|J| / q` approaches 1. Bounding
   by the lasso share less `G` (`4 q^2`), as review 7 suggested, keeps the control: the SVD
   peaks at 8.3. Section 2.2's "measured 2.0 to 2.7" should read "2.0 to 2.8".
3. `select_working_model`'s comment "The fold paths compute no KKT residual: only the final
   solution's is read" (`atmle.py:1209`) has been stale since `da833a10`. Every path solution
   is now checked, and now counted.
4. The `LinAlgError` guard in `_newton` has no witness. A test that patches `_shifted_factor`
   to raise on its first call costs nothing, and it should assert that `_newton` still returns
   a point the KKT check judges, with no raw `LinAlgError`.

## Remediation (plan rev 9)

| finding | adopted / rejected | section changed | note |
| --- | --- | --- | --- |
| minor 1 | adopted | 4 (test 13) | Test forces `inexact > 0` by nudging `_lasso` 1e-10 relative; unpatched selection is the control (cleverly-tmle 2nd commit after `ed2674ed`) |
| minor 2 | adopted | 2.2, 5 | Last-resort solves added to the per-call bound; C2 records last-resort calls |
| nits 1-4 | adopted | code, 4 | `_refine` docstring rewritten (drift until a sign changes); memory test bound 4 `q^2`, plan reads 2.0 to 2.8; stale fold-path comment fixed; guard test added |
