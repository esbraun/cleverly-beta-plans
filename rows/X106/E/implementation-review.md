# X106 part E1 implementation review

- Reviewer: Opus 5.5 medium subagent (independent of the implementing thread)
- Date: 2026-11-14
- Stage: implementation review
- Code: cleverly-tmle `claude/project-thread-r8p41x` at `b560dcbc` against baseline `ace81996`
  (`src/cleverly/estimators/atmle.py`, `tests/unit/test_atmle_selection_equivalence.py`)
- Inputs: [comparison plan](comparison-plan.md) rev 2.1, [design review](design-review.md), the
  evidence harness in `evidence/2026-11-14/`, and the results in the part thread's scratchpad
  (`.../scratchpad/e/results/`)

## Verdict

**E1: READY** for the code and for cells A 10k, A 100k, P, D and W. The part's acceptance is
**still conditional on cell A at 300k and 1m**, which the runner thread has not yet produced.
Those cells must pass under section 4 (or, at 1m, end in a recorded baseline budget stop) before
the acceptance packet can claim them. None of the findings below blocks the code. Findings 1 to 4
are small test and comment fixes that can go in the same branch without rerunning anything.
Finding 6 should be settled before the packet is written.

## What I checked

**Code paths.** I read the diff and the whole of `_RLoss` and `select_working_model`, and traced
every branch:

- The fold loop slices `basis[held]`, `multiplier[held]` and `response[held]` once per fold. Each
  slice is a fresh C-contiguous copy with the same values the per-penalty slice had, so the
  scoring expression gets identical operands.
- `xu` is read only inside `if self.k:`. With `k = 0` it is never built, and the arithmetic is
  untouched. With an empty `usable`, `x[:, usable]` is `(n, 0)` and the product is zero, as
  before.
- With a grid of size 1 (`lambda_max == 0`, every penalized column constant) the fold loop is
  skipped, `risk` is zeros, `index` is 0, and `path(grid[:1])` takes the `lam == 0` branch. This is
  the same as baseline.
- `penalty = float(grid[index])` equals baseline's `float(values[-1])`, because `grid` is already
  a float array from `problem.grid()`. The refusal message and the `Selection` are built from the
  same fields.
- `solve` is now `path` followed by one `kkt` per solution. `kkt` never touched the warm-start
  state, so `lasso_solutions` is unchanged. The grid validation still runs before any work, in
  `path`.
- `del sub, basis_held, multiplier_held, response_held` runs after the penalty loop has finished
  with the list `path` returned. If a fold raises (collinear unpenalized columns), the exception
  propagates as before.

**Mutable state, threads, pickling.** Nothing in `src/` reassigns `x`, `usable`, `scale`, `q` or
`r` after `__init__` (I grepped for `_RLoss` and attribute assignments). Only the test poisons `x`,
and it does so on purpose. Every `_RLoss` is local to one call of `penalty_grid`,
`lasso_solutions`, `kkt_residual` or `select_working_model`, and none escapes into a `Selection`.
So the unlocked `cached_property` of Python 3.12+ has no shared instance to race on. A duplicate
build would give the same value anyway. `_RLoss` is never pickled. If it were, the cached array
would pickle as an ordinary `__dict__` entry.

**Independent bitwise replay.** In a scratch script I ran both worktrees in separate processes
over 42 configurations: the seven fixture kinds of the test file, `k = 0, 1, 2` (production uses
only 1 and 2, and the test file has no `k = 0` case), and inner folds 2 and 5. For each one I
compared `select_working_model` (every field) and `lasso_solutions(..., grid[:7])`. I also
compared the KKT refusal message at `KKT_TOLERANCE = 0` with `k = 0`, and both grid-validation
errors. All 87 compared values are bitwise equal, with matching dtypes and shapes.

**Tests and tooling.** With `OMP_NUM_THREADS=1` and `PYTHONPATH=/home/user/wt-cand/src`, the new
file plus `test_atmle_engine.py` give 130 passed in 41.8 s. The new file alone takes about 5.9 s of
call time. ruff check, ruff format --check and mypy are clean on both files. Line 397 is 155
characters long, but `tests/**` ignores E501 (finding 1). Library versions in this run: NumPy 2.5.4,
SciPy 1.18.1, scikit-learn 1.9.1, Python 3.13.14.

**Peak bound.** I measured the `tracemalloc` peak ratio (peak over `8 * n * J`) for one selection
call on four fixture shapes:

