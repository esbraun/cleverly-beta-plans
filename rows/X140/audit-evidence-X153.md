# X140 audit evidence from X153 (point C-TMLE and DR-TMLE)

X153 audited `CollaborativeTMLEMethod` and `DRTMLEMethod` at cleverly-tmle `952a8ccf` and
`5535a74b` (cloud, 4 cores, 15 GB). The X140 scope's point C-TMLE chokepoint ("greedy
C-TMLE p(p+1)/2 fits per branch and unbounded cache") reproduces. The cache is a blocker,
X153-F1, fixed in the X153 row because the fix is exact and small; the greedy search's time is
X153-F2 (a cost statement) and stays X140's to speed up. Probes and records:
[`rows/X153/probes/`](../X153/probes/) and [`scale/records/`](../X153/probes/scale/records/).

## Fit counts (`planned_fits`, exact unless marked)

Point law of the X145 harness, n = 100k, L0, default 5 outer folds, 5 selection folds.

| p | greedy (default) | greedy, in sample | ordered | lasso | oat | DR-TMLE (upper bound) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 1,579,775 | 1,011,056 | 17,775 | 25 | 40 | 3,170 |
| 300 | 13,820,675 | 8,845,232 | 52,575 | 25 | 40 | 3,170 |

Greedy is p(p+1)/2 + 1 mechanism fits per branch, (selection_folds + 1) branches per outer fold.
The counts were exact against spy learners at small p (`p02`, `smoke-greedy`: 40,912 planned and
counted at n 2,000, p 20, 174 s, 0.58 GB). The ordered count includes the logistic preorder's
own fits, which the harness learner log does not see (8,900 L0 fits counted).

## R0 cells (n 100k, p 100, L0)

| cell | status | wall | learner s | overhead s | peak above input | estimate (truth 0.1360) |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| greedy, in sample | stopped at 12.9 GB after 9.5 min, 4,611 fits | (about 33 h projected) | | | 12.2 GB, linear | |
| greedy, default cross-fitted | timed out at 30 min, 38,455 fits (2.4%) | (about 20 h projected) | | | 11.6 GB, rising | |
| ordered, cross-fitted | completed | 1,326 s | 391 | 935 | 10.8 GB (37.9 designs) | 0.1573, plug-in interval |
| DR-TMLE, foldwise (default) | completed, warm n = 2 | 53 s | 13.5 | 39.4 | 0.51 GB (1.8 designs) | 0.1627, supported |
| DR-TMLE, pooled | completed | 47 s | 29 | 18 | 0.30 GB (1.0 design) | 0.1627, supported |

- The memory growth is `_Selector._cache` (X153-F1): one (n, 2) array per candidate set, never
  evicted; `p06_greedy_cache.py` counts the entries (n 20k, p 40: 821 entries, 263 MB, 272 hits
  in 5,198 lookups).
- Greedy rate: about 8.4 mechanism fits/s at R0 with L0, falling as sets widen. Ordered: 935 s
  of its 1,326 s is library time, mostly one targeting solve and one loss per candidate
  (about 0.1 s each at n 100k).
- DR-TMLE: 1,010 fits per fit, about 100 times a plain cross-fitted TMLE's 10, inside the
  stated upper bound; library overhead 39 s. Pooled ran to its bound (3,080). Neither cost is
  a chokepoint at R0; with L1 the fit count, not the library, sets the time.
- Both estimates miss the truth because L0 sees 5 of the 100 columns (both nuisances wrong by
  design of the cost learner); this is not a correctness reading.

## For X140's comparison plan

- After X153-F1, memory is O(p n) per branch; the time is the search. The candidate solves of one
  step are independent (warm start from the current fit; batch them), and the mechanism fits of
  one step share all but one column.
- R1 (CatBoost) was not run for greedy: at about 1.58M fits it is weeks. X140 should confirm the
  1M x 500 picture with `ordered`/`lasso` as the practical wide-p strategies.
