# X141 part 2, step 2: implementation review, round 1

Branch `claude/x141-p2` at `629b66e13d` against main `f1be1d38`; plan rev 4.1 (`rows/X141/p2/plan.md`,
sections 2 to 4).

Note on the checkout: partway through this review, `/home/user/cleverly-tmle` was switched to a
detached `origin/main` (`aafe5f1`). I did not make that change. Everything below was read and run
from `git archive 629b66e13d`, extracted to `scratchpad/p2/wt` with `PYTHONPATH=.:src`, and I
checked that `cleverly` was imported from that tree. Nothing in either repo was edited.

**Verdict: FIX.** There are no blockers, and the library code is correct on every check I ran. Both
majors are in the tests: two mutation controls are rigged to fail, and section 4 coverage that the
plan assigns to step 2 is missing. All of it can be fixed in the tests alone.

## What I verified (no finding)

- **Main's dense solver.** `tests/unit/_riesz_dense.py` differs from main's
  `min_distance.fit_direct`/`_path`/`_loadings`/`_low_start` only in the entry point's name.
  At the default thread count it reproduces `_riesz_dense_golden.npz` bit for bit.
- **Each member fitted together equals that member fitted alone, bit for bit.** I compared
  `fit_members` on every member with `fit_streamed` on each member alone, using `_StageSource`.
  The cases were three arms with a categorical history (cell zero rows, so the zero-row skip
  runs) and two policies (shared Gram); theorem and appendix tunings; cv and fixed penalties;
  the default block and 97-row blocks. `rho`, `scales`, `losses`, `c1`, `passes`, `sweeps` and
  `level` are `array_equal` in all 40 cases. So the zero-row skip, the policy Gram sharing, the
  `id`-keyed shared evaluation and the lockstep give the same result as fitting alone.
- **Discrete decisions against dense on edge cases the committed fixtures lack**
  (`scripts/edges.py`, default and 13-row blocks):
  - a wide dictionary with inf losses (the theorem path stops at the first unbounded value);
  - wide appendix;
  - appendix `max_iter=2` (passes run out) and `max_iter=0`;
  - zero weights plus an all-zero column (inf losses, scale 1);
  - negative weights (the `np.triu` branch);
  - categorical appendix with zero weights;
  - a tiny fixed penalty on the policy.

  `c1`, `passes`, both convergence flags, `inner_sizes` and the positions of the infs are
  identical. The largest gap in alpha is 3.8e-15 and in the scales 8e-16.
- **The appendix lockstep follows main's per-set loop.** The start is re-read from `b^low` at
  each `c1` while `rho` warm-starts. An unbounded pass skips the `c1` and leaves `start`
  unchanged. `passes` and `Solve(rho, last sweeps, converged)` match main, and so does the
  `max_iter=0` record.
- **The fold-0 cell baseline in diagnostics equals main's bit for bit.** Column 0 of
  `StageDictionary.evaluate` is always `np.ones`, so `1.0*x == x`.
- **The streamed balance agrees with the dense one** on a policy fit at 23-row blocks, with
  uniform and with non-uniform weights: largest relative gap 4e-16.
- **No n x p array in the Riesz path.** I patched `StageDictionary.evaluate`/`low_columns` to
  record the rows of every call from `src/` and set `_BLOCK_ROWS=40`. No call exceeds 40 rows on
  the arm theorem, arm appendix and `Shift` policy end-to-end fits, which cover the fit,
  prediction and diagnostics. The same holds across all of `test_riesz_longitudinal.py`, apart
  from that test's own dense substitute.
- **Arms evaluate once per block.** `history.observed is history.states[level]` for arms, so the
  `id` cache gives one evaluation per block.
- **Memory held matches the plan's guard shape.** Each member and fold keeps `K` packed
  triangles; policies share one object, so the guard over-predicts there, which is safe. Theorem
  fits unpack one problem at a time. Appendix fits keep `6m` live problems while the sums stay
  alive.
