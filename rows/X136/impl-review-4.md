# X136 implementation review 4 (Part B1, branch `x136-b1` @ `65457d01`, base main `00cf6a15`)

**Verdict: fix then ready.** The code is exact on every input I could build and needs no change.
The open items are test gaps (two mutations survive), one docstring overstatement, and the docs
waivers the PR body still owes.

Experiments are in `/tmp/x136b-review2` (`exp1.py`, `exp2.py`, `exp3.py`, `peak.py`,
`mutate.sh`). Each ran on main (the editable install) and on the branch (`PYTHONPATH`).

## Confirmed exact

- **Digest.** `exp1.py` ran 24 inputs: F, C, strided, big-endian (C and F), datetime (C and
  strided F), 12 MB multi-block F, 0-d float and 0-d bool, list, mixed tuple, int, str,
  `np.matrix`, object, complex, float16, structured (strided), pandas Series and nullable
  `Int64`, `(0, 3, 0)`, signed zeros with NaN and inf, and a multi-array call with `None`. The
  digests equal main's on all of them except `longdouble`. That one is not a regression: main's own
  digest of the same array changes from run to run (the 80-bit value's padding bytes are
  uninitialised), and no caller passes `longdouble`. The 21 callers in `src/` pass numeric arrays,
  object label arrays, int64 folds and policy values, and every one of those kinds is covered.
- **`check_covariates`.** NaN, ±inf, an all-NaN column, a column holding inf, NaN and -inf,
  1-D input, int input, signed-zero twins, and `drop_constant=False`: the message, the column list
  and the warnings are identical. Zero rows raise the same `ValueError` on both, earlier, at
  `reshape(-1, 1)`. `np.min` on NaN raises no `RuntimeWarning` under `-W error`. The result is
  F-ordered and unshared for C, F and strided caller arrays.
- **Construction.** `exp2.py` compared covariate bytes, names, flags, dropped columns, twins,
  encodings, `data_fingerprint` and warning text on 19 frames, and all of them were identical.
  The frames: name collision with a numeric NaN, a numbers-as-category column, a numbers-as-text
  object column, NaN and inf, kept -0.0 columns, only a categorical, only a boolean, only a
  constant categorical, nullable `Int64` with and without nulls, datetimes, a pandas category, an
  int twin, a categorical null, more than 50 levels beside a NaN, the empty randomized set,
  polars, and polars with nulls. `exp3.py`: the default-order matrix that `_encode_covariates`
  gives the other two callers has the same bytes, the C/F flags and `owndata` as main.
- **Ownership.** `w_matrix` is referenced only at `causal_data.py:749` and `:767`. Every frame
  column is copied into a fresh `np.empty` with `out[:, j] = ...`. `owned=True` is set only by
  `from_frame`, and `from_arrays` and the longitudinal callers keep the default. The kept array
  can therefore alias no user array, pandas buffer or frame.
