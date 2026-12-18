# Implementation review 2: X141 part 4 (X159-F5), `claude/x141-p4` at de08ca3b7b

Scope: the fix commit de08ca3b7b ("review 1") against impl-review-1.md, plus the corrected
`rows/X141/p4/evidence.md`. Nothing was edited or committed in the repo; mutants were run in a
`git archive` copy under `scratchpad/p4/mut`.

Verdict: **0 blockers, 0 majors, 0 minors, 3 nits.** Both minors are fixed, and each fix is
covered by a test that fails when the fix is reverted. The evidence now states the
rounding-level difference accurately. The fixes broke nothing.

## Review-1 findings, re-checked

| review 1 | status | verified how |
| --- | --- | --- |
| MAJOR 1: "bitwise" claim | fixed in evidence.md and in the de08ca3b7b message | text checked against review 1's numbers (see Evidence) |
| MINOR 1: LinAlgWarning before LinAlgError | fixed: `influence.py:5281-5287` | mutants below |
| MINOR 2: no scan test across the 4,096-row block | fixed: `test_exact_hot_paths.py:210-213, 302-304, 348-351` (blocks 1, 3, 7, 4096) | both review-1 mutants killed |
| NIT 1: influence block test skips corrections, 4 terms | not changed, but already covered elsewhere (see below) | mutant killed by an existing test |
| NIT 2: NaN wording | fixed: `tmle.py:11026-11028` says the values are finite | `effect_modification.py:590` and `msm.py:2324-2326` do refuse non-finite design and weights |
| NIT 3: tracemalloc nesting | fixed: `test_exact_hot_paths.py:386-387` skips under an outer session | read |
| NIT 4: `_INFLUENCE_BLOCK` placement | fixed: `influence.py:5172-5173`, above its user | read |

### MINOR 1 fix (singular Jacobian)

`lu_factor` now runs inside `warnings.catch_warnings()` with `LinAlgWarning` ignored. The
explicit `np.diag(lu[0])` check still raises `LinAlgError("Singular matrix")`. The new test
`test_a_singular_projection_jacobian_raises_without_a_warning`
(`test_exact_hot_paths.py:459-501`) zeroes `fit.jacobian` after a real `project()` and runs
the whole `estimate()` with every warning turned into an error. It asserts the `LinAlgError`
and that the patched `project` was called. Mutation checks:

- Remove the `catch_warnings` block: the test **fails**, because the LinAlgWarning is raised as
  an error.
- Remove the diagonal check (`if False:`): the test **fails**. So the error does come from
  this line, not from an earlier `np.linalg.solve`.

### MINOR 2 fix (block boundary)

The two random differential tests and the positions test now run at
`_PATTERN_BLOCK` = 1, 3, 7 and 4096. Review 1's two `_distinct_rows` mutants:

- `first.append(offset)`: **8 failed**.
- `label[offset] = code`: **6 failed**.

The optional `found == _cells_reference(...)` assertion was not added to the memory witness.
It is not needed now that the small-block tests cover the boundary.

### NIT 1 is covered by an existing test

I mutated the correction slicing in `influence.py:5294-5296` so that it reads the first rows
of the corrections instead of the block's rows. This is wrong only across blocks.
`test_exact_hot_paths.py`, `test_conditional_contrast.py` and `test_projection_refutations.py`
all pass with the mutant (187 passed). But
`tests/unit/test_drtmle_projection.py::TestTheCrossFittedLaw::test_the_stacked_fit_is_exact`
(n = 6,000, which crosses 4,096) **fails**: 964 of 6,000 mismatches against the exact law.
So the corrections branch at the block boundary is witnessed, and review 1's nit 1 was weaker
than it read. A blocked wide-basis check is still absent, but the solve is per-row-linear, and
the existing test witnesses the slicing.

## Nothing new broke

- `tests/unit/test_exact_hot_paths.py`: 51 passed in 4.7 s (41 before, plus 9 new block
  parametrizations and 1 singular test).
- `test_conditional_contrast.py`, `test_projection_refutations.py`, `test_curve_assessment.py`
  and `test_serialization.py`: 218 passed.
- `test_drtmle_projection.py` and `test_projection_compositions.py`: 96 passed.
- ruff check and format (3 files): clean. mypy on `influence.py` and `tmle.py`: clean.
- The test module keeps its tier, and the added time is under 1 s.

## Evidence text (`rows/X141/p4/evidence.md`)

Accurate where it matters:

- It no longer claims bitwise influence curves. It cites review 1's wide-basis row correctly:
  20 modifiers, 211 terms, n = 3,000, 412 of 1,477 numbers different, max relative 9.2e-15, and
  equal at 11 and 56 terms.
- It keeps "Every elementwise value is computed with the same operations in the same order".
  That is true of the scan, score blocks, closed form and submodel.
- "study moved: none" now rests on rounding tolerance, which is the right reason under the
  repo's float-version policy.
- The singular-Jacobian sentence (raises `LinAlgError`, with scipy's warning silenced) now
  matches the code.

## Nits

### NIT A: the heading "The fix (exact)" contradicts its own body (evidence.md, section heading)

The section now says the influence curves agree only to rounding. Drop "(exact)", or say
"(exact except the influence curves' solve, which agrees to rounding)".

### NIT B: the first commit still says "results are bitwise unchanged" (a9537287bf message)

de08ca3b7b corrects it, but a squash-merge or a reader of a9537287bf alone sees the false
claim. Make sure the PR body and any squash message carry the corrected wording. Rewriting the
pushed commit is optional.

### NIT C: `warnings.catch_warnings()` swaps process-wide state (`influence.py:5281`)

The repo itself notes that this is unsafe beside other threads (`sensitivity/marginal.py:1414`).
Under `joblib.parallel_config(backend="threading")` (`estimators/_memory.py:586`), a concurrent
fit's filter state could be clobbered. This is low impact, and there is precedent in
`_warnings.py:263`. A thread-safe alternative is `scipy.linalg.lapack.dgetrf`, which returns
`info > 0` on a zero pivot and emits no warning (checked: `dgetrf(np.zeros((3, 3)))` gives
`info = 1` under `simplefilter("error")`). Pair it with `lu_solve((lu, piv), ...)`.

Also minor: the evidence's "Reviews" line says "All fixed on the code branch". Nit 1 was
answered by existing coverage, not by a code change, and the line could say so.