- **`evaluate()` returns the stored alpha bit for bit.** The fit and `evaluate()` share one block
  partition, and `test_the_stored_representer_reproduces_its_arrays` checks the alpha with
  `array_equal`.
- **The test edits are not rigged.** The spies were rewired correctly, with `args[2]` as units
  under `fit_members`. The warm-start test identifies each path by the identity of its `G`
  array and checks the lockstep order. The `_path` call-modulo in the sweep-limit test matches
  member-major order.
- **Test runs.** `test_riesz_streamed.py` 62 passed (6 s serial, also under
  `OPENBLAS_NUM_THREADS=1`); `test_riesz_direct.py` and `test_riesz_longitudinal.py` 137 passed;
  `test_study_provenance.py` 230 passed.

## Major

**M1. Two mutation controls are rigged to fail, so they do not test the mutations they name.**
`tests/unit/test_riesz_streamed.py:251-257, 278-301`

- **`_penalty_from_weight`** sets `count=round(problem.total * 0.8)`. The honest mutation,
  `count=round(problem.total)`, moves alpha by exactly 0.0 on arm-theorem, arm-fixed and
  policy-theorem. The fixture's weights are normalized to mean one over the fixture, and the
  fixture is the outer training fold, so `W_T == N_T` on the outer set (1200 vs 1200.0). In
  `fit_point` the weights are mean-one over the whole sample, so `W_T != N_T` per outer fold,
  and that is exactly the slip the control exists to catch. Fix: in the fixtures, normalize the
  weights over a larger sample and take a subset of it, as `fit_point` does. Then use the honest
  mutation.
- **`_loss_from_moments`** adds "a deliberate slip": it drops the factor 2. Without the slip the
  moment-form loss differs by 3.5e-16 on arm-theorem and 1.7e-16 on policy-theorem, so the test
  passes only because of the slip and shows nothing about why the loss must be computed
  row-wise. The plan asks for a near-collinear fixture that fails on the loss values against the
  section 4 bound. Either build that fixture, or remove the control and record in the plan that
  it was dropped and why.
- **`_own_held_out_scales`** (minor, same pattern) multiplies the scales by 1.5 instead of using
  the held-out rows' own scales. The honest mutation moves the losses by 1.8e-2, so it would
  pass. Use it.

**M2. Plan section 4 coverage that step 2 owns is missing. The code is right, as checked above,
but nothing committed pins it.** `tests/unit/test_riesz_streamed.py`, `_riesz_stream_fixtures.py`

- Every streamed-against-dense fixture is a single-member `ArraySource`. The fixtures never
  exercise `_StageSource` (the shared `q` evaluation, `shared_observed`, more than one member),
  and no test asserts that `fit_members` gives each member the fit it would get alone. Add the
  bitwise member-alone comparison (cheap: `scripts/members.py` runs in seconds at n = 1,500),
  plus a two-arm and a two-policy fixture.
- The fixtures have no empty cell, no zero or negative weight, no unbounded grid value or inf
  loss, no appendix run that exhausts `max_iter`, and no all-zero column. The committed golden
  losses are all finite, and passes are at most 5 of 10. The `np.triu` branch for negative
  weights in `accumulate_members` (`_moments.py:386-387`) is never run by a committed test. Add
  the cases from `scripts/edges.py` to the dense-decision test.
- Four plan mutations are missing:
  - the observed cell applied at the intervention state;
  - another arm's state not exactly 0;
  - inner folds dealt by row rather than by unit;
  - an arm's Gram or scales divided by its cell's weight instead of `W_T`, with two arms.

  The second and third are partly covered by existing end-to-end tests
  (`test_an_arm_representer_is_zero_at_every_other_arm_state`,
  `test_inner_folds_keep_each_cluster_whole`). The first and fourth have no control at all.
- The plan's per-row alpha bound and the loss and loading bounds are not tested. Only `G`, `M`,
  `s` and `W` are checked against bounds; losses are held to the flat 4e-12 tolerance.

## Minor

