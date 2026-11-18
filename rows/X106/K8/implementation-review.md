# X106 part K8 implementation review

Reviewer: independent implementation reviewer (Opus subagent), 2026-11-18.
Code: `claude/x106-part-k8` at `ea6aaa2e` against main `b2cc2573`. Plan: comparison-plan rev 3.

## Verdict: MERGE AFTER FIXES

The float claim holds. Every fitted float matches the baseline byte for byte, for both
components and for every block size I tried. One part of the plan's warning claim, "NumPy
RuntimeWarnings can only become fewer", is false once the information is built in more than one
block. The fixtures never use more than one block in a fit, so the tests do not catch this. The
fix changes the claim and adds tests. It changes no source.

## What I checked

- **Isolation.** I ran everything with `PYTHONPATH=<worktree>/src` and confirmed that
  `cleverly.__file__` came from each worktree. Every command ran on cores 2 and 3.
- **Targeted tests.** `tests/unit/test_cox_blocks.py` and `tests/unit/test_continuous_survival.py`
  pass: 64 tests in 45 s. The new file takes 1.9 s.
- **ruff.** `ruff check` and `ruff format --check` are clean on the three changed files.
- **mypy.** The project-configured `mypy` run is clean on both trees (253 files).
- **Fit comparison across processes.** This compares the real baseline tree with the
  candidate, not the in-test reference. The script is at
  `scratchpad/review-k8/dump.py`. It ran 36 fits: 6 seeds × 6 shapes, covering main and
  interaction terms, treatment-only, ties (times rounded to whole units), penalty 0.5, Cauchy
  covariates (rejected halving trials), NaN times (seed 3), a duplicated column (singular,
  lstsq, seed 4) and separated boundary fits (seed 5). It also ran one `select_hazard` call over
  `default_library()` with 4 folds.
  - Recorded per fit: `coef_`, `intercept_shift_`, `baseline_jumps_`, `baseline_times_`,
    `converged_`, `cumulative_hazard` on a grid, and `partial_log_likelihood`.
  - Block settings: the production `_BLOCK_BYTES`, plus `_BLOCK_BYTES` forced so that b = 1, 2
    and 3.
  - Result: 0 differences in 37 × 4 comparisons. The package warnings are identical in every
    run.
- **Arithmetic.**
  - `_loglik_terms` keeps the baseline's expressions in the same order.
  - `_tail` is unchanged. `np.cumsum` along axis 0 is a strictly sequential accumulate for each
    element, so splitting the trailing axes cannot reorder it.
  - The products `(rs*z_j)*z_l` and the axis-0 information sum are elementwise the same.
  - `info` is float64 and C-contiguous, as before, so `cho_factor` and `lstsq` see identical
    bytes.
- **Row coverage.** `range(0, q, block)` with `slice(first, min(q, first+block))` partitions
  `0..q-1` exactly. The NaN fill would expose a row that no block wrote. q = 0 cannot occur
  (`_design` needs at least one column), and n = 0 never reaches the loop.
- **Mirroring mutation.** The reference information on the block-test fixture has 64 entries
  where it differs from its transpose. A mutation that fills one triangle and mirrors it would
  therefore fail `test_no_block_size_changes_a_byte`. (At β = 0 the fit fixtures are exactly
  symmetric, so only the block test guards this.)
- **Mutation controls.** Each one would catch the failure it names:
  - A trial that still calls `_loglik_parts` fails `calls["loglik"] >= 1`.
  - A `_loglik` that routes through `cox._loglik_parts` fails `parts <= loglik + 1`.
  - An information initialised with `np.zeros` or `np.empty` fails the NaN test.
  - A trial likelihood one unit low moves the fit.
  - A block size that ignores `_BLOCK_BYTES` breaks the tracemalloc guard.

## Findings

### 1. major: RuntimeWarnings can increase once the information spans more than one block

**Where:**
- `src/cleverly/survival/cox.py:136-142`
- `tests/unit/test_cox_blocks.py:157-161`
- plan, Components paragraph

**Failure scenario.** At a monotone-likelihood boundary, `s2 / s0` divides 0 by 0 inside every
block, so each block emits its own `invalid value encountered in divide`. Under
`warnings.simplefilter("always")`, a seed-5 boundary fit (n = 1,500, interaction, q = 17) gives
these counts:

| arm | RuntimeWarnings |
| --- | ---: |
| baseline | 6 |
| candidate, production block (one block) | 4 |
| candidate, b = 3 | 10 |
| candidate, b = 2 | 13 |
| candidate, b = 1 | 22 |

The main-terms boundary case gives 6 against 8 at b = 1. The set of distinct messages stays the
same.

