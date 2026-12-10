# X173 audit evidence for X143: generated-outcome `refute()` tests at scale

Audit row X173 (refutation, generated-outcome tests: `simulated_outcome`, `dummy_outcome`,
`plasmode`, `reassignment`), measured with the X145 harness on cleverly-tmle `828bb2c7`, 4 cloud
cores, BLAS on one thread, no other load (no record flagged `LOADED`). Route:
`rows/X143/x173/refute_route.py` (the base cross-fitted point TMLE fit runs in the build stage;
each timed stage is one `refute()` call of one test, 20 draws). Data: the harness's `point`
family, binary outcome and treatment, p = 100 (355 encoded columns; design 285 MB at n = 100k),
with `BernoulliAdjustmentOutcome()` declarations as the user guide's table gives for a binary
outcome. L0 learners; warm medians of 3 repeats after a cold call (1 at 300k). Specs in
`rows/X143/x173/specs/`. R1 (CatBoost) cells run under `rows/X143/x173/brief-R1.md`; their
table is appended when the runner reports.

## Cells

| cell | status | n | p | learner | wall s | learner s | overhead s | peak GB | peak above data, designs | fits counted | planned |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| X173-R0-dummy | completed | 100000 | 100 | L0 | 160.9 | 18.2 | 143.0 | 1.14 | -0.12 | 400 | 400 |
| X173-R0-fit | completed | 100000 | 100 | L0 | 8.6 | 1.1 | 7.4 | 0.85 | 1.07 | 20 | 20 |
| X173-R0-plasmode | completed | 100000 | 100 | L0 | 128.0 | 18.7 | 109.5 | 1.43 | 2.37 | 400 | 401 |
| X173-R0-reassign | memory_error | 100000 | 100 | L0 | - | - | - | 1.25 | - | None | 470 |
| X173-R0-sim | completed | 100000 | 100 | L0 | 168.3 | 20.8 | 147.4 | 1.15 | 1.01 | 400 | 400 |
| X173-n10000 | completed | 10000 | 100 | L0 | 10.5 | 2.7 | 7.8 | 0.47 | 2.82 | 400 | 401 |
| X173-n30000 | completed | 30000 | 100 | L0 | 35.4 | 6.1 | 29.3 | 0.60 | 2.11 | 400 | 401 |
| X173-n300000 | completed | 300000 | 100 | L0 | 378.4 | 52.0 | 326.4 | 3.64 | 1.99 | 400 | 401 |

