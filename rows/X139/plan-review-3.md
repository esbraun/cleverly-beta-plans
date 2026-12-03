# X139 plan review 3 (rev 2.1, narrow repeat)

Reviewer: narrow repeat plan review (Opus, medium effort), 2026-12-03. Scope: the rev 2 findings
N1-N9 (`plan-review-2.md`) and what rev 2.1 changed for them. Draft checked against the plan:
cleverly-tmle `claude/project-thread-fq426a` working tree, diffed against `628f4134` (`cox.py`,
`engine.py`, `_memory.py`). The unchanged parts of the plan were not re-reviewed.

**Verdict: IMPLEMENT AFTER FIXES.** N1-N6 and N8 are fixed, and the draft matches the plan on
N1, N5 and N6. The N7 fix, which applies `thread_limit()` at every `n_jobs`, adds one new major
(M1): the plan says the two-BLAS-threads test "keeps holding", but on the draft that test fails.
Fixing M1 means changing the plan text and one test. No redesign is needed.

## Status of the rev 2 findings

| # | status | note |
| --- | --- | --- |
| N1 per-job vs shared copies | resolved | A4 and A5 now agree: one job per fold and model, and each job holds its own `X[train]`. The draft matches. Its jobs are `(position, kind)` for each kind in causes, censoring and treatment. Each job builds `X[train]` itself, and the guard counts `min(n_jobs, folds (J + 2))` jobs, each with `COX_ROWS = 2 F8 n (p + 1)`. A fit with one fold still runs in parallel. Wording nit: A4 (3) says `map_parallel(..., require="sharedmem")` "exactly as `run_walk`", but the draft calls `_chunked.for_blocks`. That gives the same semantics (a copied context, a recorder per block, errors raised in block order), so name `for_blocks` in A4. |
| N2 5.1 rule | resolved, with a minor point | The rule is binary and has the SE term. The power figure is right: `1 - 0.85^20 = 0.96`. Two loose ends remain (m1 below). |
| N3 entry cap | resolved, with a nit | The cap is lifted for entry fixtures, the check is against an extended-precision reference, and a plain-`cumsum` mutation is added. The plan still lacks three things: the `+1e-15` floor, the span the mutation must fail at (10,000), and the platform where `np.longdouble` is plain double (skip there, or use a `Fraction` reference). |
| N4 vectorised sum, `entry=0` | resolved | The draft's `_prefix_rows` is the vectorised TwoSum. With `entry=0`, every `entry_start` is `n`, and `bincount(...)[:n]` drops all of them. The entry terms are then exactly 0, the `S1` entry tail is all zeros, and `H` equals `high + low` bitwise. |
| N5 blocked `linear_predictor` | resolved | Only `partial_log_likelihood` uses `_standardized_eta`. `linear_predictor` and `hazard_factors` are not changed in the draft. `np.asarray(X, float)` runs before any row slice. Nit: the comment on `COX_BLOCKS` in `_memory.py` still says "the blocked linear predictor". |
| N6 in-place standardisation | resolved | The draft branches on `self.terms != "interaction"`. `test_the_fit_leaves_the_caller_s_array_alone` is parametrised over all three `terms`. |
| N7 BLAS threads | partly | `thread_limit()` now wraps every job at every `n_jobs`, which matches the draft, and K5 is relabelled. But the claim that the existing tests "keep holding" is false for one test (M1). The change also moves the baseline that K3 and 5.1 compare against (m2). |
| N8 gradient, entry array | resolved | `grad` reads the whole `Zbar` that `s1 /= s0` builds in place. The design, `S1` and the entry tail fit inside `COX_FIT = 3`. The event-row sum folds a carry into each block's first row. That is bitwise equal to base, because NumPy reduces axis 0 of a C-ordered array one row at a time. A minor draft point on block terms follows (m3). |
| N9 4.4 omissions | resolved | The hard-cases test is listed. The search for the n 12,000 fixture is recorded. K1 follows the pilot tolerance. |

## New findings

### M1. major: running the nuisance jobs under `thread_limit()` breaks `test_threads_change_no_bit_with_two_blas_threads`, and the invariant it pins changes

The test is `tests/unit/test_continuous_survival_blocks.py:673-700`, labelled "DR15: the walk
leaves BLAS settings alone". It wraps `_chunked.for_blocks`, reads `threadpool_info()` after each
block's work and asserts that every reading equals the caller's setting of 2. The draft now sends
the nuisance jobs through `_chunked.for_blocks` too, and each job takes the process-wide
`thread_limit()` (limit 1) through threadpoolctl. With `n_jobs=2`, a job that finishes takes its
reading while another job still holds the limit, so the reading is 1.

Run on the draft working tree (`pytest -k "two_blas_threads or test_threads_change_no_bit"`):
`test_threads_change_no_bit_with_two_blas_threads` FAILED at line 700
(`all(settings == caller ...)` is False). The 14 other tests passed. The bitwise half of that test
would still hold. What fails is the statement that the engine leaves BLAS alone, which is no longer
true for the nuisance phase. The plan says in 3 A4 that this test keeps holding, and 4.4 does not
list it.

Fix (plan text and one test):

- In 3 A4 and in the 4.4 table, restate DR15 as two rules. The walk leaves BLAS at the caller's
  setting. Each nuisance fit runs under the package's thread limit.
- Rewrite the test so that it observes the walk's blocks only, for example by filtering on the
  call site, or by having the nuisance phase call its own runner.
- Add a nonzero witness for the nuisance half. A hazard learner reads `threadpool_info()` inside
  `fit` and must see the configured limit, at `n_jobs` 1 and 2. A mutation that removes the
  `thread_limit()` wrapper must fail the witness, because the bitwise test cannot see a missing
  limit when the fits run at the default anyway.
- Also check `test_continuous_survival_blocks.py:389`
  (`test_threads_change_no_bit_of_the_switched_variance`) and every other test that wraps
  `for_blocks`.

## Minor

- **m1 (5.1).** "A study whose recorded verdict sits within one replicate's change of its
  threshold is listed and read by hand" brings back a branch with no outcome, which is what N2
  removed. Fix the outcome now: for example, such a study is regenerated, or it is recorded in the
  evidence and not regenerated. Also say which quantities the `1e-8 max(|psi|, SE)` test covers:
  psi, SE, the influence curves at that scale, and the recorded diagnostics. Counts, selections,
  refusals and lost replicates must match exactly.
- **m2 (N7 knock-on).** At `n_jobs=1`, base ran the nuisance fits at the default BLAS thread
  count, and the candidate runs them at 1. So:
  - 5.1's base-versus-candidate differences now include BLAS-threading rounding unless both arms
    run at the same native thread count. State the setting, and make it the one the registered
    artifacts were produced with.
  - K3 should state the BLAS setting of each arm, as K5 now does.
  - The default fit at 1M rows now runs `syrk` on one thread. K1b times `CoxHazard.fit`
    directly, outside the limit, so this is unmeasured. Note it next to the
    `set_thread_limit(None)` advice.
- **m3 (draft, guard tightness).** In `_tail_rows`, `carry = running[0]` is a view, so it keeps
  the previous block's `running` alive while the next gathered block and its product are built.
  The peak is then three blocks, but `COX_BLOCKS = 2`. The two are equal when there is only one
  block, which is the CI fixture. At large n the gap is one `_BLOCK_BYTES` (32 MiB), and the guard
  should be an upper bound. Fix: `carry = running[0].copy()`, or count three blocks.
