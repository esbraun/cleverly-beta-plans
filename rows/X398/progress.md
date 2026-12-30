# X398 progress

## Current state

- State: reviewed and repaired; cleverly-tmle PR 1376 waits for CI.
- Branches: `claude/project-thread-6rtcm8` in both repos.
- Open PRs: the plans PR that opens the row.
- Running jobs: none.
- Open decisions: none.
- Next step: merge PR 1376 when CI is green, then close the row.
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

**How the other studies are read.** `reach.py` fits committed draws at the merge and records how near any prediction in targeting comes to 0 or 1; the old limit
acts only below .0005. Three readings: the extreme draws of each cell; up to 300 ordinary draws of each cell that came near; up to 50 ordinary draws of every cell. Draws that
came near were fitted before the merge too. No draw that stayed above .0005 moved (1,280 fitted at both versions).

**What moved.** 25 of the 127 other studies, and the two above. `few-cluster-point-estimands` had its record already; the other 26 get one in the cleverly-tmle change.

| study | draws fitted at both | moved | largest shift (SE) | coverage changes | could a label, floor or gate change | rerun, CPU-h |
| --- | --- | --- | --- | --- | --- | --- |
| few-cluster-longitudinal-designs | 409,526 estimates | 126,688 | 11.8 | 361 | a floor that passed close to its limit; X353 and X385 settle the entries below 40 | 2,054 |
| few-cluster-longitudinal-msm | 29,928 estimates | 13,335 | 2.4 | 519 | none seen at or above a floor; its rerun is pending for X319 | 786 |
| band-t-reference | 307 | 2 | 6.8e-05 | 0 | no | 12.8 |
| band-t-reference-held-out | 308 | 2 | 2.7e-05 | 0 | no | 0.6 |
| canonical-ctmle-sequences | 308 | 1 | 1.8e-06 | 0 | no | 8.2 |
| canonical-ltmle | 1,565 | 53 | 2.7e-06 | 0 | no | 0.7 |
| canonical-multi-arm-ctmle-selector | 314 | 46 | 4 | 4 | no: the cell is red already | 9.8 |
| canonical-stratified-tmle | 309 | 2 | 0.00028 | 0 | no | 0.8 |
| cde-tmle | 306 | 1 | 3.5e-05 | 0 | no | 0.5 |
| clustered-arm-reference | 1,541 | 91 | 0.0026 | 0 | no | 28.8 |
| clustered-unequal-cvtmle | 317 | 3 | 6.6e-07 | 0 | no | 1.9 |
| composite-missing-drtmle | 305 | 2 | 0.0078 | 0 | no | 23.1 |
| ctmle-oat-per-arm-parametric-crossfit | 922 | 2 | 0.00096 | 0 | no | 7.3 |
| few-cluster-cross-fitted-ltmle | 1,568 | 16 | 2.6e-06 | 0 | no | 0.6 |
| few-cluster-point-estimands | 18 | 7 | 0.00027 | 0 | no | recorded before this row |
| fold-evaluated-strata | 306 | 1 | 0.018 | 0 | no | 3.0 |
| in-sample-design-width | 646 | 1 | 7.1e-08 | 0 | no | 19.1 |
| learned-rule-fold-covariance | 310 | 7 | withheld only | 0 | no label; the gate only if a withheld interval counts as a miss | 92.0 |
| learned-rule-optimal-regret | 9 | 4 | withheld only | 0 | no: diagnostic cells | 36.8 |
| learned-rule-ovb-limits | 345 | 2 | 6e-07 | 0 | no | 17.6 |
| mediation-incremental | 6,511 | 74 | 0.18 | 0 | no | 30.6 |
| missingness-tilt-inference | 661 | 3 | 1.1e-05 | 0 | no | 4.3 |
| mtp-policy-variance | 202 | 5 | 6.9e-06 | 0 | no | 193.5 |
| omitted-variable-bound-plugin-se | 1,218 | 25 | 0.00012 | 0 | no | 15.0 |
| refuter-calibration-longitudinal | 612 | 17 | 1.5e-05 | 0 | no | 0.1 |
| riesz-weak-overlap | 310 | 25 | 0.025 | 0 | no | 11.1 |
| two-phase-tmle-small | 24 | 5 | 1.8e-05 | 0 | no | 6.4 |

