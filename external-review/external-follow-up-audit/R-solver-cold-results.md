# X154-F2 · Paired cold solver results at 1,000 × 20

**The historical categorical timeout did not recur.** The categorical process completed in 38.56 s including setup inside the timed process, with 32.639 s in estimation. Integer codes took 19.52 s overall and 13.782 s in estimation. Both previews correctly counted 75 learner fits and 60 paths. Both overstated the length of every final path, extending [EFA-109](../external-follow-up-audit-findings.md#efa-109-the-adaptive-trial-plan-counts-a-full-grid-for-every-final-lasso-path) to 1,000 rows. No separate finding.

## Assignment and provenance

Static review through plans deposit `97ee91a98fd`. The coordinator reconciled the four packets in order, codes on worker 176 before categories on worker 177. The [cold brief](briefs/R-solver-cold.md) assigned one cold call per independent worker from the audit directory.

```bash
REV=418d5715d59ff8f35f7aecdbc266e605ee5564fc
bash briefs/short.sh res-early-solvercodes "$REV" large solvercodes
bash briefs/short.sh res-early-solvercat "$REV" large solvercat
```

The [codes environment](runs/wave-res-early-solvercodes.txt) and [categories environment](runs/wave-res-early-solvercat.txt) agree on library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, cleverly 0.2.11, Debian 12 x86_64, eight CPUs, 31 GiB reported, no swap, Python 3.13.18, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1, psutil 7.2.2, polars 2.1.0, matplotlib 3.11.2 and CatBoost 1.2.10. All six thread variables were one.

Both start manifests match the X154 builder and solver specification at `880616fc8e7a652db32836902ae1c9bfd5c7a03b` (blobs `763961c0f4e95aed4aa24a93921a65f805254569` and `4ff2d2e83881c77d5963326233280b0daf672669`) and E harness at `1ca15c3b195c08bf4dbd2c10f4dee542cc291330`. The wide specification was present in the manifest only. Both used a binary outcome, pooled TrialATE, adaptive CV form, five outer folds, one job, L0, source seed 13 and data and fit seed 0. Only the codes arm overrode the archived categorical encoding. Each transcript records data, build, plan, first learner in fit0, fit completion, report0, resources and completed finish. Both GNU exits and statuses were zero with empty stderr, zero recorded warnings and no sampled children or shared-memory growth.

## Work and clocks

| Measurement | [Integer codes](runs/R-res-early/solvercodes.jsonl) | [Archived categories](runs/R-res-early/solvercat.jsonl) |
|---|---:|---:|
| Input frame bytes | 122,132 | 122,826 |
| Historical and comparison design bytes | 168,000 | 576,000 |
| Widest learner input columns | 21 | 72 |
| Largest learner matrix bytes | 134,400 | 460,800 |
| Planned effect / bias columns before screening, upper bounds | 289 / 578 | 2,627 / 5,254 |
| Plan peak bytes | 25,604,432 | 1,155,150,240 |
| Preview seconds | 0.05347 | 0.05833 |
| Fit wall seconds | 13.78171 | 32.63868 |
| Learner interval union seconds | 0.12444 | 0.12386 |
| Fit less learner union seconds | 13.65727 | 32.51483 |
| Serial path seconds | 12.34523 | 27.11363 |
| Residual after union and paths, seconds | 1.31205 | 5.40120 |
| Report seconds | 0.30302 | 0.29967 |
| Reported experimental pooled ATE | 0.184566 | 0.192194 |

Each preview described ten working-model searches (five selections × two models), the dictionary bounds, a pre-learner memory check and a later check at selected widths. Neither assigned seconds to that work. No explicit memory budget was set and neither call refused. Selected dictionary widths were not logged. Each fit made 75 parent attempts and 75 completed wrapped fits over 50,000 rows plus 90 probability predictions over 30,000 rows, with no plain predictions. All 165 calls came from one worker. The residual includes instrumentation and other work outside the timed learner and path calls. Each one-row report displayed a finite ATE with experimental support and identity interval scale. The structured estimates field was null. The encoding changes the fitted model, so estimate equality is not a control.

### Penalty lengths

The [serial hook](probes/R/res_early.py#L381-L393) records the grid supplied to each path. In each of ten consecutive groups the first five lengths were exactly `100,100,100,100,100`. The sixth lengths below therefore specify all 60 calls in order.

| Arm | All-row lengths in search order | Total grid points |
|---|---|---:|
| [Codes](runs/R-res-early/solvercodes.jsonl#L19) | 1, 1, 1, 1, 1, 1, 1, 1, 1, 1 | 5,010 |
| [Categories](runs/R-res-early/solvercat.jsonl#L19) | 1, 1, 1, 2, 1, 4, 1, 1, 1, 1 | 5,014 |

The [preview](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/atmle_result.py#L1087-L1095) implies 6,000 points. The [solver](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/atmle.py#L2029-L2046) uses only the prefix through the selected index for the all-row call. The [600-row pilots](R-res-early-pilots.md) had 5,031 and 5,014 points respectively. The categorical totals coincide despite different final path sequences. These counts measure supplied penalties, with no implication of equal iterations or cost per penalty. EFA-109 remains a description error below a twofold discrepancy, with no evidence of an estimator error.

## Memory and limits

Sampled tree RSS / PSS in bytes from the final resources record, with the retained snapshot from the fit record. The two metrics can peak at different times.

| Phase | Codes | Categories |
|---|---:|---:|
| Data peak | 268,296,192 / 267,075,584 | 269,893,632 / 267,392,000 |
| Plan peak and first learner | 268,296,192 / 268,115,968 | 269,893,632 / 269,378,560 |
| Fit peak | 290,471,936 / 287,264,768 | 359,858,176 / 358,542,336 |
| Held after fit | 279,977,984 / 276,783,104 | 308,846,592 / 305,705,984 |
| Report peak | 312,373,248 / 310,274,048 | 343,367,680 / 341,126,144 |
| Whole sampled peak | 312,373,248 / 310,274,048 | 359,858,176 / 358,542,336 |
| Maximum process VMS bytes | 2,180,173,824 | 2,212,741,120 |
| GNU maximum RSS KiB | [305,312](runs/R-res-early/solvercodes.time) | [390,416](runs/R-res-early/solvercat.time) |

RSS at data exit and pre-fit coincided. Sampled fit rises were 22,175,744 and 89,964,544 bytes, both below the respective plan figures. The categorical GNU high-water mark exceeds the sampled peak, illustrating that short allocations can escape 50 ms sampling. GNU does not localize that peak. Neither the comparison with predicted working memory nor a large ratio against the narrow learner design establishes guard calibration or simultaneous copies. No resource stop occurred under the 24 GiB address ceiling or 2,400 s cap. Both arms stayed within the brief's scheduling projections.

Only the categorical case matches the [historical 2,400 s stop](../library-audit-2026-12-06/findings/X154-F2.md). Its current cold overhead is below the old two-minute threshold. Paths still account for most of the fit time. The integer variant is separate from the old numeric-only comparison. These observations do not explain the earlier timeout, establish warm performance or a scaling exponent, test wider X154-F1 admission, or price a default learner stack.
