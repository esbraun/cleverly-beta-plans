REVISE

# X143 part 2 implementation review 1 (branch `claude/x143-part2`, HEAD `41886e5d`, against `c2677cb7`)

Scope: `git diff c2677cb7 -- src tests` at commit `41886e5d`. While this review ran, uncommitted edits
appeared in the worktree (`src/cleverly/sensitivity/balance_time.py`, `tests/unit/test_balance_time_scale.py`:
a `_Pending` state and a `blockwise` zero-total rule in `_group_moments`). They look aimed at finding 1.
This review covers the committed HEAD only. It ran mutations and scratch checks on a `git archive HEAD`
copy in `scratchpad/impl-review1/`.

## Findings

### 1. major: `_cells` raises `ZeroDivisionError` where `c2677cb7` returned (zero data weights)

`_group_moments` reduces every block with `_block_moments` before it knows whether any covariate pair
will be read. `_block_moments` runs `float(np.sum(weights**2)) / total` as a Python division, so a group
(or reference) whose data weights sum to zero raises at the first block. The old loop called `_moments`
only for a covariate with finite rows on both sides (`if not first.any() or not rest.any(): continue`).
So when no covariate is read for that pair, the old code skipped the division and returned.
`check_weights` allows zero weights, so this is reachable from the API.

Evidence: `scratchpad/impl-review1/zero_total.py`. Stratum 0 of the widest panel exposure gets zero
base weight on one group, and every covariate is NaN on that stratum's reference rows:

```
frozen returns 18
HEAD raises ZeroDivisionError float division by zero
```

The same thing happens when a covariate is NaN on every row of a zero-weight group, which is the
existing `group_nan` witness plus zero weights. The plan allows exactly one behaviour change, and this
is a new one in the opposite direction.

Wanted: reduce a group blockwise only when its plain and weighted totals are nonzero. Otherwise send
each column that a pair actually reads to `_moments`, the old per-column path that raises exactly
where the old code raised. Add a witness for both shapes above (no covariate read, and a group
all-NaN) to the oracle. The frozen copy must return, and the new rows must be bitwise equal. Also
keep a witness where the old code itself raised, and check that the new code raises too. The
uncommitted `_Pending`/`blockwise` change seems to go this way; it needs its own review once
committed.

### 2. minor: the `np.errstate(invalid="ignore", over="ignore")` in `_group_moments` hides warnings the old code raised

The errstate wraps the whole block reduction, so it also covers columns whose results are kept.
A finite covariate whose squared deviations overflow emitted `RuntimeWarning: overflow encountered in
square` from `_weighted_moments` at `c2677cb7`. At HEAD the warning is silent and the values are the same.

Evidence: `scratchpad/impl-review1/warn.py`, with column 0 scaled by 1e160:
`frozen 36 ['overflow encountered in square']`, `new 36 []`, and the rows are bitwise equal.
`over="ignore"` is never needed for a discarded column. `inf * w`, `inf**2` and NaN arithmetic do not
raise the overflow flag. Only `inf - inf` (invalid) does, which is what the comment describes.

Wanted: do not let discarded columns into the warning scope. Either zero the non-finite columns of
the block before `_block_moments` (they are discarded and recomputed by `_moments` from the
un-neutralized values), and then drop the errstate entirely. Or reduce only the finite columns.
At minimum, drop `over="ignore"` and apply `invalid="ignore"` only when `finite` is not all True. Add a
test that an overflowing finite covariate still warns, in the same way as the frozen copy.

### 3. minor: the null-form branches that point-treatment `covariate_balance` uses are not in the oracle

`null_form` is shared with point `covariate_balance` (`compute_bands` → `null_form`, through
`_chunked_block_total` for every block of two or more columns). The oracle's layers only have the
longitudinal contrast shape `Contrast(code, (ref,), None, (code, ref))`. It also always has strictly
positive laws, because they come from `expit` and softmax. So:

- the `not positive[arm]` branch (`np.where(weight > 0, ...)`) of `_chunked_block_total` never runs.
  The mutation that replaces it with `raise RuntimeError` passes all 106 tests (`nonpos_raise`), and so
  does forcing `positive` to all True (`no_positive`);
- ATT/ATC (`focal` set, arms outside `spread`) and multi-arm `rest` ("vs the rest") never reach
  `_influence_rows`.