| arm | 4000x40 | 2000x40 | 8000x20 | 4000x80 |
| --- | --- | --- | --- | --- |
| baseline `ace81996` | 8.64 | 8.74 | 8.74 | 8.51 |
| candidate `b560dcbc` | 6.17 | 6.26 | 6.22 | 6.10 |
| candidate without the `del` | 9.62 | 9.73 | 9.72 | 9.50 |
| candidate with `problem.xu` built before the folds | 7.14 | 7.23 | 7.17 | 7.09 |

The 7.9 bound has about 1.6 copies of headroom over the candidate, and it catches the baseline and
the missing `del`. It does not catch an eager full-row copy (finding 2). The ratio is stable
across shapes, so I expect it to be stable across NumPy releases unless a release adds a full-size
temporary in `_RLoss.__init__`.

**Evidence.** I checked the following in the results directory:

- `pilot.jsonl` holds 25 pairs and `accept.jsonl` 35 (5 cells, 7 pairs each). Pair numbers are
  contiguous, the order alternates baseline-first in odd pairs, and every run in both files
  completed.
- Every baseline record has head `ace81996`, `cleverly_file` under `/home/user/wt-base`, and
  sentinel false. Every candidate record has `b560dcbc`, `/home/user/wt-cand` and sentinel true.
- Every record has NumPy 2.5.4, all five thread variables at 1, and an empty `stderr_tail`.
- Every pair has `outputs_equal` true, and the two `output_sha256` values are equal in every pair.
- `probe_e.py` refuses on a dirty worktree, a module hash mismatch, an import from outside the
  worktree, a wrong sentinel, or a high-water mark that did not reset. It raises if it hashed no
  selection.
- `accept.log` matches `accept.jsonl` line for line. Nothing in the logs suggests a run that was
  dropped or retried.

I recomputed each cell's pair count from the pilot summaries with the plan's formula. Each gives
the floor of 7, and 7 were run. Verdicts:

| cell | judged on | result | verdict |
| --- | --- | --- | --- |
| A 10k | wall limit | upper bound of candidate/baseline 0.53 (needs ≤ 1.10) | pass |
| A 100k | gain | lower bound of baseline/candidate 4.52 (needs ≥ 2.0) | pass |
| P 100k | gain | lower bound 4.86 | pass |
| W 100k | gain | lower bound 4.45 | pass |
| D 100k | wall limit | upper bound of candidate/baseline 0.22 | pass |

Memory passes in every cell: the incremental fit-stage peak falls by 10 to 188 MiB, and the upper
bounds of the differences are all negative. `compare.py summary` computes the limits in the
direction the plan defines. For example, the wall limit is `1 / lower(base/cand) ≤ 1.10`.

The E2 gate also holds. `_lasso` takes 1.174 s of 12.544 s (9.4%) in A and 2.193 s of 34.080 s
(6.4%) in W, both below 20%.

The frozen-reference check reports 30 tests passed and 18 captured calls bitwise equal (A 100k,
W 100k, D 100k). Cell D includes the one coordinate-descent fallback.

The study replay (`study-replay.json`) shows both studies with no differing columns, 0 lost
replicates in each arm, and sentinels matching the arms.

**Docs.** In `docs/technical-reference/adaptive-tmle.md`, the paragraph on the lasso (around
lines 130-137) says the penalty is the largest attaining the smallest cross-validated R-loss risk
over a 100-point grid, and that the solver checks the KKT conditions and refuses if they fail. Both
statements are still exact: the KKT check was always on the chosen solution only. The
`select_working_model` docstring is also still accurate. The core-second costs quoted for the two
studies describe recorded runs, so they stay. No user page or roadmap row needs a change for E1
beyond what plan section 8 already assigns to the X106 thread.

## Findings

1. **Low: garbled, overlong comment in the public-comparison mutation test.**
   In `test_the_public_comparison_sees_a_one_column_change`, line 397 is 155 characters long. It
   reads "a selection that drops its last column or a selection of only the unpenalized columns
   that adds one, must change the fit", which does not parse. Ruff does not flag it because
   `tests/**` ignores E501. Fix: rewrap at 100 characters, for example: "Deliberate mutation: drop
   the last selected column, or add one when only the unpenalized columns are selected. Either
   change must change the fit, so the exact comparison above has something to detect."

2. **Low: an eager full-row copy is not caught, although the plan says it is.**
   Plan section 5 item 5 says "an eager copy, 7.1, is caught by the laziness check". The check
   (`"xu" not in vars(problem)` on a freshly built `_RLoss`) catches only a copy built in
   `__init__`. A copy forced inside `select_working_model` before the folds reads 7.14 and passes
   the 7.9 bound. The effect is about one copy of the dictionary, with no effect on results. Fix
   (pick one):
   - Add a deterministic witness: in the KKT-counting test, also wrap `_RLoss.path` and record,
     on every fold call, whether the first-built (full-row) instance already has `"xu"` in
     `vars`. Assert it never does.
   - Or correct the plan sentence to say that only construction-time eagerness is caught.

   Do not tighten the bound to about 6.9. That would leave under one copy of headroom against
   NumPy temporaries.

