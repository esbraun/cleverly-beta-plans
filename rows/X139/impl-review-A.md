# X139 implementation review, PR A (A1-A7)

Reviewer: implementation review (Opus, medium effort), 2026-12-03. Branch
`claude/project-thread-fq426a` of cleverly-tmle, `git diff 628f4134..HEAD` (4 commits, d9776400 at
HEAD), against plan rev 2.2 and plan reviews 1-3. Checks run: `test_cox_blocks.py`,
`test_cox_entry.py` (92 passed), the nuisance, thread and BLAS tests in
`test_continuous_survival_{memory,blocks}.py` (28 passed), and the A6/A7 tests in
`test_continuous_longitudinal.py` (4 passed). I also ran scratch numerical checks against base
`cox.py` (copied out of `628f4134`), tracemalloc block counts, and nuisance-window ratios. The
scratch scripts are under the session scratchpad and are not committed.

**Verdict: READY AFTER FIXES.** The A1 algebra is right. The bitwise claims hold for q >= 2. The
threaded nuisance phase keeps the draw, result and error order, and the M1 remediation is in place
and works. Before the PR, three things need fixing: one major on the nuisance memory term and the
test that should pin it, a few minors, and one lint error that fails CI.

## Verified (no finding)

- **A1 identity.** `H_sorted[k] = sum_{start_e <= k} d_e/S0_e`, less the same sum read through
  `entry_start` in entry order. This gives the base risk sets `{entry < t <= time}`, with Breslow
  ties (searchsorted left). `info = Z^T diag(rH) Z - Zbar^T diag(d) Zbar` is built through `dsyrk`
  on the upper triangle and mirrored exactly. Against base `_loglik_parts`, the information agrees
  to 7e-14 to 1.1e-13 absolute (n 200), with and without NaN event times, and loglik and grad agree
  bitwise.
- **Empty risk sets.** `start` is at most the event row's position, so it is always below n. An
  `entry_start` of n is dropped by `bincount(...)[:n]`, and `_tail_rows` sums nothing for it. A
  time-0 event with entry 0 (empty set) and a NaN entry both give a NaN loglik and a NaN score in
  base and candidate alike, so the fit stops the same way.
- **Clamp of H.** The clamp is load-bearing. If `np.maximum` is removed, `sqrt` gives NaN on the
  "entry" and "calendar entry" cells, and `test_the_information_is_the_breslow_sum` fails. So it is
  witnessed implicitly. Finding 4 covers the one input where it changes a value.
- **Bitwise S1 for any block size.** The carry is folded into the block's last row, and `cumsum`
  is always sequential. `entry=None` and `entry=0` are bitwise equal in loglik, grad and
  information. I checked this directly: every `entry_start` is n, the subtractions are `x - 0`, and
  the clamp is a no-op.
- **Nuisance phase.**
  - Inner labels are drawn in fold order before any fit. The fits read no generator, because
    `_fit_propensity` takes `seed` and `select_hazard` clones.
  - Jobs are `(position, kind)` in the base order: causes, censoring, treatment. Results are
    consumed in that order, so records and `hazard_records` keep their order. Errors are raised in
    job order (`for_blocks`).
  - Package warnings go through a per-job recorder that is merged in job order.
  - `thread_limit()` wraps every job at every `n_jobs`, including the serial path. Overlapping
    limits are refcounted (`learners/_threads.py`).
  - User learners are cloned per fit (`_clone`, `clone(seed_unset(...))`), and `seed_unset` never
    mutates.
- **M1 remediation (rev 2.2).**
  - The engine imports `for_blocks` by name (`engine.py:52`), and the walk calls `_chunked`'s
    module global. `test_threads_change_no_bit_with_two_blas_threads` therefore watches the walk
    alone, and it passes.
  - The new witness `test_the_nuisance_fits_run_under_the_thread_limit_and_restore_it` reads BLAS
    inside each `select_hazard` under a caller setting of 2. It requires {1} inside and {2} after,
    and it checks that n_jobs 1 and 2 are bitwise equal. Removing `thread_limit()` makes the inside
    reading {2}, so the witness fails.
- **A6.** `maximum/minimum.reduceat` over the unit heads is equivalent to the loop, NaN included.
  NaN fails the comparison either way, as `ptp > 0` did. The error names the first column, then
  that column's first unit, in the loop's order. The new message prints `5`, where base printed
  `np.int64(5)`.
- **A7 formula.** It matches the allocations of `_continuation_input` and `ContinuationModel.stack`:
  - `Xr`: `cU d`
  - `x[rows]` and the column stack: `cUB (2d + 1 + B)`
  - the one-hot: `cUB B`
  - the int rows and columns: `2 cUB`
  - the output: `J c U B`

  The test bounds the traced peak within 1.5x at p 2 and p 50, and its mutation control applies at
  p 50.

## Findings

### 1. major: the nuisance term is not an upper bound of the nuisance window, and the test that should pin it was weakened