**Does it happen with production settings?** Yes, when 8nq² > 32 MiB. For example, at 100k rows
with q = 39 the block is b = 10, which makes 4 blocks. A case I ran at n = 20k, q = 17
(2 blocks) happened to drop from 7 to 6, because the trials it no longer runs outweighed the
extra block. That outcome is not guaranteed.

**Why the tests miss it.** Every fit in the suite runs with a single block. The suite compares
sets with `set(...) <= set(...)`, which ignores counts. The strict "fewer" assertion would itself
fail if the boundary fixture used b = 1.

**Impact.** No floats change and no package warnings change. Python's default filter shows each
location once. Even so, the claim as written is false.

**Fix.**
1. Restate the claim in the plan and in the test comment: "NumPy RuntimeWarnings keep the same
   set of (category, message); their count can fall (trials) or rise by one per extra
   information block."
2. Parametrize `test_the_fit_is_byte_identical_to_the_one_array_construction` over a forced
   `_BLOCK_BYTES` with b = 1 as well as the default.
3. Keep the strict-fewer witness only for the default block.

Suppressing warnings inside the loop is not a good alternative, because it would hide the one
signal the warning gives.

### 2. minor: no fit-level byte test runs with more than one block

**Where:** `tests/unit/test_cox_blocks.py:126-161`, plus `test_a_continuous_survival_fit_is_unchanged`
and `test_the_hazard_selection_is_unchanged`.

**Failure scenario.** Every fixture has 8nq² far below 32 MiB, so each Newton step runs one
block. More than one block is exercised only in the single-call `test_no_block_size_changes_a_byte`
(one shape and one β). A defect that appears only along a multi-block Newton path would pass the
suite. Examples are state carried between blocks, or an interaction with the penalty, NaN-time
or lstsq paths.

**Fix.** Add the b = 1 parametrization from finding 1, so that all nine cases (ties, penalty, NaN
times, singular/lstsq, boundary, halving) run with more than one block. My cross-process run
shows that they pass.

### 3. nit: the block floor exceeds the budget

**Where:** `cox.py:96-98`, the `_BLOCK_BYTES` comment.

The comment says that each block array is "about this size". When 8nq > 32 MiB (for example
n = 1m with q ≥ 5), b falls to 1 and each array is 8nq bytes, above the budget. The plan already
models this case (about 4.5 × 8nq). The source comment should say "at most this size, or one
row (8 n q bytes) if that is larger".

### 4. nit: the test docstring overstates its independence

**Where:** `tests/unit/test_cox_blocks.py:1-5`.

The docstring says the reference "does not depend on the code under test". It does import the
production `_tail` and `_risk_sets`. Both are unchanged in this diff, and the cross-process run
above covers that gap. Reword it to "does not depend on the functions under test".

### 5. nit: the unset-row mutation removes every block on its fixture

**Where:** `tests/unit/test_cox_blocks.py:257-277`.

With the production block size, q - block is negative, so the mutated loop writes no rows at all.
The test still pins the NaN fill, which is its purpose. The words "stops one block early" only
describe a fixture with more than one block. Either set `_BLOCK_BYTES` so that b = 3 there, or
reword the comment.

### 6. nit: mypy flags the new test file

**Where:** `tests/unit/test_cox_blocks.py:254, 274`.

mypy run on that file directly reports `arg-type` errors. numpy's stubs type
`default_rng().normal(size=...)` as `float`. `tests/` is outside mypy's `files`, so nothing gates
this. `np.asarray(..., dtype=float)` would silence it.

## Not findings

- **`partial_log_likelihood` and `select_hazard`.** Losses, the choice and the name are
  byte-identical (cross-process run, and the test at `:373`).
- **Memory.** The plan's model of about 4.5 block budgets plus about four 8nq arrays matches the
  code (`_tail`'s cumsum, concatenate and gather, then about three `(M, b, q)` temporaries). The
  tracemalloc guard is deterministic, though at its 1 MiB setting b = 1.
- **Study provenance.** Python module hashes are not gated. No registered study can move, since
  the fit is bitwise.
- **Docstrings.** Only private helpers changed, and their one-line docstrings are fine.

## Response (implementer)

Fixed in `claude/x106-part-k8` `e6ada608` (test and comment only; no executable source change):
1. The warning claim is restated: package warnings identical; NumPy RuntimeWarnings drawn from the
   same messages, count not fixed (fewer with one block, possibly more with many). The fit witness
   now also runs with one-row blocks; the strict count drop is asserted for production blocks only.
2. Same change: all nine fit cases run through one-row blocks (73 Cox tests pass).
3. The `_BLOCK_BYTES` comment states the one-row floor.
4. The test docstring names the shared `_risk_sets` and `_tail` helpers.
5. The early-stop mutation now runs with three-row blocks and asserts the first rows are written.
6. `beta` is wrapped in `np.asarray`; the arg-type errors are gone.
