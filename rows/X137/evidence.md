# X137 part 1 evidence: survival fit memory (X168-F5)

Code: cleverly-tmle PR #1026 (branch `claude/project-thread-4ejr6p`). Before is b8768726 (main
before the change); after is the PR's code: the ladder's after side ran 4cced0c5 for lanes A
and B, and the final code for lane C. The later commits change the guard's prediction, docs and
tests, not what a fit allocates. X145 harness (`external-review/library-audit-2026-12-06`),
X168's survival route: `TimeToEvent` with 20 intervals, one cause, binary treatment,
`RegimeContrast` at grid times 5, 10, 15 and 20, L0 learners, one worker unless named. Peak is
the RSS (PSS) of the fit process above the loaded data, the largest of the warm fits; a design
is the n x 101 float64 matrix (80.8 MB at 100k x 100). Before and after alternate cell by cell
(`cal/ladder-drive.py`). Records: `ladder/{before,after}/<cell>/record.json`; summary
`cal/ladder-summary.py`. Every cell that finished on both sides returned byte-equal estimates.

## Cells

| cell | before | after | estimates | line (audit section 4) | verdict |
| --- | --- | --- | --- | --- | --- |
| iterated mean R0 (100k x 100) | 1.04 GB, 12.9 designs | 0.96 GB, 11.9 | equal | 8 designs | breach, residual (a) |
| hazard R0 | 1.15 GB, 14.2 | 0.91 GB, 11.2 | equal | 8 designs | breach, residual (a) |
| iterated mean 10k / 30k | 16.2 / 13.7 | 14.8 / 12.7 | equal | 8 designs | breach, residual (a) |
| hazard 10k / 30k | 17.3 / 15.3 | 12.5 / 12.0 | equal | 8 designs | breach, residual (a) |
| iterated mean 300k | 2.52 GB, 10.4 | 2.71 GB, 11.2 | equal | 8 designs | breach, residual (a) |
| hazard 300k | 3.40 GB, 14.0 | 2.68 GB, 11.0 | equal | 8 designs | breach, residual (a) |
| iterated mean p 20 (100k) | 0.66 GB, 39.3 | 0.66 GB, 39.2 | equal | 8 designs | breach, residual (a) |
| hazard p 20 | 1.18 GB, 70.1 | 0.91 GB, 54.0 | equal | 8 designs | breach, residual (a) |
| iterated mean p 300 | 1.77 GB, 7.3 | 1.83 GB, 7.6 | equal | 8 designs | met |
| hazard p 300 | 1.95 GB, 8.1 | 1.75 GB, 7.3 | equal | 8 designs | met (breached before) |
| pooled iterated mean R0 | 7.25 GB, 89.8 | 1.78 GB, 22.0 | equal | 3 GB at R0 | met (breached before) |
| pooled hazard R0 | 9.88 GB, 122.2 | 1.67 GB, 20.6 | equal | 3 GB at R0 | met (breached before) |
| pooled iterated mean 10k / 30k | 92.4 / 92.1 | 32.1 / 25.6 | equal | (n ladder for 1M) | see 1M |
| pooled hazard 10k / 30k | 122.7 / 116.5 | 28.8 / 23.3 | equal | (n ladder for 1M) | see 1M |
| pooled, one fold, iterated mean 10k / 30k / 100k | 77.9 / 78.3 / 86.0 (6.95 GB) | 23.9 / 31.7 / 29.4 (2.37 GB) | equal | (n ladder for 1M) | see 1M |
| pooled, one fold, hazard 10k / 30k / 100k | 119.2 / 126.7 / 122.0 (9.86 GB) | 32.9 / 29.3 / 27.6 (2.23 GB) | equal | (n ladder for 1M) | see 1M |
| pooled hazard, 8 intervals (100k x 100) | 4.02 GB, 49.8 | 1.10 GB, 13.7 | equal | 3 GB at R0 size | met (breached before) |
| pooled iterated mean, `n_jobs=4` (100k x 100) | killed by the machine at 10.8 GB | 5.88 GB, 72.7 | after only | 8 GB + M_train per worker | met (before ran out of memory on 15 GB) |

## Extrapolations to 1M x 100 (linear in n, not runs)

| fit | from | after | line | verdict |
| --- | --- | --- | --- | --- |
| node-wise iterated mean | 100k, 300k | 8.8 GB | 8 GB | breach, residual (a) |
| node-wise hazard | 100k, 300k | 8.9 GB | 8 GB | breach, residual (a) (11.4 GB before) |
| pooled iterated mean, cross-fitted | 30k, 100k | 16.7 GB | 8 GB + M_train (about 9 GB) | met narrowly, residual (b) |
| pooled hazard, cross-fitted | 30k, 100k | 16.0 GB | 8 GB + M_train | met narrowly, residual (b) |
| pooled iterated mean, one fold | 30k, 100k | 22.9 GB | 8 GB + M_train | breach, residual (c) |
| pooled hazard, one fold | 30k, 100k | 21.8 GB | 8 GB + M_train | breach, residual (c) |

Before the change the pooled fits scaled in proportion to n from about 90 to 120 designs, past
70 GB at 1M (X168-F5).

## Guard

`implementation-review-4.md` holds the guard's prediction over peak before and after. Pooled
predictions now read 1.97 (iterated mean) and 2.40 (hazard) times the R0 peak, against 1.52 and
1.63 on main with X168-F6's term (11.01 and 16.05 GB predicted then, 3.51 and 4.00 GB now). Node-wise
predictions are unchanged; the hazard ratio rose from 2.85 to 3.61 at R0 because the peak fell.
No cell that completes within 15 GB is refused at `max_memory_bytes` of 15 GB.

## Time

Warm wall seconds, before -> after (one run each, same machine, alternated): pooled from 4% slower to a third
faster (hazard R0 267.5 -> 234.6, iterated mean R0 195.9 -> 178.8); node-wise iterated mean
within 1% (R0 174.5 -> 175.1); node-wise hazard R0 214.8 -> 233.5 in lane A, before the
contiguous-buffer fix in 4cced0c5. The hazard R0 pilot on the final code, three alternated pairs on an otherwise idle
machine (`cal/pilot-run.sh`, records `pilot/`), median warm wall of three fits each:

| pair | before | after |
| --- | ---: | ---: |
| 1 | 191.8 s | 186.0 s |
| 2 | 195.1 s | 174.4 s |
| 3 | 200.6 s | 193.4 s |

After is faster in every pair (3 to 11%), so the lane A slowdown is gone; all six runs return
byte-equal estimates.

## F5 disposition

X168-F5 is not closed by part 1. The pooled lines are met at R0 and the cross-fitted pooled 1M
line by estimate; the node-wise peaks fall (hazard 14-17 to 11-12.5 designs) but stay over 8.
Residuals, each owned by X137 part 2:

- (a) the flat n x T set of per-node records and walk states (plan section 5, item 1): node-wise
  R0, n and p 20 cells, and the node-wise 1M extrapolation.
- (b) the learner's training matrix M_train in a cross-fitted pooled fit: met by the amended
  line, with little room (16.0 to 16.7 GB against about 17 GB).
- (c) the whole prediction stack of a single-fold pooled fit: breach at 1M (about 22 GB).
