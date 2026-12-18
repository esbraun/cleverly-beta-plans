# X141 part 2, step 2: implementation review, round 2

Branch `claude/x141-p2` at `a7433121a4`. Round 1 reviewed `629b66e13d`. Main is `f1be1d38`
(`/tmp/main-wt`, read only). Plan: `rows/X141/p2/plan.md`, sections 2 to 4.

I read and ran everything from `git archive a7433121a4`, extracted to `scratchpad/p2/wt2` and run
with `PYTHONPATH=.:src`. I checked that `cleverly` was imported from that tree. I did not edit
either repo. The probe scripts are in `scratchpad/p2/scripts/r2_*.py` and `golden2.py`.

**Verdict: FIX.** The library changes are correct. Most of round 1 is resolved, and the new
mutation controls are honest. Three problems remain:

- **B1.** `ruff format` fails on `min_distance.py`, so the lint job would go red.
- **M1.** The golden check compares `rho`, which this fixture does not determine. It fails with
  single-threaded OpenBLAS.
- **M2.** The test module's reason for dropping the loss-from-moments control is not accurate.
  The control can be built.

All three fixes are small.

## Round-1 findings: status

| finding | status |
| --- | --- |
| M1 `_penalty_from_weight` rigged | **Resolved.** The fixtures now draw weights over `n + n//4` and keep `n`, so `W_T != N_T` (arm-fixed: N 900, W 904.1; the inner sets differ by 0.1 to 2%). The honest mutation `count=round(problem.total)` moves alpha by 1.5e-3 on arm-fixed, 3.1e-4 on arm-theorem and 6.5e-4 on policy-theorem. The threshold is 4e-9. |
| M1 `_loss_from_moments` slip | **Removed, but the reason given is wrong.** See M2 below. |
| M1 `_own_held_out_scales` ×1.5 | **Resolved.** It now uses each held-out fold's own `sqrt(diag S_f / W_f)`, which is the honest mutation. The losses move by 2.6e-2. |
| M2 `_StageSource` and members | **Resolved.** There is a bitwise member-alone test over three arms and two policies, theorem and appendix, cv and fixed, at block 97 and the default. The single-member `_StageSource` fit is not compared with dense directly. That is acceptable: the blocks equal the whole evaluation bit for bit, so the `_StageSource` and `ArraySource` blocks are identical. |
| M2 edges | **Mostly resolved.** `edge_fixtures()` adds the cases from `scripts/edges.py`, and the dense comparison passes at the default block and at 13 rows. I confirmed by probe (`r2_edges.py`) that the edges are reached: wide-theorem has 4 of 6 losses inf; max_iter 2 gives 2 passes against 5 natural ones; max_iter 0 gives 0 passes; the zero column gets scale 1 and 3 of 6 losses are inf; the `np.triu` branch runs 5 times at the default block and 73 times at 13 rows. There are gaps; see m1 and m2. |
| M2 four mutations | **Resolved, and all four are honest.** `_cell_at_intervention` multiplies `bs` by `cells[level]`, the observed cell, and moves alpha by 0.84. `_cell_weight` replaces `W_f` with the fold's cell weight `S_f[0,0]` (column 0 is the constant), with three arms, and moves alpha by 0.53. Dealing folds by row moves alpha by more than 4e-9 on a fixture with clusters. In the `cell_at -> None` test, the clean value at another arm's state is exactly 0 and the mutated value is nonzero. |
| M2 bounds | **Resolved for the loss and the loading. The per-row check is weak; see m3.** The loss and loading bounds follow the plan's formula. They are tight: on the true fit the error is about 1e-3 of the bound, and the bound is about 2-3e-13 of the value. Scaling by `(1+1e-13)` is caught on the loading. `(1+1e-12)` is caught on the loss for policy-theorem, and `(1+1e-11)` is caught on every fixture (`r2_bound.py`). So the bounds are not loose. |
| m1 golden `rho` tolerance | **Not resolved. It is now a major; see M1.** |
| m2 dense helpers | **Resolved.** `column_scales`, `moments` and `riesz_loss` moved to `tests/unit/_riesz_dense.py`, and every caller was updated (`test_riesz_direct.py`, `test_riesz_longitudinal.py`, `test_riesz_mar.py`, `test_riesz_streamed.py`). Grep finds no use in `src/`, `docs/`, `tests/studies/` or `tests/canonical/`. Every name in `min_distance.__all__` resolves. |
| m3 diagnostics | **Resolved.** The tests now cover arm, weighted arm and policy, at block 5 and the default. There is a real wrong-member witness: the balance at the other arm's alpha differs by more than 1e-3 relative. The import is out of the loop. |
| m4 evaluation size | **Resolved.** A test spies on every `evaluate` and `low_columns` call end to end, at `_BLOCK_ROWS=40`, on arm theorem, arm appendix and policy. |
| m5 `dsyrk` | **Resolved.** `works[k] = dsyrk(...)`. `close()` iterates the list, so the reassignment is safe. |
| m6 balance evaluations | **Resolved.** One `evaluated` dict per block serves both states, so an arm evaluates once per block and a policy twice (two histories). The in-place `star -= observed` on a policy's cached `q` is safe: the cache is local to the block, and `observed` is a new array. |
| nits | The empty-fold placeholder is now an `assert`, which is correct: `inner_assignment` refuses fewer units than folds, and a fixed-penalty fit has one fold with every row. Docstrings were added for `_StageSource.n/p/members/columns`. The `Blocks` and `_moments` docstrings were fixed. The `stage_source` return type was fixed. The error-order nit was left as is, which is fine. |

