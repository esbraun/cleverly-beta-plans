# X106 part F acceptance packet: plot display limits and shared preparation

Comparison plan: `F/comparison-plan.md` rev 2 (design review `F/design-review.md`).
Implementation review: `F/impl-review.md` (approve after fixes). Its findings were fixed in
cleverly-tmle 2b4487ed before merge, except m1 (a non-finite Kish count at extreme influence
scales), which #689 closes in d0a664a1. Acceptance review: `F/acceptance-review.md` (REVISE,
packet only; its findings are answered below). Code: cleverly-tmle #686 (merged 2026-11-14
21:47Z, main fac95cdc) and the follow-up #689 (influence peak memory and the finite guard, head
d0a664a1).

Evidence is under `F/evidence/2026-11-14/`. `compare.py` is the paired driver (pilot of 5 ABAB
pairs in fresh subprocesses, n from the s80 formula, REVISE above 30, records in
`records/<label>.jsonl`, verdicts in `verdicts.jsonl`). `display.py` runs the deterministic
display cells (`display.jsonl`, `records/display.jsonl`). `batch.sh`, `batch2.sh` and `batch3.sh`
are the three batches in the order they ran. `revision-r1.md` holds the two measurement revisions
(R1, R2), each declared before its batch ran. `f4b.py` is the F4b post-A measurement
(`f4b.jsonl`). The baseline arm is ace81996 (main before part F), always called with its
defaults. Candidates: 35b5d196 (batch 1), 83c90d05 (batch 2), a6073fde (batch 3). Machine: the
cloud container (4 cores) with no other load, apart from the targeted pytest runs noted under
"Conditions".

## Procedure fields

- Component, entry points and owner: the eleven components below, in `cleverly.plotting`
  (`overlap`, `influence`, `curve`, `zipper`, `balance`, `calibration`, `learners`, `forest`).
  The owner is the X106 part F thread.
- Baseline / candidate / evidence: as stated above.
- Claim and mode: per component in the table below. E components promise byte-identical
  figures and notes. D components promise that `None` draws the figure drawn before.
- Scope: n of 10k (small-data control), 100k, 300k and 1m. Influence also on a clustered 1m
  curve (clusters of 20) and overlap on a three-arm 1m fit. Balance at P = 5,000 and P = 200
  with n = 4,000. Learners are logistic regressions, no cross-fitting, seed 721 (`probe.py`).
  Excluded: the remaining matrix families, which F does not touch.
- Plan and design review: `F/design-review.md` (Opus medium), all findings adopted in rev 2.
  Implementation review: `F/impl-review.md` (Opus medium), approve after fixes, all fixed.
- Measurement: the construction stage (the public plot call) in fresh subprocesses, ABAB pilot
  of 5, n from the s80 formula, t intervals on paired log ratios, incremental peak RSS sampled
  every 5 ms. Guards: `ARM_WORKTREE` import check and the `max_points` signature sentinel on
  every record.
- Semantics and study impact: the bitwise witnesses and mutation controls in
  `tests/unit/test_plotting_x106.py`, and the LIMITED matrix test. No registered study reads
  a plot, so no study is affected or rerun.
- Library or native decision: none. NumPy only, and no new dependency.
- Rollback and follow-up: see "Reverting a component". F4b closed on its measurement, and F1b
  is reported and not adopted. #689 merged (main 911d6b78) and the post-merge check passed.

## Verdicts

| component | mode | verdict | evidence |
| --- | --- | --- | --- |
| F1a `influence(max_points=)` | D | READY | display cells; 10k limited control |
| F1b rasterized influence line | D, report only | reported, not adopted | display cells |
| F1c Kish count from the plot's own values | E, bitwise at finite scales | READY after R2 and the finite guard (#689) | batch 3 |
| F2 `curve(max_rug_points=)` | D | READY | display cells; 10k controls |
| F3 `zipper(max_intervals=)` | D | READY after R1 | display cells; 10k controls |
| F4a calibration and learners share one report | E | met at baseline; witness test only | `test_plotting_x106.py` |
| F4b calibration-only preparation | not pursued | closed by the post-A measurement | `f4b.jsonl` |
| F4c overlap without the support report | E, bitwise | READY | batch 1 |
| F4d forest question without `summary()` | E | closed at stage 0 | `stage0_forest.jsonl` |
| F4e balance ranks covariates once | E, bitwise | READY after R1 | batches 1 and 2 |
| F4f `balance(page=)` | D | READY | 10k-class control; matrix test |

