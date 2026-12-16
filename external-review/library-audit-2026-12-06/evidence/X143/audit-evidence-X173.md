# X173 audit evidence for X143: generated-outcome `refute()` tests at scale

Audit row X173 (refutation, generated-outcome tests: `simulated_outcome`, `dummy_outcome`,
`plasmode`, `reassignment`), measured with the X145 harness on cleverly-tmle `828bb2c7`, 4 cloud
cores, BLAS on one thread, no other load (no record flagged `LOADED`). Route:
`external-review/library-audit-2026-12-06/evidence/X143/x173/refute_route.py` (the base cross-fitted point TMLE fit runs in the build stage;
each timed stage is one `refute()` call of one test, 20 draws). Data: the harness's `point`
family, binary outcome and treatment, p = 100 (355 encoded columns; design 285 MB at n = 100k),
with `BernoulliAdjustmentOutcome()` declarations as the user guide's table gives for a binary
outcome. L0 learners; warm medians of 3 repeats after a cold call (1 at 300k). Specs in
`external-review/library-audit-2026-12-06/evidence/X143/x173/specs/`. R1 (CatBoost) cells run under `external-review/library-audit-2026-12-06/evidence/X143/x173/brief-R1.md`; their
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
  (`external-review/library-audit-2026-12-06/evidence/X143/x173/F5/plan.md`), and the R0 and R1 `reassignment` cells run after it.
- Library overhead is 86% of the wall time at L0 for the fit and each refit, as X172 found; it
  belongs to the point TMLE rows (X147), not to the refutation.

## R1 (CatBoost, L1)

Run 2026-12-09 under `external-review/library-audit-2026-12-06/evidence/X143/x173/brief-R1.md` (runner branch `claude/x173-r1-runner`,
commit `c3e2455`; table `external-review/library-audit-2026-12-06/evidence/X143/x173/scale/R1-table.md`), cleverly-tmle `828bb2c7`, CatBoost, binary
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

