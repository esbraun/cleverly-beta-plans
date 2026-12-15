# X136 plan review 5 (section 11, Part B1 rev 6; base main `6afcef0f`)

**Verdict: amend then implement.** Both fixes can be exact, and the measured causes hold up. As
written, though, B1.1 crashes on datetime arrays, one specified test cannot pass, and B1.2 changes
the layout that two other callers of `_encode_covariates` hand to learners.

Experiments are in `/tmp/x136b-review/e{1,2,3}.py` (numpy 2.5.4, pandas 3.1.1).

## Findings

1. **major: the memoryview path fails for `m`/`M` kinds.** The plan sends `dtype.kind in
   "biufcmM"` through `memoryview`. numpy exports no buffer for datetime or timedelta. e2.py gave
   `M8[D]`, `m8[s]` and pandas `datetime64[ns]`: `ValueError: cannot include dtype 'M' in a
   buffer`. Every other listed kind worked: f2, `>f8`, c16, longdouble, bool, u1, 0-d, and a pandas
   nullable Int64 converted by `asarray`. F arrays raise `BufferError`/`ValueError` (not
   C-contiguous), as the plan expects. `design_fingerprint` (`provenance.py:165-173`) sends every
   non-`OUS` array field of a container to `fingerprint_array`, so a datetime array there crashes
   the fit. The plan's own datetime test would also fail. **Amend:** hash
   `values.reshape(-1).view(np.uint8)` for a C-contiguous array, and `.view(np.uint8)` of each
   `np.ascontiguousarray` block. Start with `values = np.asarray(array)`, not `asanyarray`, so
   lists, tuples, scalars, `np.matrix` and memmaps behave as in `ascontiguousarray`. Keep the old
   path for 0-d, because `ascontiguousarray` turns a 0-d array into shape `(1,)` and that shape is
   in the digest. With these changes, e3.py's streamed digest equals the old one on all 11 cases at
   8 MB blocks and at 64-byte blocks: the F covariates, C, a strided view, a column, the transpose,
   a big-endian F array, a strided datetime array, `(4, 0)`, 0-d, a strided bool array, and an
   F memmap.

2. **major: the copy-bound test cannot pass as specified.** The plan requires the peak to stay
   under 0.1 of the array, on a 20,000 x 300 array (48 MB), with blocks of about 8 MB. One block
   alone is 0.167 of the array. e3.py measured a streamed peak of **0.175** (main: 2.00). An
   implementation that also calls `.tobytes()` on each block would reach about 0.33. **Amend:**
   make the block size a module constant and set the bound in bytes, for example
   `peak < 2 * block + 1 MB`. Or monkeypatch the constant to 256 KB and keep a ratio bound.

3. **major: B1.2 changes the layout seen by two other callers.** `_encode_covariates` is also
   called from `mediation_data.py:130` and `two_phase.py:898`. Both get `np.hstack`'s C-ordered
   matrix today, with no `check_covariates` after it. An F buffer changes the layout of
   `MediationData.mediators` and `TwoPhaseRecord.phase_one`. `phase_one` goes to the learners
   whole (`two_phase.py:1344-1349`, `predict_designs={"g": record.phase_one}`). Layout changes
   rounding: in e1.py, `LinearRegression` coefficients on F and C copies of the same matrix differ
   by 2.1e-16, and `X @ w` is not bitwise equal. `ep.py:1170` records the same hazard. So "no study
   moves" is not established for two-phase studies. Mediators are always restacked by
   `column_stack` (`_mediation_nuisance.py:254-300`), so they are probably safe, but the plan does
   not show it. **Amend:** add `_encode_covariates(..., order="C")` and pass `order="F"` only from
   `CausalData.from_frame` (`causal_data.py:749`). The other two callers then keep main's bytes and
   layout. Add a test that each caller's matrix keeps main's contiguity flags.

4. **major: unwritten buffer cells vanish at the truth.** `np.empty` leaves a cell holding
   whatever was in memory, and large allocations come from zeroed pages. A missed write of the
   single-level categorical's zero column (`causal_data.py:3191-3195`), or of an indicator's
   zeros, would therefore still pass every value test. This is the case CLAUDE.md describes: a
   term that vanishes at the truth needs a witness. **Amend:** allocate through a small module
   helper, for example `_covariate_buffer(n, width)`. Add a test that monkeypatches the helper to
   return `np.full(..., np.nan, order="F")` and builds a frame with numeric, boolean, multi-level
   and single-level categorical columns. Any unwritten cell then raises the non-finite
   `DataError`. Write the constant column explicitly (`buf[:, j] = 0.0`).

