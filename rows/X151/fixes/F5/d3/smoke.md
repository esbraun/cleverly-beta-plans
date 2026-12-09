# X151-F5 D3 smoke

Run on 2026-12-09. The plans tree was the uncommitted d3/ on top of 921ae073. cleverly-tmle was a
worktree at a8e33bfe, with a venv made by `uv venv --python 3.13` and an editable install with
`[pandas]`. Python 3.13.14, numpy 2.5.5, pandas 3.1.2, scipy 1.18.1, scikit-learn 1.9.1.
`nproc --all` = 4, `OMP_NUM_THREADS=1`. Every smoke used a seed name other than the run's
(`x151-f5-d3-smoke`, `x151-f5-d3-smoke-ctl`), so no run seed was drawn. The unit files stayed in
/tmp and were deleted. This page records what the smoke ran and measured. It reads no result the
run will produce.

## What ran

| run | cells | replicates | outcome |
| --- | --- | --- | --- |
| phase A, `C=1` | all 43 cells | 20 each, units of 10 (860) | 0 errors; 45 s wall on 4 jobs |
| phase A, bootstrap pilot | BOOTis on L0.02_id, L0.02_noid and mix6_noid; BOOTcf on L0.02_id and L0.02_noid | 4 each | 0 errors, 0 failed refits; 200 refits each |
| phase A-SL | SLpre_L0.05_noid (default `TMLE()`) | 1 | 0 errors |
| control check | ct_equal100 | 500 | 0 errors (see "Rule 3" below) |
| `d3_select.py select --smoke` | the 860 + 20 units above | | runs end to end: rules 1-3 at each of the 7 candidates, selection, per-bin table, routed report, label report, pilot, offline readings |
| `d3_select.py detector --smoke --assume-floor 120` | the SLpre unit | | runs. With one rung it now stops with "need two or more rungs" (the run has four) |
| `test_d3_select.py` | | | 15 passed |

The first 3-arm smoke raised "unknown estimand(s) ['ey[0.0]', ...]" because the binary estimand
names were passed to a 3-arm fit. `d3.py` now leaves out `estimands=` for the 3-arm cells. Their
default estimands are `ey[a]` and `ate[a vs 0]`, which `d3cells.ARM3` lists. The rerun had no
errors.

A smoke at 20 replicates a cell cannot resolve the rule. Every bin has fewer than 200 replicates,
so rule 1 has m = 0, and every group has fewer than 400 pooled replicates, so rule 2 is
unresolved. The smoke "selection" was therefore `review@60`, as the code should give on so few
replicates. The synthetic tests exercise the pass, fail, unresolved and none outcomes.

## Timing (CPU-seconds a replicate, from the unit logs)

| fit | measured | plan rev 4 | `d3cells.COST` |
| --- | --- | --- | --- |
| `C=1`, cross-fitted (ladder, mix, smooth, controls) | 0.23-0.28 | 0.57 | 0.24 |
| `C=1`, in-sample (weighted, 3-arm) | 0.12-0.16 | under 0.57 | 0.16 |
| bootstrap, in-sample, 200 refits | 3.8-5.1 | 5.6 | 4.7 |
| bootstrap, cross-fitted, 200 refits | 25.6-34.5 | 28.6 | 29.0 |
| default SuperLearner `TMLE()`, n = 2000 | 155.2 (one fit) | about 150 | 155.0 |

Cost of each phase at these rates (`d3.py plan`):

| phase | units | replicates | CPU-hours | plan rev 4 |
| --- | --- | --- | --- | --- |
| A: 43 `C=1` cells at R = 2000, and the bootstrap pilot | 452 | 89,600 | 22.4 (5.6 `C=1` + 16.9 bootstrap) | about 31 (13.6 + 17) |
| A-SL: count pre-pilot (40) and SL mix6 (300) | 34 | 340 | 14.6 | 14.2 (1.7 + 12.5) |
| B: SL detector, R = 600 | 60 | 600 | 25.8 | about 25 |
| total | | | 62.8 | about 70 |

The `C=1` fits cost less than half of the 0.57 s the plan assumed, which was the probe machine's
figure. The bootstrap and SuperLearner figures match the plan. The plan's 31 and 70 CPU-hours are
upper bounds. At 4 cores a phase A shard of 5.6 CPU-hours takes about 1.4 hours of wall time.

## Library labels at a8e33bfe (report only; the floor rule does not read them)

- The ladder and ATT-ladder cells without `id` read `supported` T02.binary. With `id`, lo 0.01-0.05 and the
  ATT ladder read `supported` T11.stacked, and lo 0.07-0.12 read T10.unweighted (19 of 20 at
  lo 0.07). mix6 reads T02.binary without `id` and T11.stacked with it.
- The smooth and mirror cells read `supported` T02.binary.
- The in-sample weighted cells read `supported` T06. The in-sample 3-arm cells read `supported`
  T08 on every arm mean and contrast, as `lab_w3.txt` reported at f0ae0abd.
- iid_equal100 and ct_equal100 read `experimental` with no row, on every estimand. The reason
  given is "No registered study covers this configuration. Nearest row: T02.binary, differing on
  dependence". That is the library's own reading of the two D2 control laws at this commit. The
  label report shows it, and rule 3 reads κ only.
- On the bootstrap pilot cells the shipped interval reads `supported` (T01.binary in-sample,
  T11.in_sample and T11.stacked with `id`). The bootstrap's own label is `experimental` with
  `interval = percentile`.

## Rule 3: ct_equal100's ATT count is below the plan's figure

Plan rev 4 says the controls' counts are "about 820, so [rule 3] holds for every candidate". On
the fitted bounded propensity that holds for iid_equal100 (20 replicates: κ 743-898 on ATE, EY1
and EY0, and ATT 421-654). It does not hold for ct_equal100. The library is given no `id`, so
treatment assigned by cluster becomes a spread in the fitted `g`. Over 500 smoke replicates
(seed name `x151-f5-d3-smoke-ctl`):

| estimand | κ p1 | κ p5 | κ median | share κ ≥ F at F = 60, 80, 100, 120, 150, 200, 300 |
| --- | --- | --- | --- | --- |
| ATE | 202 | 374 | 714 | 1.000, 1.000, 0.998, 0.998, 0.996, 0.990, 0.970 |
| ATT | 169 | 244 | 534 | 1.000, 1.000, 0.998, 0.996, 0.992, 0.972, 0.902 |
| EY0 | 307 | 482 | 808 | 1.000, 1.000, 1.000, 1.000, 0.998, 0.996, 0.992 |
| EY1 | 254 | 458 | 808 | 1.000, 1.000, 0.998, 0.998, 0.998, 0.994, 0.978 |

At R = 2000, rule 3 holds with margin at F ≤ 120. At F = 150 it sits close to its 0.99 bar on the
ATT (0.992 on 500). It fails at 200 and 300 on the ATT. The rule is unchanged. It is the guard
that a floor must not withdraw `supported` from more than 1% of a control's fits, and here it can
bind. Rev 4.1 corrects the plan's statement and records the consequence. A rule 3 failure at
F = 150 is a real reading, not noise to be waived. At 200 and 300 rule 3 fails, so rule 6 is a
return to review, as the plan already treats it.