3. **Low: small inaccuracies in comments and docstrings.**
   - The `_RLoss.xu` docstring says "copied on the first coefficients() call only". With `k = 0`
     it is never built. Suggested wording: "built on the first `coefficients()` call that has
     unpenalized columns".
   - The comment on the `del` says the peak "stays where the replaced code had it". It is lower,
     6.2 against 8.6 copies, because baseline briefly held two fold problems when it rebound
     `sub`. Suggested wording: "...so the peak stays below the replaced code's".
   - The comment above the fold slices ("Sliced once per fold: only the KKT residual of the final
     solution is read, so the fold paths compute none") joins two unrelated facts in one
     sentence. Split it.
   - In the test module, the docstring says "every test here compares with exact equality, never
     a tolerance", but the peak test is a bound. Add "(the memory guard is a bound)".
   - The comment in `test_the_equivalence_sees_the_defects_hoisting_could_introduce` calls its
     mutations "of the three changes". The warm-start mutant does not correspond to an E1 change.
     Say "three deliberate mutations".

4. **Low: the `tracemalloc` guard can misfire when tracing is already on.**
   If the suite runs under `PYTHONTRACEMALLOC` or `-X tracemalloc`, `tracemalloc.start()` does
   nothing. The peak then includes allocations from before the call, and `stop()` turns off
   tracing for the rest of the worker. Fix:
   - Record `tracemalloc.is_tracing()`.
   - Call `tracemalloc.reset_peak()` and take `current0` before the call.
   - Assert on `peak - current0`.
   - Stop tracing only if this test started it.
   - Put the measured ratio in the assert message, so that a future NumPy-driven failure is easy
     to diagnose.

5. **Info: the fresh-copy against cached-copy exactness relies on BLAS ignoring alignment.**
   `test_the_coefficient_path_equals_the_replaced_loop` compares a product on a fresh
   `x[:, usable]` with one on the cached `xu`. The two can differ only in alignment (plan
   finding 13). CI is Linux with OpenBLAS only, and the evidence replays confirm equality on real
   inputs. Baseline already made a fresh, arbitrarily aligned copy on every call, so a BLAS that
   depended on alignment would already have made baseline nondeterministic. No change is needed.
   If a contributor ever reports this test failing on Accelerate or MKL, treat that as a property
   of that BLAS, not of E1.

6. **Medium (evidence process): the acceptance evidence lives only in a session scratchpad.**
   The results (`accept*.jsonl`, `pilot*.jsonl`, profiles, the frozen check log, captures, the
   study replay) are under `/tmp/claude-0/.../scratchpad/e/results/`. A rebase has already lost
   one console log (`study-replay.json` says so). Because that log was lost, the
   `adaptive_tmle_selective` replay has no recorded candidate head. Its `src` is identical across
   `2c0de296..b560dcbc`, so the result stands, but the packet should say this. Fix:
   - Copy the results directory into `rows/X106/E/evidence/2026-11-14/results/` and commit it
     before writing `acceptance.md`.
   - Have the runner write its 300k and 1m records there too.

7. **Low (evidence scope): the frozen-reference captures at 300k are not yet done.**
   Plan section 5 lists captured calls of cells A (100k, 300k), W and D for the frozen-copy
   comparison. The log covers A 100k, W and D (18 calls). Fix: run `capture_calls.py` and
   `frozen_reference_check.py` for A 300k with the runner (it is diagnostic and not timed), or
   amend the plan to drop 300k from that list. The acceptance runs' output-hash equality at 300k
   covers most of the same ground.

8. **Info: the pilot summary prints `cell_verdict: "fail"` for A 100k, P and W.**
   Pilots run `compare.py summary` without `--gain`, so `verdict_gain` is `None` and `all(limits)`
   is false. This is harmless, since pilots carry no verdict, but a reader of
   `pilot-summary.jsonl` may misread it. Fix: have `compare.py` emit `cell_verdict: null` when
   `--gain` is absent for a gain cell, or have the packet state that pilot verdicts are void.

9. **Info: no docs or roadmap change is needed for E1.**
   `adaptive-tmle.md` describes the selection and the KKT refusal accurately after the change, and
   behavior is bitwise identical. The X106 roadmap row update stays as plan section 8 assigns it.