Costs are the mean fit time of the sampled draws times the committed draws, except the first two, which are the timings of the run.

**`learned-rule-fold-covariance`.** The merge withholds the interval (`separated_score_plugin`) in 36 of 600 `fold_targeting` draws, 12 of 600 `levels`, 9 of 600 `strata` and
19 of 2,300 draws at 500 rows. The committed intervals of those draws covered at about the rate of the rest ([cond.py](evidence/cond.py)). Counted as misses they would bring the first three
below .92. The study's runner raises on a withheld interval, so a rerun would stop. `learned-rule-optimal-regret` has the same runner rule (4 of 328 draws of diagnostic cells).

**A defect of X341, not of X337.** `RefutationResult.configuration` now holds `uncounted_models`, a `frozenset`, and the property runners of `refuter-calibration-longitudinal`,
`refuter-calibration-band` and `refuter-sampled` call `json.dumps` on it. They stop with a `TypeError` at both versions, so none of the three can rerun. They were read here with a
JSON encoder that sorts a set. [X405](../X405/scope.md) owns it, and the runners of the two learned-rule studies above.

**Records outside the registry.** None moved ([extra.py](evidence/extra.py)). `long-horizon-ltmle-parity` and `long-horizon-lmtp-parity`: the first 300 draws of all four scenarios are equal at both
versions. `hte3_ep`: two draws of each of its 16 cells, and 21 of `C6`, whose predictions come within 1e-6 of an end, give the same curve at all 20,000 points. The three refuter studies: no draw of `refuter-sampled` (475) or
`refuter-calibration-band` (63) comes nearer than .01 to an end.

**A withheld interval with no prediction near an end.** The review named this gap: the change also asks whether the targeting score has a finite solution. 661 draws that the near rule had
left out, those with a missing number and a sample of those with no reading, were fitted before the merge too. None moved.

**Not settled.** Only 40 near draws a study were paired for `learned-rule-arms` in the wide reading, beside its 900 ordinary ones. The slowest studies (`ep-crr`,
`ep-outcome-types`, `learned-rule-ep`, `learned-rule-ep-declared`) have at most 25 ordinary draws a cell, some three, so a change that touches a few percent of their draws could be missed. In every
study read, a change in fewer than about 1 in 50 draws of a cell can be missed too. 53 `structural-nested-mean` draws of cross-fits with 2 folds are refused at both versions.

**A lesson.** Extreme draws did not show the `strata`, `levels` and `fold_targeting` cells; ordinary draws did. A screen must show that it fitted the cells a gate or floor rests on, on
ordinary draws too.

## Answers to the independent review

The [review](independent-review.md) read `049eac1e`: 0 blockers, 5 major, 2 minor. All seven hold and are repaired in PR 1376.

| finding | answer |
| --- | --- |
| 1, learned-rule fold covariance | The page calls the coverage of the shown intervals a projection, says that the runner cannot complete, and that a rerun must declare how it reads a withheld interval. The flags are in [learned-rule-withheld.csv](evidence/learned-rule-withheld.csv) |
| 3, interior predictions | Stated as an observation in the ledger, with the reason it is no proof; 661 more pairs |
| 4, unsettled evidence | A paragraph in the ledger; the workaround on the refuter page, whose count was also too high (459, not 612); the 25 draws on the `mtp-policy-variance` page |
| 5, test | Compares the full set, without a generator and with one that raises |
| 6, selector | Bias equivalence, 1.0 percent |
| 6, working models | Five counts named |
| 7, writing | Shorter sentences; coverage is of the sampled intervals |

## Log

One dated entry per step, newest last.

- 2026-12-30: row opened.
- 2026-12-30: cause of the miss found in the screen's archive (`claude/project-thread-shyx50-ckpt` at `38318610`).
- 2026-12-30: the paired reading of the designs study is done; X353, X385 and the independent-review thread are told.
- 2026-12-30: the working-model study read; 97 of 127 other studies fitted at the merge.
- 2026-12-30: up to 300 ordinary draws of each near cell, and a wider reading of every study, running in the cloud session (scratch only).
- 2026-12-30: all readings done; the ledger rows and page notes are on the branch in cleverly-tmle, waiting for independent review.
- 2026-12-30: independent review answered; cleverly-tmle PR 1376 opened.