**Golden records.** The records were rewritten because the fixtures changed. With main's
`src` (`/tmp/main-wt`, `f1be1d38`) and the branch's `_riesz_stream_fixtures.py` and
`_riesz_dense_record.py`, `record(main fit_direct)` equals `_riesz_dense_golden.npz` bit for bit
on all 78 keys at the default thread count (`scripts/golden2.py`). So main's solver wrote them.
`_riesz_dense.py` reproduces them under the current test, which passes at the default thread
count. Single-threaded OpenBLAS breaks this; see M1.

**Tests run.** `test_riesz_streamed.py`: 115 passed. `test_riesz_direct.py`,
`test_riesz_longitudinal.py` and `test_riesz_mar.py`: 159 passed. `mypy` over the configured
scope is clean, and `ruff check` is clean.

## Blocker

**B1. `ruff format --check` fails on `src/cleverly/riesz/min_distance.py:164-170` and
`:449-455`.** Removing `column_scales`, `moments` and `riesz_loss` left 5 and 4 blank lines in a
row. The `lint` job runs the formatter check and would fail.
**Fix:** run `ruff format src/cleverly/riesz/min_distance.py`. Its diff only collapses those
blank runs. I checked with ruff 0.16.9; the pin is 0.16.1, but blank-line collapsing behaves the
same in both.

## Major

**M1. The golden check compares `rho`, which the fixture leaves undetermined, and it fails
under `OPENBLAS_NUM_THREADS=1`.** `tests/unit/test_riesz_streamed.py:105-121`

- The default dictionary repeats its cell column by design, so `G` is singular. The coordinate
  descent's split between the two copies then depends on the last bits of `G`.
- On the regenerated `policy-theorem` fixture, single-threaded BLAS moves the whole coefficient
  to the other copy. Main's own solver with 1 thread differs from the golden `rho` by **0.509**,
  with `max|rho| = 1.018`. Its alpha differs by 8e-15.
- `OPENBLAS_NUM_THREADS=1 pytest -k dense_baseline` fails: `policy-theorem/rho, 0.509 <= 1.02e-10`.
  It passes with 2 and 4 threads.
- The round-1 fix, a tolerance relative to `max|rho|`, cannot hold here. A different OpenBLAS
  kernel (`DYNAMIC_ARCH` picks one per CPU), another BLAS, or a runner with a different core
  count can flip the split. That breaks the CLAUDE.md rule that a test tolerates rounding from
  library versions.
- The streamed-against-dense tests already compare alpha only, and they pass at 1 thread.

**Fix:** leave `rho` out of the golden comparison. It is determined only through alpha, and the
records already hold `alpha` and `alpha_star`. Keep the other fields. A comment should say why
(the duplicated cell column makes the split arbitrary).

**M2. The reason given for dropping the loss-from-moments control is not accurate.**
`tests/unit/test_riesz_streamed.py:22-26`

The docstring makes two claims, and both are wrong:

- It says "at the coefficients the L1 solver reaches the two differ by rounding alone … so no
  fixture separates them". That holds only at the solver's fitted `rho`. The plan's control is
  about the loss computation, and `_held_out_losses` takes any coefficients: the bound test
  already passes a stub path, `SimpleNamespace(rho=...)`. `scripts/r2_lossmom.py` builds the
  separating case:
  - It appends to arm-theorem a near-copy of column 1 (noise 1e-6) and sets `rho[1] += 1e6`,
    `rho[-1] -= 1e6`.
  - The row-wise loss stays within the plan's bound: error/bound at most 3e-9.
  - The moment form `rho' S_f rho - 2 m_f' rho` breaks the bound in every fold: error/bound
    from 88 to 6,100.
  - At the fitted `rho` both forms sit within the bound (0.004 at most). That matches the
    docstring, but it is not the right fixture.