Run 2026-12-10 under `external-review/library-audit-2026-12-06/evidence/X143/x173/brief-reassign.md` (runner branch
`claude/x173-reassign-runner`, commit `8273746`; table `external-review/library-audit-2026-12-06/evidence/X143/x173/scale/reassign-table.md`, R0
record `external-review/library-audit-2026-12-06/evidence/X143/x173/records/R0-reassign-after-F5.json`), cleverly-tmle `0af2a366` (main with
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

## X173-F6 level study: false-fail rate of a correctly specified pipeline

Run 2026-12-10 under [`external-review/library-audit-2026-12-06/evidence/X143/x173/F6/plan.md`](../X173/fixes/F6/plan.md) and its runner brief
(six runners, branches `claude/x173-f6-run-1..6`, commits f8792a5, c43d6b3, 196a0fc6, ed54d02,
6ef2260, 09edb95, merged here with their outputs in `external-review/library-audit-2026-12-06/evidence/X143/x173/F6/out/`), cleverly-tmle
`0af2a366`, scikit-learn 1.9.1. 3,200 runs per primary cell, each a fresh data set, fit and
`refute()` at 400 draws on the default bands; 40 designs x 20 seeds per nested cell. The combined
`f6_analyze.py` output over all 13 cells is `external-review/library-audit-2026-12-06/evidence/X143/x173/F6/out/analysis.md` (summary
`f6_summary.json`). No run errored and every run read at L2. The A0 spare stream was not run (the
brief makes it conditional on A0 missing its band, and A0 met it).

| cell | rate | Wilson (z 2.865; A0 95%) | branch | SE-ratio fails low/high | mean log ratio minus A0 (CI) |
| --- | --- | --- | --- | --- | --- |
| A0 Gaussian simulated, anchor | 0.063 | 0.055 to 0.072 | anchor met | 13/71 | reference (-0.0010) |
| G1 binary dummy | 0.069 | 0.058 to 0.083 | holds | 8/81 | +0.0001 (-0.0024, +0.0026) |
| G2 binary dummy, n 4,000 | 0.072 | 0.060 to 0.086 | holds | 13/95 | +0.0020 (-0.0006, +0.0045) |
| G3 binary dummy, prevalence 0.05 | 0.064 | 0.053 to 0.078 | holds | 21/65 | -0.0031 (-0.0056, -0.0005) |
| G4 binary dummy, cross-fit | 0.085 | 0.072 to 0.100 | holds | 7/148 | +0.0088 (+0.0062, +0.0114) |
| R1 binary dummy, risk ratio (log) | 0.075 | 0.062 to 0.089 | holds | 12/90 | +0.0006 (-0.0020, +0.0031) |
| T1 binary dummy, ATT | 0.067 | 0.055 to 0.081 | holds | 13/80 | -0.0007 (-0.0033, +0.0018) |
| K1 binary simulated, flat | 0.065 | 0.054 to 0.079 | holds | 19/80 | +0.0001 (-0.0024, +0.0027) |
| P1 binary plasmode | 0.072 | 0.060 to 0.086 | holds | 13/88 | +0.0001 (-0.0025, +0.0027) |
| H1 bounded simulated, flat, cross-fit | 0.081 | 0.068 to 0.096 | holds | 9/122 | +0.0077 (+0.0052, +0.0103) |
| H2 as H1, n 4,000 | 0.077 | 0.065 to 0.092 | holds | 11/102 | +0.0041 (+0.0015, +0.0066) |
| J1 bounded dummy, cross-fit | 0.086 | 0.072 to 0.101 | inconclusive | 6/125 | +0.0074 (+0.0048, +0.0099) |
| B1 bounded plasmode, cross-fit | 0.088 | 0.075 to 0.104 | inconclusive | 7/140 | +0.0079 (+0.0053, +0.0104) |

Nested cells (calibration ratio, CI at 1 - 0.05/12; minus A0): A0 0.99 (0.88, 1.10); G1 1.00
(+0.01); K1 0.96 (-0.03); P1 0.98 (-0.02); H1 0.91 (-0.08, CI -0.28 to 0.11); J1 1.01 (+0.02);
B1 0.98 (-0.02). Every calibration-minus-A0 and between-minus-A0 CI contains 0; the between-design
variances are of order 1e-5 (sd of the per-design mean log ratio 0.0003 to 0.0046). All injection
controls pass ((a) between-design, (b) half-width 0.0025 to 0.0026 against 0.01, (c) narrow
interval). z var over A0's: 1.02 to 1.06.

Decision (plan section 5.2): **branch 3, inconclusive**. No primary Wilson lower bound exceeds 0.10;
J1 and B1 straddle it (upper bounds 0.101 and 0.104), every other cell holds. Declared action: the
docs state the measured rate and interval per configuration and say the 0.90 pass promise is met
only to within that interval for J1 and B1; Q3 readouts are context; no code change, no band change.

Context (Q3), not a route since nothing broke:

- (a) interval too narrow: not seen. No nested cell's calibration differs from A0's.
- (b) between-design movement: not detected. No between-minus-A0 CI excludes 0; their upper
  bounds are at most 1.0e-4, which bounds a between-design sd of the log ratio at about 0.01.
  Injection (a) showed power only at sd 0.02, so smaller movement is not ruled out.
- (c) mean shift: the four cross-fitted cells at n = 1,000 (G4, H1, J1, B1) show a mean log SE
  ratio 0.007 to 0.009 above A0's, with the excess fails on the upper SE-ratio edge (122 to 148
  high against 6 to 9 low). The reported SE runs about 0.8% above the draws' spread relative to
  the Gaussian anchor in cross-fitted configurations at n = 1,000, and the band's upper edge is the nearer one
  on the log scale (+0.140 against -0.163). G4 against G1 separates cross-fitting from
  the outcome type on the same law (tentative: G4 has no nested cell of its own). Bias fails also
  rose a little in J1 and B1 (145 and 138 against A0's 117).
  This is a small conditional overstatement of the SE, which errs toward wider intervals; the
  plan routes a (c) cause only when a cell breaks, so it goes to the docs as context.
- G3 (rare outcome) sits 0.003 below A0, with more low-edge fails (21); its rate 0.064 holds.

Q4 (descriptive): the binary dummy process shows no excess at either size (G1 0.069, G2 0.072, mean
shift +0.0001 and +0.0020). The bounded cross-fitted process's shift roughly halves from n = 1,000 to
4,000 (H1 +0.0077, H2 +0.0041; rates 0.081 and 0.077).

Probe p01 (200 runs per law, tmle `828bb2c7`) read G (G1's law) at 22/200 = 0.110 and H (H1's law)
at 24/200 = 0.120. Their 95% Wilson intervals (0.074 to 0.161, 0.082 to 0.172) sit just above the
measured 0.069 and 0.081; the chance of a probe count that high at the measured rates is about 2%
and 3%. #1121 changed only band validation in `_readings.py`, not how a reading is computed, so
the code does not explain the gap. G and H were the two highest of the eight probe laws (A to H in `p01_level.py`), picked out
because they looked high, so an upward selection effect is expected; the study's 3,200 fresh runs
per cell supersede the probe. Not run: multi-arm designs, the
identity link with a covariate part, odds ratios, other learners; the docs say so.