Every default call draws the figure it drew before. In each display cell the baseline and the
candidate gave byte-identical PNG, SVG and PDF exports (sha256 in `records/display.jsonl`), and
every cell gave identical bytes and artist counts on its two runs.

## E components: paired construction timing and memory

Acceptance is the lower 95% bound of mean log(base/candidate) at least log(threshold). Memory is
the construction stage's incremental peak RSS, judged at 1.05 with a 20 MiB floor at every cell.
Ratios below are exp of the mean and of the bound.

| cell | pairs | ratio | lower bound | threshold | RSS base / cand MiB | verdict |
| --- | --- | --- | --- | --- | --- | --- |
| F4c overlap 100k | 19 | 1.76 | 1.63 | 1.5 | 1.9 / 1.8 | READY |
| F4c overlap 300k | 7 | 3.33 | 3.20 | 1.5 | 9.5 / 1.9 | READY |
| F4c overlap 1m | 7 | 5.13 | 4.60 | 1.5 | 52.6 / 1.8 | READY |
| F4c overlap three-arm 1m | 7 | 3.39 | 3.10 | 1.5 (reported only) | 99.2 / 1.9 | reported |
| F1c influence 100k (R2) | 12 | 1.51 | 1.45 | 1.25 | 6.3 / 6.3 | READY |
| F1c influence 300k (R2) | 10 | 1.68 | 1.44 | 1.25 | 21.4 / 20.8 | READY |
| F1c influence 1m (R2) | 7 | 2.35 | 2.01 | 1.25 | 71.3 / 70.1 | READY |
| F1c influence clustered 1m (R2) | 9 | 1.72 | 1.49 | 1.25 | 41.6 / 38.0 | READY |
| F4e balance P = 5,000, n = 4,000 | 7 | 4.23 | 3.99 | 1.5 | 5.8 / 5.7 | READY |