- **m1. The golden comparison can break on another BLAS.** `test_riesz_streamed.py:91` compares
  `rho` elementwise with `rtol=1e-10, atol=0`. On this machine, `OPENBLAS_NUM_THREADS=1` alone
  gives 2.5e-11 on `policy-theorem/rho`, whose smallest nonzero |rho| is 6.8e-6: a 4x margin
  with only the thread count changed. A different BLAS in CI could cross it, which goes against
  the CLAUDE.md rule on floating library versions. Compare `rho` relative to `max|rho|`, or
  compare alpha alone.
- **m2. The library still holds the dense helpers.** `column_scales`, `moments` and `riesz_loss`
  stay in `min_distance.__all__`, and only tests and `_riesz_dense.py` use them. The plan says
  the library keeps only the streamed forms. The "frozen" dense baseline also imports these
  helpers, plus `Boundedness` and `coordinate_descent`, from live library code, so an edit to
  them changes the baseline silently. Only the golden check at 1e-10 would notice. Move the
  three dense helpers into `_riesz_dense.py`.
- **m3. The diagnostics tests are narrow.** In `test_riesz_streamed.py:341-368`:
  - The streamed-against-dense diagnostics tests cover arms with uniform weights only.
  - Line 357's comment promises a mutation ("the balance of another member's representer…"),
    but the test asserts only `balance > 0`.
  - The import at line 350 sits inside the loop.

  Add a policy stage, non-uniform weights and a real wrong-member witness.
- **m4. The memory witness covers only `fit_streamed` with a hand-written source.** It does not
  reach `fit_point`, `_StageSource`, `_evaluate`, diagnostics or the longitudinal route. My
  evaluation-size probe found no n x p array there. A committed version would be cheap: patch
  `StageDictionary.evaluate` and assert rows <= `_BLOCK_ROWS` over one arm, one appendix and one
  policy fit end to end. Measured margin of the current bound: an increment of 2.29 MB against
  the 3.24 MB bound.
- **m5. `dsyrk`'s return value is discarded.** At `_moments.py:385`, `dsyrk(..., overwrite_c=1)`
  relies on the update happening in place, which holds only for an F-contiguous float64 `c`.
  Write `works[k] = dsyrk(...)` so a silent copy can never leave the Gram at zero.
- **m6. `_streamed_balance` evaluates more than it needs.** At `diagnostics.py:333-339` it
  evaluates the dictionary 4 times per block: two passes times two states, through `columns()`
  without the shared `evaluated` cache, and for an arm both states read the same history. This
  is performance only, but diagnostics run on every fit. Share the evaluation across the two
  states.

## Nit

- **Unreachable empty-fold path.** `_moments.py:358, 436`: the low-moment placeholder
  `np.zeros((0, 0))` for an empty fold would fail to broadcast in `training()`. It cannot happen
  today, because `inner_assignment` guarantees non-empty folds. Use `None`, or assert.
- **Undocumented private members.** In `direct.py`, `_StageSource.n/p/members` and `columns`
  have no docstrings. They are private, so numpydoc does not validate them, but the rest of the
  module documents its members.
- **Docstring wording.** The `Blocks` docstring says "every block fits in `CACHE_BYTES`"; it
  means all blocks together. The `_moments` module docstring says a fit "gives the same numbers
  on every machine"; that holds only up to BLAS.
- **Error order with several members.** With more than one member, an exception from a later
  member (for example a failed `linprog`) can now surface before an earlier member's unbounded
  error. Main fitted the members one after another. Only the message changes.
- **`stage_source` return type.** Its docstring gives the return type as `object`; the
  annotation says `_StageSource`.

## Scripts (scratchpad/p2/scripts)

- `members.py`: each member fitted together against the same member fitted alone, bitwise.
- `edges.py`: dense against streamed on the edge cases above.
- `mut.py`, `mut2.py`: the honest mutations of M1.
- `rows.py`, `rowplug.py`: the evaluation-size probe (n x p witness).
