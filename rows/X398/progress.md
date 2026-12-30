# X398 progress

## Current state

- State: reading studies.
- Branches: `claude/project-thread-6rtcm8` in both repos.
- Open PRs: the plans PR that opens the row.
- Running jobs: paired fits in the row's cloud session (scratch only).
- Open decisions: none.
- Next step: finish the reading of the reachable studies ([reach.py](evidence/reach.py), [cmp.py](evidence/cmp.py)), then the cleverly-tmle PR with the ledger rows.
- Agreed: this row adds X337 to the ledger row of `few-cluster-longitudinal-designs`. X353 changes only its own part of that row and measures the 177 static floors in full.

## Findings

**Why the screen missed it.** X337's screen takes a study's fits from its `generate_property_rows`. This study's property module has none: its
property phase runs through `run_shard`. The screen wrote that down in the study's stamp ("module ... has no attribute 'generate_property_rows'"), fitted
25 draws of the one comparison cell, `ate_regimen[rule vs never]` of `k2_l2_censored_end` at 10 clusters, saw no move, and reported a clean result. Its list of
missed cells reads `property-replicates.parquet`, which this study does not have either, so it stayed empty. `few-cluster-point-estimands` and
`few-cluster-longitudinal-msm` have the same shape.

**`few-cluster-longitudinal-designs` moved.** The first 10 committed draws of all 30 designs, both size laws and 6, 8, 12, 20 and 39 clusters, fitted at `0bee25ff` and
at the merge `15be3f69` with the same packages ([fc.py](evidence/fc.py), [reading](evidence/fcan.out)). All 320,760 matched committed rows are equal before the
merge ([basecheck.py](evidence/basecheck.py)). After it 126,688 of 409,526 estimates differ, by up to .51. At or above the shipped floors 14% of the estimates move, 17 of 180,528
intervals change whether they cover (net 5 fewer), none is newly withheld, and the mean standard error of each floor entry stays within .15%.

**Floors left uncovered.** Of the 470 shipped entries below 40, X385 puts 281 at 40 and X353 measures the 177 static ones. Left: the 12 coefficients of the continuous
designs in `few-cluster-longitudinal-msm`.

**`few-cluster-longitudinal-msm` moved too.** Same reading at 8 clusters for all designs, and at all five counts for the two continuous designs
([msmpair.py](evidence/msmpair.py), [reading](evidence/msmpair.out)). All 16,448 matched committed estimates are equal before the merge; their standard errors differ,
because of X319. After the merge 13,335 of 29,928 estimates differ. At or above the floors 719 of 13,700 move, by at most .0018 standard errors, and no interval changes whether it
covers. On the continuous designs 30 of 6,000 move, by at most .0003 standard errors, and the standard errors stay within .02%, so X337 gives no doubt about their 12 floors. The study
is in `reruns-pending.md` already, whose row names X319 alone and says that no estimate moves.

**How the other studies are read.** `reach.py` ranks the committed draws of each cell by estimate and standard error and fits the extremes at the merge, recording how near any
prediction in targeting comes to 0 or 1. The old limit acts only below .0005. Draws that come below .002, and five others a study, are fitted before the merge too. So far no draw that
stays above .0005 moved.

**Interim, other studies.** 21 of 127 moved, all but one by a shift too small to change a verdict. `learned-rule-fold-covariance` (gated): the merge withholds the interval
(`separated_score_plugin`) in about 1% of draws: 19 of 2,300 at 500 rows, and a few in the strata and levels cells. The study's runner raises on such a draw, so a rerun would
stop. The committed draws nearest an end of the range did not show the strata and levels cells, so a wider reading of up to 50 ordinary draws of every cell of every study runs
now ([widesel.py](evidence/widesel.py)).

## Log

One dated entry per step, newest last.

- 2026-12-30: row opened.
- 2026-12-30: cause of the miss found in the screen's archive (`claude/project-thread-shyx50-ckpt` at `38318610`).
- 2026-12-30: the paired reading of the designs study is done; X353, X385 and the independent-review thread are told.
- 2026-12-30: the working-model study read; 97 of 127 other studies fitted at the merge.
- 2026-12-30: up to 300 ordinary draws of each near cell, and a wider reading of every study, running in the cloud session (scratch only).
