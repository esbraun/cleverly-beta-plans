# X172 audit evidence for X143: `refute()` at scale

Audit row X172 (refutation, row-set and noise tests), measured with the X145 harness on
cleverly-tmle main `7fec4e78`, 4 cloud cores, BLAS on one thread, no other load (records not
flagged `LOADED`). Route: `external-review/library-audit-2026-12-06/evidence/X143/x172/refute_route.py` (the base point TMLE fit runs in
the build stage; each timed stage is one `refute()` call). Data: the harness's `point` family,
binary outcome and treatment, p = 100 (355 encoded columns; design 285 MB at n = 100k). L0 learners;
warm medians of 3 repeats after a cold call. R1 (CatBoost) cells run under the brief
`external-review/library-audit-2026-12-06/evidence/X143/x172/brief-R1.md`; their table is appended when the runner reports.

## Cells

| cell | status | n | p | learner | wall s | learner s | overhead s | peak GB | peak above data, designs | fits counted | planned |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| X172-R0-bootstab | completed | 100000 | 100 | L0 | 80.0 | 16.6 | 63.4 | 1.46 | 1.17 | 400 | 400 |
| X172-R0-default | completed | 100000 | 100 | L0 | 311.7 | 44.4 | 267.3 | 1.46 | 3.24 | 1200 | 1200 |
| X172-R0-fit | completed | 100000 | 100 | L0 | 7.0 | 0.9 | 6.1 | 1.17 | 2.22 | 20 | 20 |
| X172-R0-nco | completed | 100000 | 100 | L0 | 6.8 | 0.9 | 6.0 | 1.18 | 0.21 | 20 | 20 |
| X172-R0-placebo | completed | 100000 | 100 | L0 | 126.5 | 14.5 | 112.0 | 1.18 | 0.23 | 400 | 400 |
| X172-R0-rcc | completed | 100000 | 100 | L0 | 125.2 | 16.4 | 108.7 | 1.45 | 3.10 | 400 | 400 |
| X172-R0-sampled | completed | 100000 | 100 | L0 | 31.8 | 8.9 | 22.9 | 1.17 | 0.68 | 1220 | 1220 |
| X172-R0-subset | completed | 100000 | 100 | L0 | 48.3 | 11.8 | 36.6 | 1.19 | 0.56 | 400 | 400 |
| X172-n10000 | completed | 10000 | 100 | L0 | 16.6 | 5.4 | 11.2 | 0.47 | 2.40 | 1200 | 1200 |
| X172-n30000 | completed | 30000 | 100 | L0 | 67.0 | 13.3 | 53.7 | 0.62 | 1.50 | 1200 | 1200 |
| X172-n300000 | completed | 300000 | 100 | L0 | 916.0 | 118.4 | 797.8 | 3.73 | 2.04 | 1200 | 1200 |

`R0-fit` is the plain point TMLE fit, the per-refit reference. `R0-default` is `refute()`'s
defaults (placebo, random_common_cause, subset; 20 draws each). `R0-sampled` is the defaults with
`sample_limit=20000`. `R0-nco` is the negative-control outcome (a binary control; a continuous one
on this classifier fit is finding X172-F1).

## Readings against the plan's thresholds (section 4)

| measure | reading | verdict |
| --- | --- | --- |
| per-refit cost vs the fit (7.0 s) | default 311.7 / 60 = 5.2 s (0.74x); placebo 6.3 s (0.90x); random_common_cause 6.3 s (0.89x); bootstrap_stability 4.0 s (0.57x); subset 2.4 s (0.34x, 70% rows); negative control 6.8 s (0.97x) | pass (threshold 1.3x) |
| refits against `planned_refits` | every cell: counted learner fits equal the plan (1,200, 400, 1,220, 20) | pass |
| peak memory above the input | at most 3.24 designs (0.92 GB) at R0; the base fit alone holds 2.22; the noise test's hstack adds about one design (3.10) | pass (8 designs, 3 GB) |
| 1M-row extrapolation | 1.75 GB above data at 300k, linear in n: about 5.8 GB at 1M | pass (8 GB) |
| growth of library time with n | overhead 11.2, 53.7, 267.3, 797.8 s at 10k, 30k, 100k, 300k: local slopes 1.43, 1.32, 1.00; the largest rung reads linear | pass (1.3, read at the largest rung) |
| default usability class | R1 default `refute()` (60 refits, 1200 CatBoost fits) took 10,049 s cold (2.8 h); with `sample_limit=20000`, 5,417 s (1.5 h) | slow (1 to 4 h): not a finding; `planned_refits` states the count before the run and `sample_limit` is the cheaper option |

## For X143's chokepoints

- The noise test's hstack is one extra design per draw (3.10 vs 2.22 designs for the fit), not a
  multiple; at 1M x 500 that is one copy of X per draw, which X143's fix "add the noise column
  inside the learner design" would remove.
- The subset draw's row copy does not show at R0 (0.56 designs).
- The `sample_limit` duplicate check holds 0.68 designs at R0, with 20k sampled units.
- Library overhead is 86% of the wall time at L0 for both a fit and a refit (6.1 of 7.0 s): the
  refutation adds no overhead of its own beyond its refits. The fit's overhead belongs to the
  point TMLE rows (X147).

## R1 (CatBoost, L1)

Run by the R1 runner under `external-review/library-audit-2026-12-06/evidence/X143/x172/brief-R1.md`, table committed on plans branch
`claude/x172-r1-runner` at 9d94700a (`rows/X172/scale/R1-table.md` on that branch). Both cells completed with no
`LOADED` flag. Each cold call passed the harness's 1800 s warm limit, so neither got warm
repeats; the harness table prints its warm-median columns as "-", and the wall below comes from
the cold fit's start and end markers. The overhead split is read from R0, as the harness design
says for cells this long.

| cell | n x p | wall (cold) | fits counted / planned | peak GB |
| --- | --- | --- | --- | --- |
| default (placebo, noise, subset, bootstrap stability) | 100,000 x 100 | 10,049 s (2.8 h) | 1,200 / 1,200 | 1.76 |
| `sample_limit=20000` | 100,000 x 100 | 5,417 s (1.5 h) | 1,220 / 1,220 | 1.47 |

Readings:

- Per-refit cost: 10,049 s over 60 refits is about 167 s a refit, against about 200 s for the
  base build (data plus the fit), so a refit costs at most about 0.85x the fit. Pass (1.3x).
- Counts equal the plan in both cells. Pass.
- Peak memory 1.76 GB with CatBoost in the process. Pass (3 GB).
- Usability class of the default: slow (1 to 4 h). Not a finding: the cost is intrinsic to 60
  refits of a 20-fit TMLE, `planned_refits` reports the count before the run, and `sample_limit`
  (and fewer draws) are the documented cheaper options.