- **Tooling.** `ruff check` and `ruff format --check` are clean. mypy reports only main's
  `RepeatFit.projection` error (PR #1083).
- **Mutations killed.** These mutations each fail at least one test: hashing F-order bytes;
  `.tobytes()` per block (caught by the copy bound, measured peak block + 402 B); deleting the
  constant column's write (caught by the NaN-poison test); dropping `owned` from the return
  condition; from_frame passing `"C"`; dropping `covariates_owned=True` (both caught by the
  construction peak).

## Plan review 5 findings

1 done. 2 done (bound in bytes). 3: the code is done but the caller test is missing (finding 2
below). 4 done (`_allocate_design`, explicit `0.0`). 5 done. 6 done. 7: the code is done but has
no witness (finding 1). 8: done in part (finding 3). 9 done. 10 is open until the PR body
(finding 6).

## Findings

1. **minor: the `max` half of the finiteness check has no witness.** A column that holds +inf
   and no NaN is caught only by `highest`. With the mutation
   `non_finite = ~np.isfinite(lowest)`, all 59 tests in the two touched modules pass, and so do
   the finite/inf/nan/missing-selected tests of `test_causal_data`, `test_causal_study`,
   `test_datasets`, `test_bootstrap_measurement_error` and `test_repeated_sizing`.
   `test_a_non_finite_covariate_is_refused_with_mains_message` uses only NaN and -inf, and both
   show in the minimum. CLAUDE.md asks for a witness for exactly this kind of component.
   **Fix:** add a column whose only non-finite entry is `+np.inf` (`matrix[5, 1] = np.inf`) and
   expect `['w0', 'w1', 'w2']`.

2. **minor: the C-order guarantee for the other two callers is tested only through the
   function's default.** The mutation
   `two_phase.py:898 _encode_covariates(frame, phase_one, order="F")` passes every new test.
   That is the layout hazard plan review 5 finding 3 raised, because `phase_one` goes to learners
   whole. **Fix:** assert `flags.c_contiguous` (and not `f_contiguous` when the width is above 1)
   on `MediationData.from_frame(...).mediators` and on the two-phase record's `phase_one`. A spy
   would also work: monkeypatch `mediation_data._encode_covariates` and
   `causal_data._encode_covariates`, which `two_phase` imports inside the function, and assert
   that `order` is absent or `"C"`.

3. **nit: two goldens pin only the in-place path.** The `>f8` golden (`a.astype(">f8")`) and the
   datetime golden (`reshape(-1, 2)`) are C-contiguous, so neither reaches `_update_c_order`'s
   block loop. Finding 8 asked for an F big-endian array and a strided datetime array. **Fix:**
   because the digest is of C-order bytes, `np.asfortranarray(a.astype(">f8"))` keeps the hex
   `a91058613d7d2a71` (checked on main). Add a strided datetime array:
   `np.asfortranarray(np.arange(40).astype("M8[s]").reshape(10, 4))[::2]` gives
   `e4da40af3ce719d4` on main.

4. **nit: the construction test checks less than the plan lists.** `test_the_covariates_are_mains`
   checks names, bytes, F order and the digest. It does not check dropped names, twins or
   encodings, and its only -0.0 column (`x2`) is dropped, so "signed zeros count" is not
   exercised. `exp2.py` shows the branch is correct here, so this is coverage only. **Fix:** in
   the degenerate case, assert `dropped_covariates == ("x2", "k", "dup")`,
   `duplicate_covariates == (("dup", "x1"),)` and the `c`/`b` encodings. Add a kept column with
   both signs of zero, for example `[-0.0, 0.0, 1.0, ...]`.

5. **nit: the docstring overstates the block bound.** The `fingerprint_array` docstring says
   "in blocks of rows of at most about `_DIGEST_BLOCK_BYTES`". With `step = max(1, ...)`, a row
   larger than the block is copied whole: a `(3, 3_000_000)` F array peaked at 24.0 MB
   (`peak.py`). This is not a regression (main copied 2 x 72 MB), and covariate rows are small.
   **Fix:** reword to "... of at most about `_DIGEST_BLOCK_BYTES`, or one row when a row is
   larger". Chunking along the last axis would also fix it, but nothing needs that.

6. **minor (handoff gate): the docs waivers.** `python -m tests.docs_impact --worktree` reports
   **FAIL**, with two pages MISSING: `docs/user-guide/data-design.md` (from `causal_data.py` and
   `validate.py`) and `docs/user-guide/results-assessment.md` (from `provenance.py`). Neither page
   needs an edit. data-design.md lines 40-41 and 266-268 describe dropping, which is unchanged.
   results-assessment.md lines 146-158 describe what the digests cover, and the values are
   unchanged. `run-time-and-memory.md` is not listed, so the waiver section 11.4 plans for it is
   not required (it does no harm). **Fix:** put both lines in the PR body:
   `Docs-waiver: docs/user-guide/data-design.md: covariate values, layout, drops and messages are unchanged; only the construction's transient copies go`
   `Docs-waiver: docs/user-guide/results-assessment.md: every digest is byte-identical to main's; only its copies go`
   Also put "Study moved: none" and the traced (not RSS) before/after peaks in the body.

7. **nit: categorical columns are read twice.** Pass 1 keeps `frame[name].to_numpy()` only for
   the levels' dtype, and pass 2 reads the column again. That is one extra object-array
   materialisation per categorical column. Memory is not affected, because only one column is
   alive at a time, so this is acceptable as is. If construction time on a categorical-heavy cell
   rises, the fix is to keep `values.dtype` in `pending` and read the column once in pass 2.

## Remediation (2026-12-07)

| finding | done |
| --- | --- |
| 1 | `+inf`-only column added to the non-finite refusal test |
| 2 | AST pin: only `from_frame` passes `order` to `_encode_covariates` |
| 3 | F big-endian golden; strided datetime golden `11896c02a69570bd` (computed on main) |
| 4 | Construction test checks drops, twins, encodings and a kept signed-zero column, with main's digests |
| 5 | Docstring states blocks of whole rows, at least one |
| 6 | Both waivers in the PR body; `docs_impact` PASS |
| 7 | Kept (time only) |
