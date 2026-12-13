# X137 parts 2b + 2c: evidence (X168-F5 residuals a, b, c)

Runs: plans branch `claude/x137-ladder-2bc` (copied here as `ladder-2bc/` and `eq-2bc/`), brief
`brief-ladder-2bc.md`. Base cleverly-tmle 9bd704f0 (part 2a), candidate be451029 (2a + 2b + 2c).
RSS peak above the plan stage; one design = 8 n (p + 1) bytes; records from `retained.json`.

## Node-wise cells (designs; line per Eric 12-09: 8 + retained records, hazard + 4 n x T x L x J)

| cell | base | cand | records | line (8 + records) | verdict |
| --- | ---: | ---: | ---: | ---: | --- |
| hazard 100k x 100 | 11.36 | 5.14 | 3.21 | 11.21 | met |
| hazard 300k x 100 | 10.95 | 4.60 | 3.21 | 11.21 | met |
| hazard 100k x 20 | 55.64 | 22.25 | 15.43 | 23.43 | met |
| hazard 300k x 20 | 52.22 | 21.39 | 15.43 | 23.43 | met |
| iterated mean 100k x 100 | 9.82 | 9.22 | 6.82 | 14.82 | met |
| iterated mean 300k x 100 | 9.08 | 8.27 | 6.82 | 14.82 | met |
| iterated mean 100k x 20 | 39.33 | 35.78 | 32.78 | 40.78 | met |
| iterated mean 300k x 20 | 36.92 | 33.14 | 32.78 | 40.78 | met |

Hazard cells meet the stricter 8 + records line without the walk-floor allowance.

## Pooled cells

All 10 pooled cells (both models, cross-fitted 30k/100k, one fold 10k/30k/100k) at or below base
(iterated mean cross-fitted 30k 22.85 -> 23.21 designs, noise). R0 3 GB line met (largest 1.72 GB
at 100k). M_train from the learner logs (largest single learner fit, rows x cols x 8 B): 0.893 GB
cross-fitted and 0.991 GB one fold at 100k, so 8.93 and 9.91 GB at 1M.

## Extrapolations to 1M x 100 (linear in n from the two largest cells, not runs)

| fit | base | cand | line | verdict |
| --- | ---: | ---: | ---: | --- |
| node-wise hazard (100k, 300k) | 8.7 GB | 3.6 GB | 8.0 GB | met (residual a closed) |
| node-wise iterated mean (100k, 300k) | 7.1 GB | 6.4 GB | 8.0 GB | met (residual a closed) |
| pooled hazard, cross-fitted (30k, 100k) | 15.1 GB | 14.9 GB | 8 + 8.9 GB | met (b) |
| pooled iterated mean, cross-fitted (30k, 100k) | 17.7 GB | 16.6 GB | 8 + 8.9 GB | met narrowly (b) |
| pooled hazard, one fold (30k, 100k) | 22.1 GB | 15.5 GB | 8 + 9.9 GB | met (residual c closed) |
| pooled iterated mean, one fold (30k, 100k) | 23.8 GB | 16.5 GB | 8 + 9.9 GB | met (residual c closed) |

## Equivalence

10 canonical hazard and point-survival studies (10 replicates) and 7 properties modules (budget
3), base vs candidate: `eq-2bc/compare.json` 17/17 bitwise, regenerate=false. No study regenerates.