I checked these directly (`scratchpad/impl-review1/point_nf.py`). The check covers 120 random point-style
layouts (K = 2 to 4; ATE vs the rest, ATT, ATC; exact zeros in the score; C- and F-ordered matrices;
with and without clusters), at block widths 1, 3 and all, and chunks 200, 77 and 2^15. Of 1,080
comparisons against the frozen `null_form`, none differed. So the point path does not move today:
its empty-arm case cannot reach `null_form`, because `balance.py`'s per-arm `_weighted_moments`
already raises on a zero-total arm, and weights are finite and non-negative, so the new guard is
exactly "total == 0". The bitwise claim for point `covariate_balance` rests on that scratch check,
though, not on a committed test.

Wanted: add an oracle test on synthetic `bb.layout(...)` layouts that compares `bb.null_form` with
`frozen_bb.null_form` bitwise for ATE vs the rest, ATT and ATC. Include rows with a zero score in one
arm and a constant column (spread 0, so `at` is non-finite where the weight is zero). Run it with and
without clusters, at the shrunken chunk and block sizes. A point-treatment `covariate_balance` call on
a clustered fit compared against the frozen `compute_bands` would also do.

### 4. minor: two guards of the column-run code are not pinned by any test

Mutations on the HEAD copy that survive all 106 tests:

- `ptp_partial`: `ExposureColumns.complete` computed from the first half of the rows only. Every
  witness's non-finite values fall in the first half of the rows (NaN at 30% of one group, a whole
  group, and `inf` on the first rows of group 0). `test_a_gather_holds_the_columns` compares
  `complete` on the same witnesses, so it passes too.
- `nostride`: `_column_of` without the `column.strides[0] != view.strides[0]` check. A contiguous
  slice of `n` elements of a C-ordered `(n, k)` owner (`owner.ravel()[j:j + n]`) then has the shape and
  the address of column `j` and is taken for it. The code as written is correct: a match on length,
  stride and address means the same memory, and I found no misidentification, including views of
  views, negative strides, non-float64 and overlapping strides. But only the row-offset rejection is
  tested.

Wanted: a witness with one NaN on the data's last row, in a stratum that is compared, and in
`test_runs_of_a_matrix_are_copied_as_one_view` assertions that `_column_of` rejects
`owner.ravel()[j:j + n]` and `owner[::-1, j]`.

### 5. minor: `test_layers_hold_no_matrix_and_gather_it_once` checks a bound of 2x with a stale reason

`assert len(built) <= 2 * len(exposures)`, with the comment "One matrix per exposure to build its
layers, one to gather their layouts". `_sources` no longer builds a matrix (it reads
`ExposureColumns`), so the only builder is `_source_matrix`, once per exposure with a banded stratum.
As written, the check would pass a regression that builds the matrix twice per exposure.

Wanted: assert `len(built) == len(set(built))` and that it equals the number of sources with an
eligible layer (or at least `<= len(exposures)`), and fix the comment.

### 6. nit: dead or awkward code and time-relative wording

- `_Source.origin: _Exposure | None = None` is never None in `src` (the one constructor passes the
  exposure), so the `None` branch of `_source_matrix` is dead. Make the field required.
- `_sources`: `complete = columns.complete if read.size else None` followed by
  `assert complete is not None` in the loop. `columns.complete` is cheap and well-defined when `read`
  is empty. Take it unconditionally, or `continue` early when `read.size == 0`.
- The run-detection loop is duplicated in `exposure_matrix` and `ExposureColumns.__init__`.
  `exposure_matrix` could take the runs from an `ExposureColumns`.
- `ExposureColumns.fortran` uses `np.take(..., mode="clip")`, which would silently clamp a bad index.
  It is there because `mode="raise"` buffers `out`. Say so in a comment, since the indices come from
  `flatnonzero` and are always in range.
- "today's column stack" (`_Layer.layout` docstring) refers to code that this change deletes. Describe
  the result itself, for example "the C-ordered stack of the layer's columns on its rows". The new code's
  `# ... today's pass ...` comment in the uncommitted edit has the same problem.