F1c history. In batch 1 every F1c timing passed, but at 1m the candidate's peak rose from 71.3 to
94.3 MiB, which fails the memory limit (REVISE). R1 (83c90d05) stopped the plot holding the unit
values, and batch 2 measured the same 94.3 MiB, so that was not the cause. The cause was that the
default call indexed `fraction` and `share` with an index of every point, copying both arrays and
building the index. R2 (a6073fde, in #689) draws the default line from the arrays themselves.
Batch 3 reran every F1c cell and both influence 10k controls against it, and all are READY.
Batches 1 and 2 stay in `verdicts.jsonl`.

## Small-data nonregression (10k class)

The rule is an upper 95% bound of mean log(candidate/base) at most log 1.10, or a mean paired
difference below 0.05 s, with memory at 1.05 or within the 20 MiB floor.

| cell | pairs | upper bound ratio | mean diff s | RSS base / cand MiB | verdict |
| --- | --- | --- | --- | --- | --- |
| F4c overlap 10k | 17 | 0.948 | -0.008 | 1.9 / 1.8 | READY |
| F1c influence 10k (R2) | 7 | 1.021 | -0.002 | 0.90 / 0.90 | READY |
| F1a influence 10k, `max_points=2000` (R2) | 30 | 1.019 | -0.001 | 0.90 / 0.98 | READY |
| F4e balance P = 200 (R1, warm) | 7 | 1.003 | -0.008 | 2.06 / 2.11 | READY |
| F4f balance P = 200, `page=1` | 19 | 1.070 | 0.007 | 2.06 / 2.07 | READY |
| F2 curve 10k | 7 (floor) | 1.038 | -0.005 | 18.7 / 18.8 | READY |
| F2 curve 10k, `max_rug_points=2000` | 7 | 0.977 | -0.044 | 18.7 / 17.1 | READY |
| F3 zipper 1k replications (R1, warm) | 19 | 1.145 | 0.013 | 6.76 / 6.68 | READY on the floor |
| F3 zipper 1k, `max_intervals=500` | 7 | 0.947 | -0.040 | 6.53 / 6.50 | READY |

In batch 1, the default-path balance P = 200 and zipper cells were REVISE. Both pilots were
centred near zero (mean log ratios 0.011 and -0.021), but cold-call jitter (s80 0.18 on calls of
about 0.35 s) put n above 30. R1 judged them on the median of five warm calls in the same
subprocess. The rules, the limits and the cold-call memory check were unchanged. The zipper's
bound of 1.145 exceeds 1.10, and the cell passes on the 0.05 s floor (mean +13 ms on a 0.35 s
call).

Two harness readings the plan did not spell out (acceptance review m1, m2), stated here. First,
"7 (floor)" marks a cell whose pilot differences were all under 0.05 s: the harness then ran 7
pairs, the formula's minimum, instead of returning REVISE. That decided the pair count of the
default F2 10k cell only, whose `verdicts.jsonl` record still shows `pairs_needed: 31`, and the
cell passes on the ratio bound (1.038) as well. Second, the 0.05 s floor is applied to the mean
paired difference, not to its bound. This decides only the F3 zipper default cell (R1): its
upper bound on the difference is 0.054 s, so a bound reading would miss by 4 ms. The cell's
default path adds one `is None` test to the old code, so we read it as no regression.

## D components: display cells

Each cell ran twice per arm. Counts are drawn vertices or segments; bytes are the exported
file sizes.

| cell | arm and option | drawn | SVG bytes | PDF bytes | construction s | save SVG s |
| --- | --- | --- | --- | --- | --- | --- |
| influence 1m | base / cand default | 1,000,003 vertices | 52,475 | 20,460 | 0.26 to 0.32 / 0.10 to 0.27 | 0.12 / 0.10 |
| influence 1m | `max_points=2000` | 2,000 | 52,468 | 20,453 | 0.05 | 0.07 |
| influence clustered 1m | base / cand default | 50,003 | 53,612 | 20,977 | 0.08 / 0.06 | 0.08 / 0.09 |
| influence clustered 1m | `max_points=2000` | 1,999 | 53,615 | 20,967 | 0.12 | 0.09 |
| curve 100k | base / cand default | 20,000 rug segments | 3,525,258 | 207,869 | 0.24 | 1.35 / 1.33 |
| curve 100k | `max_rug_points=2000` | 2,000 | 400,042 | 39,583 | 0.11 | 0.22 |
| curve 100k | `max_rug_points=0` | 0 | 52,791 | 22,468 | 0.10 | 0.10 |
| curve 300k | `max_rug_points=2000` | 2,000 | 400,096 | 39,609 | 0.13 | 0.23 |
| EP curve 1m | base / cand default | 20,000 | 3,515,620 | 203,444 | 0.17 | 1.45 / 1.42 |
| EP curve 1m | `max_rug_points=2000` | 2,000 | 389,900 | 34,992 | 0.05 | 0.24 |
| zipper 1k | base / cand default | 3,000 | 576,443 | 72,859 | 0.39 | 0.33 / 0.32 |
| zipper 1k | `max_intervals=500` | 1,500 | 318,214 | 45,329 | 0.38 | 0.23 |
| zipper 10k | base / cand default | 30,000 | 5,252,668 | 472,847 | 0.92 / 0.91 | 2.2 / 2.1 |
| zipper 10k | `max_intervals=500` | 1,500 | 320,341 | 45,674 | 0.49 | 0.23 |
| zipper 100k | base / cand default | 300,000 | 52,263,047 | 3,860,292 | 6.8 / 7.1 | 20.5 / 20.6 |
| zipper 100k | `max_intervals=500` | 1,500 | 321,620 | 45,387 | 1.76 | 0.23 |

F1a. The limit bounds the in-memory line (1,000,003 vertices to 2,000), and construction falls
from about 0.26 s to 0.05 s at 1m. Export bytes barely move, because Matplotlib's path
simplification (`path.simplify`, threshold 0.111) already collapses the dense concave line when
it writes vector files. The benefit is the bounded figure object and its draw cost, not file
size. The tests check the diagnostics exactly: the ranking, the top share and the Kish count use
every unit, and the drawn line stays within `2 / (max_points - 4)` of the exact curve.

F2 and F3. These limits give the large reductions in file size and save time: the rug goes from
3.5 MB to 0.4 MB of SVG, and the zipper at 100k replications from 52 MB of SVG and about 20 s to
save to 0.32 MB and 0.23 s. Coverage and counts use every replication (`test_plotting_x106.py`).

F4f. Paging is a correctness feature: every covariate can be reached at a hard per-page count,
with covariates above the threshold first. It is covered by the page-coverage, flagged-first and
note tests and by the LIMITED matrix test. Its small-data control is in the table above.

## F1b: rasterized influence line (report only, M2)

| cell | arm | SVG bytes | PDF bytes | save SVG s | save PDF s |
| --- | --- | --- | --- | --- | --- |
| influence 1m | vector line | 52,475 | 20,460 | 0.10 to 0.12 | 0.16 to 0.18 |
| influence 1m | rasterized line | 60,142 | 24,629 | 0.15 to 0.17 | 0.21 to 0.25 |
| influence clustered 1m | vector line | 53,612 | 20,977 | 0.07 to 0.10 | 0.15 to 0.18 |
| influence clustered 1m | rasterized line | 61,957 | 25,391 | 0.08 to 0.10 | 0.16 to 0.19 |

Rasterizing makes both exports larger and no faster, because path simplification already keeps
the vector line small. It is not adopted. Deviation: the plan asked for 5 paired save timings,
and the display harness gave 2 runs per arm. The byte counts are deterministic and settle the
question alone, and F1b changes no verdict.

## F4a, F4b, F4d

- F4a. At baseline, `calibration` and `learners` already share one cached nuisance report
  (`_assessment_cache`). The witness test asserts one report build per result for point,
  longitudinal and continuous-survival fits, with a cache-clear control.
- F4b, post-A (main 132849b6, n = 1m point fixture, 2 probability models). Median
  `nuisance_diagnostics` 1.279 s. Building only what the plot reads (`_calibration_table` and
  `_recalibration` per model, called directly) takes 0.915 s. The rest is 0.364 s, a share of
  0.285. Opening a follow-up needs both 0.5 s and a third of the call, and neither is met, so F4b
  is closed. (Run with `OMP_NUM_THREADS=1`.)
- F4d. Closed at stage 0: the median `summary()` cost in the forest plot is at most 0.082 s
  (`stage0_forest.jsonl`), below what a separate path would justify.

## Conditions and deviations

- Batch 1 measured candidate 35b5d196, before the implementation-review remediation. The
  remediation changed tests and docs, the zipper key's held entries, and the over-time balance
  notes. None of these is on a timed E path except the zipper key, and the zipper cells were
  remeasured on 83c90d05 in batch 2.
- A few targeted pytest runs (single process) overlapped batch 1. ABAB order puts that load on
  both arms, and no verdict sits near its limit except the zipper small cell, which was rerun in
  batch 2 with nothing else running.
- The display cells ran at 35b5d196. Later commits change the default figures in no byte: the
  remediation touched notes on paths these cells do not draw (zipper key entries for an
  undrawn kind, over-time balance), and #689 changes how the default influence line's arrays
  are passed, not their values. The R2 influence records, and the matrix and bitwise tests at
  d0a664a1, confirm it for influence.
- d0a664a1 adds only a scalar `isfinite` check after the timed count, so batch 3 stands for it.
- `f4b.py` ran with `OMP_NUM_THREADS=1` and no other thread setting. The probe batches set none.
- Script hashes (sha256, at commit time) are in `evidence/2026-11-14/SHA256SUMS`. `compare.py`
  gained the `CAND_WORKTREE` and `COMPARE_STAGE` switches between batches 1 and 2, and `probe.py`
  gained `PROBE_WARM_REPEATS` (R1). Both default to batch 1's behaviour, and every verdict
  recomputes from the records under the current rules (acceptance review, check 1).
  `probe.py`'s file time is later than batch 3 because a `git stash` round trip on the plans
  checkout rewrote it. Its content is unchanged since R1.
- Post-merge check (plan section 5), on main b2cc2573 with #686 and #689: one public call
  each, `evidence/2026-11-14/post-merge-main.jsonl`. Every SVG matches the base byte for byte:
  overlap 100k `acbc4d6e`, influence 100k `9d03ba52`, clustered influence 1m `ab05fb42`, balance
  P = 5,000 `6495732d`, curve 100k `12ec0d32`, zipper 1k `c3d3c8b6`. Construction times match the
  acceptance candidates: influence 100k 0.019 s (candidate median 0.021, base 0.032), balance
  P = 5,000 0.41 s (0.34, base 1.46), and overlap 100k 0.092 s, one cold call (0.059, base
  0.109). The incremental peaks also match: influence 100k 6.2 MiB, clustered 1m 37.9 MiB.

## Reverting a component (m8)

Each component is one code commit plus its section of `tests/unit/test_plotting_x106.py`, and
for D components its `LIMITED` row in `test_plotting_result_matrix.py`. Revert that commit, that
test section and that row together. The merged commits (under #686) are: overlap refusals 53c1d2a0 (F4c), influence
179f12cc (F1a, F1c; it also adds `_core.display_limit`, which F2, F3 and F4f use), curve 5b1e843f
(F2), zipper b9a36fbc (F3), balance 1a7443f7 (F4e, F4f), tests and docs cb47e9ec. The influence
memory follow-up is #689.