`R0-fit` is the plain cross-fitted point TMLE fit, the per-refit reference. The n ladder runs
`plasmode`. The `R0-dummy` negative reading means its warm peak sat below the baseline taken
after the build stage (the base fit's transient memory was already freed); its cold peak is
1.14 GB total.

## Readings against the plan's thresholds (section 4)

| measure | reading | verdict |
| --- | --- | --- |
| per-refit cost vs the fit (8.6 s) | `simulated_outcome` 168.3 / 20 = 8.4 s (0.98x); `dummy_outcome` 8.0 s (0.94x); `plasmode` 6.4 s (0.74x) | pass (1.3x) |
| refits against `planned_refits` | `simulated_outcome` and `dummy_outcome` 400 of 400; `plasmode` 400 of 401 (the plan counts one preparation fit as an upper bound) | pass |
| peak memory above the input | at most 2.82 designs (n = 10k), 2.37 at R0 (plasmode's resampled design and refit) | pass (8 designs, 3 GB) |
| 1M-row extrapolation | plasmode 1.99 designs (1.70 GB) above data at 300k, linear in n: about 5.7 GB at 1M | pass (8 GB) |
| growth of library time with n | plasmode overhead 7.8, 29.3, 109.5, 326.4 s at 10k, 30k, 100k, 300k: local slopes 1.20, 1.09, 0.99 | pass (1.3) |
| `reassignment` at R0 (before F5) | `MemoryError` before any refit: the default propensity library's pairwise-interaction member allocates a dense 90,000 x 63,190 matrix (42.4 GiB) | **blocker [X173-F5](../../external-review/library-audit-2026-12-06/findings/X173-F5.md)**, fixed in tmle #1121 |
| `reassignment` at R0 and R1 after F5 | completes: 1.29 GB at R0, 1.43 GiB at R1 (section below) | pass (8 designs, 3 GB) |

## For X143's chokepoints

- The three generated tests add no memory of their own beyond the refit: a generated draw is one
  outcome vector, and plasmode's resample is one design copy (2.37 vs 1.07 designs for the fit).
- `reassignment`'s law is quadratic in the covariate count through the pairwise member, about
  `7.2 n k^2 / 2` bytes, and its spline member is a dense `7k`-column expansion (about 18 GB at
  1M x 355). At 1M x 500 both are far past any budget; X173-F5's fix bounds them
  (`rows/X173/fixes/F5/plan.md`), and the R0 and R1 `reassignment` cells run after it.
- Library overhead is 86% of the wall time at L0 for the fit and each refit, as X172 found; it
  belongs to the point TMLE rows (X147), not to the refutation.

## R1 (CatBoost, L1)

Run 2026-12-09 under `rows/X143/x173/brief-R1.md` (runner branch `claude/x173-r1-runner`,
commit `c3e2455`; table `rows/X173/scale/R1-table.md`), cleverly-tmle `828bb2c7`, CatBoost, binary
outcome, n = 100,000, p = 100, 20 draws, no record flagged `LOADED`. Cold calls only: each cold
call took over 1,800 s, so the brief's warm repeats did not run.

| cell | wall s | learner s | overhead s | peak RSS | fits counted | planned |
| --- | --- | --- | --- | --- | --- | --- |
| X173-R1-plasmode | 2,619 | 2,524 | 95 | 1.88 GB (1.75 GiB) | 400 | 401 |
| X173-R1-sim | 2,726 | 2,609 | 117 | 1.45 GB (1.35 GiB) | 400 | 400 |

Readings:

- Per draw, about 131 s (plasmode) and 136 s (simulated), inside the brief's expected 1 to 2 h
  per cell. The learner is 96% of the wall: at L1 the refutation's own overhead (95 to 117 s
  over 20 draws, close to R0's L0 overhead of 110 to 147 s) is small against CatBoost.
- Peak memory 1.9 GB at most, below R0's plasmode 1.43 GB plus CatBoost's own working set and far
  inside the 3 GB and 8-design budgets. CatBoost adds no memory chokepoint to the generated tests.
- Refits match `planned_refits` as at R0 (plasmode's one preparation fit is an upper bound).
- No new finding. The table's GB column is GiB; the RSS figures above are decimal GB.

## `reassignment` after X173-F5 (R0 and R1)

Run 2026-12-10 under `rows/X143/x173/brief-reassign.md` (runner branch
`claude/x173-reassign-runner`, commit `8273746`; table `rows/X173/scale/reassign-table.md`, R0
record `rows/X143/x173/records/R0-reassign-after-F5.json`), cleverly-tmle `0af2a366` (main with
the F5 size bound), same data and route as above, 20 draws, no record flagged `LOADED`.

| cell | wall s | learner s | overhead s | peak RSS | fits counted | planned (upper bound) |
| --- | --- | --- | --- | --- | --- | --- |
| X173-R0-reassign (L0, warm median of 3) | 382.6 | 16.1 | 366.4 | 1.29 GB (1.20 GiB) | 410 | 450 |
| X173-R1-reassign (CatBoost, cold only) | 3,021 | 2,654 | about 367 | 1.43 GiB | 410 | 450 |

Readings:

- The blocker is cleared: R0 completes at 1.29 GB, 2.04 designs above the input (before F5 it
  raised `MemoryError` asking for 42.4 GiB), inside the 3 GB and 8-design budgets. R1 peaks at
  1.43 GiB. The F5 skip of the pairwise and spline members at this shape is what makes it fit.
- Overhead is the same at L0 and L1 (366 and about 367 s), so it is the learner-independent
  preparation: the default propensity library's cross-fitted selection, run once per call. The
  draws themselves cost what the other generated tests cost (R1: 2,654 / 20 = 133 s of learner
  per draw, against 131 to 136 s for plasmode and simulated). The one-off preparation is about
  220 s more overhead than `dummy_outcome`'s at R0; with it the per-refit cost is 19.1 s, 2.2x the
  fit, and without it about the fit's cost.
- Fits counted 410 against a planned upper bound of 450: `planned_refits` marks `reassignment` as
  an upper bound, and the harness counts only the cell's own learner, not the default propensity
  library's members. A small check on the same commit (n = 3,000, p = 5, 10 draws, a counting
  learner) gives the same pattern: the cell learner fits 200 times in the draws plus 10 in the
  preparation (210, as R0's 400 + 10), the library's members fit 50 more times, and all 260
  stay under the planned 270. No count exceeds the plan.
- No new finding. The R0 record replaces the pre-F5 `memory_error` row above as the current
  reading.