`_memory.py:357-372` (`nuisance_bytes`) and `tests/unit/test_continuous_survival_memory.py:342-367`.

The plan (A3) and the base test assert `peak <= predicted <= 1.25 * peak` on the whole nuisance
window. The new test asserts only `peak <= predicted` for the whole phase, plus `term <= 1.25 * peak`
for the term alone. Its own comment says the term should stand for the window ("the data and
records beside it exist before the window opens"), but no assertion says `peak <= term`. Measured
with the test's own `_measure`, N 2,000, one fold, `jobs=1`:

| library (hazard = censoring) | p | d | term / peak | whole prediction / peak |
| --- | --- | --- | --- | --- |
| `CoxHazard("treatment")` | 1 | 1 | **0.45** | 3.38 |
| `CoxHazard("main")` | 1 | 2 | **0.74** | 4.67 |
| `CoxHazard("interaction")` | 2 | 5 | **0.88** | 3.74 |
| `CoxHazard("interaction")` (test cell) | 8 | 17 | **0.95** | 2.26 |
| `CoxHazard("interaction")` (test cell) | 60 | 121 | 1.10 | 1.57 |

Three consequences:

- Only slack in the other summands rescues the bound. The term undercounts what the window
  allocates whenever the design is narrow.
- At p 8 the mutation control `term - _terms(measured)["nuisance"] < peak` (line 364) is vacuous,
  because `term < peak` already holds before anything is dropped.
- `docs/technical-reference/continuous-time-survival.md:686-690` says the nuisance prediction stays
  within 25% of its peak. That is now false on the whole phase.

The likely missing pieces: the per-row vectors are counted as `12 F8 n`, but the entry path holds
about 20 n-vectors at its peak. That is the sets (`order`, `entry_order`, `start`, `entry_start`,
`event_sum_rows`), `time`, `event`, `entry`, `risk`, `s0`, `jump`, the two `(high, low)` pairs and
`_prefix_rows`' five temporaries, then `H_high`, `H_low`, `H` and `root`. The treatment selection
may also be part of it.

Fix:
- Attribute the window's peak with a tracemalloc snapshot at the narrow cells.
- Count what is missing, next to the line that allocates it.
- Assert `peak <= term <= 1.25 * peak` at p 8 and p 60, plus one narrow cell (treatment or main,
  p 1-2).
- Either restore the whole-window tightness or amend the plan with the reason.
- Make the drop-a-term mutation non-vacuous at every cell.

### 2. minor: `_tail_rows` holds three blocks, not `COX_BLOCKS = 2`; m3 was not fully fixed

`cox.py:182-191` and `_memory.py:76-79`.

`carry = running[0].copy()` does not free the block. The names `product` and `running` stay bound
into the next iteration, so while the next block's product is built, the old product, the old
running sum and the new product all exist. Temporary elision reuses the gathered rows, so the
gather adds nothing. The `running[start[picked] - lo]` gather at line 190 is a further temporary of
up to one block.

Measured slope (n 40,000, q 40, `_BLOCK_BYTES` from 1 to 8 MiB): `_tail_rows` holds 2.94 blocks,
and `_loglik_parts` with entry holds 3.03 blocks. At production sizes that is 32 MiB more than the
guard counts, so the guard is not the upper bound it says it is. The existing tracemalloc test
(`test_cox_blocks.py:411`, bound `3*8*n*q + 4 MiB`) is too loose to see it.

Fix:
- After the cumsum, `del product`.
- `start` is sorted, so take `a, b = np.searchsorted(start, [lo, hi])` and write
  `np.take(running, start[a:b] - lo, axis=0, out=out[a:b])`.
- `del running` after the carry.
- Add a tracemalloc test at a small `_BLOCK_BYTES` that asserts the call's increment is at most
  `2 * 8 M q + COX_BLOCKS * block + O(n)`. The searchsorted change also removes the O(M) mask per
  block.

### 3. minor: the score is not bitwise across block sizes when q = 1, and the test cannot see it

`cox.py:262-268` (event sum) and `test_cox_blocks.py:229-245`.

NumPy reduces axis 0 of a C-ordered `(m, 1)` array pairwise, not row by row, so the docstring's
claim of "bit for bit, at any block size" fails for the treatment-only design. With a continuous,
standardised first column (n 3,000), one-row blocks give a score that differs from the one-block
score by 5.7e-14. The "treatment" cell of `test_the_information_is_the_breslow_sum` passes only
because its raw column is 0/1, and sums of 0/1 are exact. In production a second block appears
only past about 4M event rows, so the practical impact is nil, but the claim and the test are
wrong.

Fix:
- Compute the event sum for `q == 1` as one `Z[event_sum_rows, 0].sum()`, the same gather and
  reduction as base, or state the claim for q >= 2.
- Give the treatment cell a continuous, standardised first column so the test can see the
  difference.

### 4. minor: with `entry > time`, the clamp changes the information away from base, so it is no longer the derivative of the score

`cox.py:284`.

`CoxHazard.fit` does not check `entry <= time`. For a row with `entry_i > time_i`, base subtracts
the row from risk sets at `t_e` in `(time_i, entry_i]`, where it was never added. Base does this
consistently in S0, S1 and S2. The candidate's `H_i` is negative there in exact arithmetic, and the
clamp sets it to 0. On n 200 with one such row, loglik and grad equal base bitwise, but the
information differs by 2.3 absolute. Newton then uses a Hessian that is not the score's derivative.
The input is meaningless, but CLAUDE.md asks for an explicit refusal rather than a silent
different quantity.

Fix: raise `ValueError` in `fit` (and `select_hazard`) when any `entry > time`. This is input
validation, so it does not breach the plan's "no new refusal" line. State that in the plan. If you
do not want a refusal, clamp only `|H| <= 8 eps * high` and leave a larger negative value as it is.

### 5. minor: ruff E501 fails CI

`_memory.py:708`. The line is 123 characters, in the A7 commit d9776400.

Fix: rewrap the docstring paragraph and run `ruff check` and `ruff format` over the tree.

### 6. minor: the 4.0 pilot is not recorded

`rows/X139/evidence/` holds only `equivalence.py`. Plan 4.0 sets every tolerance at 100x the
largest pilot difference, and the tests use 1e-13, 1e-10, 1e-9, 1e-7 and "2x base". None of these
has its pilot numbers on record.

Fix: run the pilot, commit its output next to the script, and cite it in the tests' comments, or in
the PR body if that is the convention.

### 7. minor: plan 4.6 is only partly tested at the nuisance level

There is no test for these three items:

- a nuisance job's package warnings appearing once, in job order, at `n_jobs > 1`;
- `n_jobs = 3`;
- inner labels named explicitly.

The existing process-backend test does cover the nuisance jobs now. The new witness compares
n_jobs 1 and 2 only.

Fix: add one fit in which two nuisance jobs warn (the boundary Cox fixture as a cause and as the
censoring), and compare the warning list and the records at `n_jobs` 1 and 3.

### 8. minor (contract and docs): user learners now run concurrently in the nuisance phase

The `n_jobs` docstring states the caveat (`engine.py:516-528`). But
`docs/technical-reference/continuous-time-survival.md:642-643` still says that "a user learner is
called by one thread at a time" and that "the threads leave the BLAS thread settings alone". Both
statements are now false for nuisance fits at `n_jobs > 1`. A walk test (`_guard` and `_inside`)
pins the one-thread rule for the walk only.

Fix: decide now, rather than at the docs step, whether jobs whose learners are not shipped run
serially. That keeps the old contract at a small cost. The alternative is to accept the change and
list it for the docs step.

### 9. nit: the "ties" fixture moved for every test

`test_cox_blocks.py:67`: `np.round(time, 1) + 0.1` also changes `CASES["ties"]`. The base fixture,
which has three time-0 events, still passes against the reference with hazards within 4e-16. The
shift is only needed for the entry fixtures, where a time-0 event with entry 0 has an empty risk
set.

Fix: apply the shift in `_entry_sets` only, with that reason.

### 10. nit: docstrings and comments are stale

- `engine.py:939`: `_threads` says "The walk's threads". It now sets the nuisance jobs too.
- The DR15 test (`test_continuous_survival_blocks.py:673`) should say that it sees the walk alone
  because the engine binds `for_blocks` by name. Otherwise a refactor to `_chunked.for_blocks`
  will fail it with no explanation.

### 11. nit: the witness assumes a reported BLAS pool

`test_continuous_survival_blocks.py:1471`: where threadpoolctl reports no BLAS pool, `blas()` is
the empty set and the witness fails instead of skipping.

Fix: `pytest.skip` when `blas()` is empty before the fits.

### 12. nit: no fit-level calendar-entry assertion

Plan 4.2 lists hazards and score assertions on the calendar-entry witness, but only the information
is compared (n 2,000 span 100, and n 20,000 span 1,000 at extended precision).

Fix: add a hazards comparison at the reference tolerance on the n 2,000 cell, or record it in the
evidence.

## Docs that will go stale (for the docs step, not this review's verdict)

- `docs/technical-reference/continuous-time-survival.md`:
  - `:639-643`: threads, the one-thread rule for user learners, BLAS left alone;
  - `:686-690`: the nuisance phase "within 25%" on eight covariates;
  - `:741`: the `n_jobs` row ("the walk's threads").
- `docs/user-guide/settings.md:157-161`: the `n_jobs` row and the native-threads sentence.
- The `ContinuousLongitudinalTMLE` `n_jobs` and memory docstrings, and
  `docs/technical-reference/continuous-time-longitudinal.md:252` (what the guard counts).
- `docs/technical-reference/index.md` and `evidence.md`, if they cite the byte-identical Cox tests
  that this PR replaces with tests at rounding tolerance.