- It says "the moment form would need each held-out fold's `S`". `FoldMoments` already
  accumulates and keeps every fold's packed `S_f`; `fit_streamed` deletes `sums` just before
  `_held_out_losses`. So the moment form needs no extra storage. The real reason the loss is
  summed row-wise is precision under cancellation, which is what the bound measures.

**Fix (preferred):** add the control.

- Write `_loss_from_moments(patch)` to replace `md._held_out_losses` with the moment form built
  from `FoldMoments.accumulate` (as in `scripts/mut.py`, without the slip).
- Build the near-collinear fixture with cancelling coefficients, as `r2_lossmom.py` does.
- Assert that the library's losses meet the bound from `test_the_held_out_losses_and_loadings…`
  and that the mutated losses break it in at least one fold. Factor the bound into a helper so
  both tests use it.

The probe runs in well under a second.

**Fix (alternative):** keep it dropped, and rewrite the docstring. It should say that the forms
separate only at coefficients with cancellation, which the L1 fit does not reach on these
fixtures, and that the reason for the row-wise sum is precision, not storage. Record the drop in
the plan.

## Minor

**m1. The edge docstring is false for `wide-appendix`, and its alpha check is trivially true.**
`tests/unit/_riesz_stream_fixtures.py:154`

- The docstring says the wide dictionary's "losses run to infinity under both tunings". On
  wide-appendix, 0 of 4 losses are inf. The appendix path has no inf losses on this fixture.
- Streamed and dense both end with `rho = 0` there, so the edge test's alpha check reduces to
  `not np.any(a)`.

**Fix:** correct the docstring: "under the theorem tuning; the appendix tuning reaches an all-zero
fit". Or change the fixture so the appendix path also hits an unbounded value. The `max_iter=0`
case has the same trivial alpha check, and that one is expected.

**m2. The reach test checks how two fixtures were built, not which branches they reach.**
`tests/unit/test_riesz_streamed.py:498-504`

- `negative-weights` asserts only `weights < 0`.
- `zero-weights-zero-column` asserts only that the column and weights are zero.
- Neither proves the branch runs. My probe shows they do: `np.triu` runs 5 times at the default
  block, and the scale-1 path and inf losses are reached. Nothing committed pins it.

**Fix:** assert `_fit(zero).scales[5] == 1.0` and `np.isinf(_fit(zero).losses).any()`. For
negative weights, spy on `_moments.np.triu`, or on the non-`dsyrk` branch, and assert it ran. For
`max_iter=0`, assert `passes == 0`.

**m3. The per-row alpha bound checks numpy, not the library.**
`tests/unit/test_riesz_streamed.py:714-717`

- Both sides are computed in the test: `blocks.columns(index)`, which the bitwise block test
  already pins, times `rho`, against the whole-matrix product. No library code that computes a
  row's representer is under the bound.

**Fix:** compare the library's streamed per-row representer with the dense product under
`_row_bound`. That is `direct_module._evaluate(...)` on a `_members_case` fit at a small block,
or `DirectRepresenter.evaluate()`.

**m4. The module's serial runtime grew from 6 s to 58.6 s (61.7 s wall).** It is within budget:
the largest unit is 12.1 s against `unit_seconds = 1500`, and the tests are ungrouped. But the
module is now a visible share of the fast suite. The main costs:

- `test_each_mutation_of_a_member_moves_the_arms[_cell_weight]`, 12.1 s. The patched `training`
  unpacks every fold's Gram with the Python-loop `_unpack` on every call.
- The arms theorem-cv member-alone tests, 8.5 s × 2.
- `_cell_at_intervention`, 4.8 s.
- The `cell_at` test, 3.9 s.

**Fix (optional):**

- Run the member mutations and the `cell_at` test at a smaller `n`, for example 600.
- Run the member-alone test at one block size for the cv-theorem case.
- In `_cell_weight`, read `S_f[0,0]` from the packed vector: it is `g[0]`, because the packed
  upper triangle starts with entry (0,0). There is no need to unpack.

## Nit

- `tests/unit/_riesz_stream_fixtures.py:6` is 124 characters. The docstring was edited without
  rewrapping. E501 is waived under `tests/` and the formatter does not reflow docstrings.
- `_moments.py:358`: the assert comment could also cover the fixed-penalty case: one fold
  holding every row.

## Runtime

`test_riesz_streamed.py` serial: **58.6 s** under pytest (61.7 s wall, `time`), with 115 tests. The
largest single test is 12.1 s, well under `tests/ci-budget.json` `unit_seconds = 1500`.