- The new guard in `null_form`, `np.any((treatment == arm) & (lay.base > 0))`, equals the old crash
  condition (the arm's weight total is 0.0) only because `check_weights` makes weights finite and
  non-negative. A one-line comment should say so, or the guard should test the total itself.
- Docs, outside this diff's scope: `docs/technical-reference/validation-methods.md` lists the
  balance-over-time test modules (line 315) and does not name `test_balance_time_scale.py`.
  `tests.docs_impact` should catch it at handoff.

## Verified (no finding)

- **Frozen copies.** All three copies differ from `git show c2677cb7:src/cleverly/sensitivity/<file>`
  only in the 7-line header (`ruff: noqa`, `mypy: ignore-errors`, `fmt: off`, provenance) and in
  relative imports rewritten to absolute ones. The three modules import one another; everything else
  comes from `cleverly`. Note that the frozen `balance_time` still reads the live
  `cleverly.sensitivity.balance._weighted_moments`, and that is correct, because this change does not
  touch it.
- **Reduction order.** `_continue_sum` equals `np.sum(axis=0)` bitwise, and `_block_moments` on an
  F-ordered block equals `_weighted_moments` per column bitwise. Checked for n in {1, 2, 63, 64, 65,
  8191 to 8193, 100,000, 250,001} and widths {2, 3, 7, 16, 64, 300}, numpy 2.5.4
  (`scratchpad/impl-review1/large.py`), with no differences. `_influence_rows` follows
  `_influence_at` operation by operation: products swap operands only, and the associations are the
  same. The clustered `np.add.at` per chunk keeps row order.
- **Stratum and group order.** A stable sort of ascending `read` by stratum gives ascending strata, each
  in ascending row order. Radix (int16) and timsort are both stable, so the permutation is the same.
  An unstable-sort mutation fails 74 tests. Group, reference and `both` index arrays are in mask
  order, and `n_units` and person-time come from the same rows in the same order. The
  `key = b""` and no-`.copy()` mutations are caught.
- **Layouts.** Full-width layouts are `np.take(M, chosen, axis=0)` (C order), and partial ones go
  through `ascontiguousarray`. So GEMV inputs are fresh C arrays, as the old `column_stack` was.
  `owned=True` centres in place with the same subtraction.
- **Point `covariate_balance`.** It changes only through `null_form` and the `_moments` temporary,
  and stays bitwise equal on 1,080 point-style comparisons (finding 3).
- **The crash fix.** It is minimal: it fires exactly when the old `square / total` divided by zero
  (an arm in `spread` with a zero total). Group and rest totals were numpy divisions, NaN not raise,
  and they stay that way. A mutation that guards only `contrast.group` is caught.
- **Checks.** `pytest` on `test_balance_time_scale.py` and `test_balance_time_bands.py` passes (106),
  and so do `test_balance_over_time`, `test_balance_redraw_pass`, `test_covariate_balance_bands`,
  `test_plotting_balance_time`, `test_longitudinal_mixed_node`, `test_assessment_cache_budget`
  (324), `test_test_tiers` and `test_study_provenance` (226). `ruff check`, `ruff format --check` and
  mypy on the three modules and the new test are clean.

## Remediation

Code: cleverly-tmle `claude/x143-part2` at `4ff088ff` (with `1b3b9b77`, which answered plan review 5).

| # | finding | change |
| --- | --- | --- |
| 1 | zero weight total raises in `_cells` | A column with missing values, and every column when a group's weight total is zero, waits (`_Pending`) until its pair is read, as the per-column pass did. `test_zero_data_weights_read_as_before` covers a zero-weight finite subset and a zero-total group (both copies raise). |
| 2 | `over` silenced | `np.errstate(invalid="ignore")` only. |
| 3 | point `null_form` paths untested | `test_point_style_null_forms_are_the_frozen_ones` (binary, multi-arm rest, ATT/ATC focal, zero scores, C and F, clustered, widths 1, 3, 40); the witnesses' laws carry zero scores, so the `np.where` branch runs on 9 of 34 layers. |
| 4 | unpinned guards | A missing value on the last read row pins the finite flags; a diagonal view that only the stride check rejects pins `_column_of`. |
| 5 | loose matrix-build bound | Each exposure's matrix is copied at most once (`len(built) == len(set(built))`), comment fixed. |
| 6 | nits | `_Source.origin` required and the dead branch gone; `_column_runs` shared; comments on `mode="clip"` and on the empty-arm guard's condition; docstring wording; `validation-methods.md` lists the new module. The `complete ... else None` pattern stays: `_sources` reads it only inside the strata loop, which is empty when no row is read. |
