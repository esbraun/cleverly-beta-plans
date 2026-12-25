# X140 audit evidence from X169 (survival C-TMLE)

X169 audited `SurvivalCTMLE` at cleverly-tmle `4b50873d` (cloud, 4 cores, 16 GB, one thread
per BLAS). The X140 scope's SurvivalCTMLE chokepoint reproduces, and it is worse at 100k x 100
than its 2p^2 count suggests, because each solve also grows with n. Section 7 of the audit plan
makes the two threshold breaches audit findings too: X169-F1 (time) and X169-F2 (memory), both
with fix-table entries. Probes: [`external-review/library-audit-2026-12-06/evidence/X140/X169-probes/`](X169-probes/) (moved from rows/X169 when X169 closed).

## Selection cost (X169-F1)

Greedy selection over M = 2w + 1 moves (w baseline covariates) runs exactly M(M + 1)/2 + 1
candidate pairs per path. There are arms x horizons x (selection folds + 1) paths, with 5
selection folds and every node as a horizon by default. Probe `p01_cost.py`, two arms, one
horizon unless stated:

| n | w | horizons | pairs per path | targeting solves (all paths) | wall s | `planned_fits` |
| ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 2,000 | 5 | 10 | 121 | 1,764 | 99.6 | 1 |
| 2,000 | 5 | 5, 10 | 121 | 3,376 | 173.1 | 1 |
| 2,000 | 10 | 10 | 232 | 3,093 | 177.9 | 1 |
| 2,000 | 20 | 10 | 862 | 10,763 | 668.2 | 1 |
| 8,000 | 5 | 10 | 121 | 1,765 | 391.9 | 1 |

Each solve costs about 57 ms at n 2,000 and 222 ms at n 8,000, linear in n. A profile at
n 2,000 puts 56% of the time in targeting solves and 40% in candidate builds. Extrapolated to
R0 (n 100k, w 100, M 201): 20,302 pairs per path at about 2.8 s a solve is about 7.9 days per
horizon and about 158 days at the default 20 horizons. The n 10k rung gives about 21 h per
horizon.

R0 harness cell `X169-ctmle-R0-probe` (30 min budget): timed out at 30 min (status `timed_out`, last stage `fit0`, exit -9). Learner calls ended 20 s in, then 29.6 min of greedy selection without finishing. Peak RSS 2.33 GB, baseline 0.50 GB, design 81 MB. Summary: external-review/library-audit-2026-12-06/evidence/X140/X169-probes/scale/R0-probe-record.md.

## g2 censoring-candidate memory (X169-F2)

The censoring fit pools every node with node indicators. `_newton` stacks the design blocks,
then copies the active columns and builds a weighted information matrix. Probe
`p04_g2_memory.py`, one full-set fit, peak RSS above the start:

| n | at-risk rows | one stack copy GB | wall s | peak above start GB | stack copies |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 10,000 | 121,407 | 0.12 | 4.6 | 0.52 | 4.3 |
| 30,000 | 364,888 | 0.35 | 16.2 | 1.57 | 4.5 |
| 100,000 | 1,213,938 | 1.17 | 55.3 | 5.24 | 4.5 |

The 100k cell breaches the 3 GB line at R0; extrapolated to 1M it is about 52 GB against the
pooled line of 8 GB + M_train (19.7 GB here). `_retention_guard = False` and
`max_memory_bytes=` is refused, so nothing stops the fit first.

## What is bounded

The selection cache (`_Mechanisms`) keeps only the `_g1` and `_g2` coefficient fits, so it grows
with the number of distinct candidates times their coefficients, not with n. X106 part J's bound
holds; the cache is not a chokepoint.

## For X140

- Exact fixes: a single preallocated stack in `_newton` (X169-F2 plan), warm starts and batched
  candidate solves (X140 scope), both the same optimum within tolerance.
- The quadratic search is the analysis. X169-F1 states its cost before it runs and names the
  cheaper estimators; making the search itself cheaper (screening, a capped path) is an analysis
  change for Eric under X140.

## Selection price (X169-F1 items 2-3, cleverly-tmle #1205)

`planned_fits` now prices the selection as serial work from three calibrated single-core terms
(`cleverly/longitudinal/_selection_cost.py`): solve `c (nT)^a`, build `c (nTL)^a (1 + beta k2)`,
Newton `c rows^a k^b`. At R0 (harness law, 20 horizons, 10 outer folds) it states about 12,000
core-hours (4,500 to 63,000); builds are the largest term there, not solves. The calibration
timings and fit are at the plans commit `archive/INDEX.md` gives for X169
(`rows/X169/fixes/F1/calibration/`). A cheaper search X140 proposes can be priced with the same terms.