5. **minor: on a categorical-heavy cell, the gain depends on allocation order.** The measured
   cell has 355 encoded columns from 100 covariates, so indicators are most of the design. If the
   implementation builds the indicator blocks first and then allocates, the hstack moment largely
   survives. Main has two 2-design moments: `hstack` with its inputs, then `w_matrix` with
   `matrix[:, keep]`. Section 11.1 names only the second. **Amend:** spell out two passes. Pass 1
   reads the schema and levels and raises the >50-level and mixed-type refusals in column order,
   then runs the collision check on the names, so the errors come in the same order as on main.
   Pass 2 allocates once and writes each block, for example
   `np.equal(codes[:, None], np.arange(1, k), out=buf[:, a:b])`. The "no usable covariate
   columns" error must still come before `check_covariates`' X63 refusal when the width is 0.

6. **minor: the `owned=True` route needs a precise statement.** `check_covariates` is called
   inside `_build` (`causal_data.py:1018`), which both `from_frame` (758) and `from_arrays` (885)
   use. **Amend:** add a `_build(..., covariates_owned: bool = False)` keyword that only
   `from_frame` sets. The longitudinal callers (`longitudinal/data.py:1992, 2071`) keep the
   default. The no-aliasing test already exists:
   `test_duplicate_covariate_digests.py::test_stored_covariates_do_not_follow_the_callers_array`
   covers `from_arrays`. Extend it with an F-ordered float input and a direct `check_covariates`
   call instead of duplicating it. Aliasing a pandas buffer is not a risk: `column_array` may
   return a view, but it is only copied into the buffer. Main's result is a non-owning transposed
   view and the new one owns its data. Pickle bytes are identical (checked).

7. **minor: the expected construction peak is about 1.13, not 1.05. A free fold-in gets
   1.00.** `~np.isfinite(matrix)` (`validate.py:676`) allocates an n x p bool, 0.125 design.
   e3.py: main 2.00, plan 1.13, and 1.00 when the non-finite columns come from the column
   `min`/`max` that the constant check already computes. A column has a NaN or inf exactly when
   its min or max is not finite, since `min`/`max` propagate NaN, so the list of bad columns and
   the message are unchanged. **Amend:** fold that in, or correct the expected figure. The 1.3
   test bound holds either way. `MediationData.from_frame`'s `np.isfinite(encoded)`
   (`mediation_data.py:131`) is the same transient.

8. **minor: the digest witness should be a literal.** A reference copy kept in the test is
   edited alongside the code, and the Fortran-order "mutation" only shows the reference differs
   from itself. No existing golden pins a digest over F covariates. The goldens in
   `_longitudinal_repeats_golden.py` and `_adaptive_iptw_repeats_golden.py` pin only fold digests
   (contiguous int64, the new memoryview path). **Amend:** hard-code hex digests computed on main
   for a small F float array, a strided view, a big-endian array, a strided datetime array and a
   multi-block F array, with the block constant patched small.

9. **nit: the section 11.1 text undercounts the fingerprint calls.** Each `provenance.record`
   hashes the covariates twice, through `data_fingerprint` (494) and `design_fingerprint` (498).
   They run one after the other, so the peak is as measured. Further callers gain too:
   `study.py:7344` and `_simulated_confounding_fixed.py:119,125,134`. Say so, and put the
   C-order-bytes invariant in both docstrings.

10. **nit: provenance and docs.** No `provenance-revisions.md` row is needed, because only the
    container and R-runner hashes are gated and B1 touches only `src/` Python. The new test module
    goes in the `every` tier by default, because it is unlisted in `tests/tiers.py` and imports no
    study code. `docs/user-guide/run-time-and-memory.md` states no per-fit peak (lines 133-146,
    182-183), so expect a waiver with that reason rather than an edit. tracemalloc does not see
    native learner allocations, so give the PR body's "0.95 designs" as traced numpy memory, not
    RSS.

## Confirmed exact

- A boolean column selection gives an F result for both C and F inputs, with or without a drop
  (e1.py). An F buffer filled column by column, followed by the `owned` return, therefore gives
  main's bytes, -0.0 included, and main's F layout on the point path. e3.py: `tobytes` equal,
  `f_contiguous` on both.
- The randomized intercept is one zero column that is never dropped, so it takes the `owned`
  path. An `(n, 1)` array is both C- and F-contiguous, as on main.
