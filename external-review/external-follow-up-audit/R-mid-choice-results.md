# R · Mid-choice resource checks for collaborative survival TMLE

**Both historical mechanisms were checked at their named sizes.** The current preview separates collaborative search from the outcome learner, and the 100k fit warned before training. The original small search reproduced the historical targeting count exactly. The largest full-term censoring candidate stayed below the old 3 GB line. The 100k search itself never ran. The second small fit changed horizon location only, leaving the requested horizon-count variant open. No new library finding follows.

## Scope and receipts

I reviewed [the brief](briefs/R-res-mid.md#fixed-inputs-and-gates), [inventory](R-scale.md), [fixed driver](probes/R/res_mid_fixed.py#L63-L108), source and [deposits](runs/R-res-mid/) through `552fcae39ea1fa5b9098ea0f0b3688b38ac89d91`. The coordinator verified eight transfers. This was a static read without new measurements or an independent inspection of private transfers.

The [environment](runs/wave-rmid-choice-a.txt) pins library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` and plans `251857bbd2d5599d0267abddac1e5afbc23a1aac`. Debian 12, Python 3.13.18, eight CPUs, 31 GiB reported, no swap and six one-thread settings. The [preflight](runs/R-res-mid/check-rmid-choice-a.jsonl) identifies the four harness blobs at `1ca15c3b195c08bf4dbd2c10f4dee542cc291330` and both probes at `579b79c8eb1e24bb0e1f2115a9c87e05c73381c0`. Three native pools reported one thread each. The nine-design control registered 9.003662 units and the Newton counter registered all three planted entries.

All seven command records had zero status and GNU time exit, empty stderr, a live sampler at exit and a completion line. The mixed JSON and historical stdout contain no hidden exception. One intentional stop was required. The sampler saw no descendant, up to three OS threads in the preflight and mechanism probes and six in the completed searches. OS thread counts do not establish active parallelism.

| Record | Result | Process seconds / cap | GNU peak KiB | Whole-process peak bytes |
|---|---|---:|---:|---:|
| [Control](runs/R-res-mid/check-rmid-choice-a.jsonl) | Passed | 5.81 / 90 | 402,840 | 412,508,160 |
| [search](runs/R-res-mid/search.jsonl) | Stopped at fit body | 8.27 / 90 | 569,860 | 583,536,640 |
| [g10](runs/R-res-mid/g10.jsonl) | g2 then g1 | 7.90 / 90 | 333,524 | 341,528,576 |
| [g30](runs/R-res-mid/g30.jsonl) | g2 then g1 | 14.42 / 150 | 481,708 | 493,268,992 |
| [g100](runs/R-res-mid/g100.jsonl) | g2 then g1 | 35.43 / 270 | 905,328 | 927,055,872 |
| [h10](runs/R-res-mid/h10.jsonl) | Two arm records | 539.18 / 1,150 | 352,336 | 360,792,064 |
| [h5](runs/R-res-mid/h5.jsonl) | Two arm records | 549.41 / 1,000 | 347,256 | 354,308,096 |

The [harness law](../library-audit-2026-12-06/harness/data.py) uses 20 discrete intervals, seed 0, binary baseline treatment and categorical codes. The archived calls use 200,000 auxiliary truth draws for p01 and 2,000 for p04. Their generation contributes to the process readings. No truth comparison, learner-time subtraction, warm median, growth rate or extrapolation is based on this packet.

## X169-F1 · Search count and advance cost disclosure

[The original finding](../library-audit-2026-12-06/findings/X169-F1.md) at `4b50873d` concerned a preview that exposed only the initial hazard learner despite an expensive serial search, with no adequate advance warning or cheaper option. The historical 2,000 × 20 single-horizon call took 668.2 s and reported 10,763 targeting solves. The days at R0 were extrapolations. A separate R0 harness call timed out before completing the path.

[Archived p01](https://github.com/esbraun/cleverly-beta-plans/blob/579b79c8eb1e24bb0e1f2115a9c87e05c73381c0/rows/X169/probes/p01_cost.py) uses the study API with `CollaborativeTMLEMethod()`, a pooled initial hazard, `LogisticRegression(max_iter=1000)` and no outer cross-fit. It passes this logistic learner directly. The five-column harness L0 restriction does not apply. It explicitly names the full grid for `all`. Neither the study's usual ten outer folds nor a node-wise initial hazard was measured.

**Reading the count.** Each preview still gives one exact top-level learner fit. Its separate [search record](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/collaborative.py#L2471-L2538) prices the internal work. With w covariates, M = 2w + 1 moves give 1 + M(M + 1)/2 distinct pairs per path. A step may restart once, giving up to 1 + M(M + 1) targeting solves. There are two arms times the number of horizons times six paths (full data and five selection folds). The historical disposition's suggestion that pairs equal solves is too strong. Even its measured examples show extra solves.

| Planned work | 100k × 100, all 20 horizons | 2k × 20, either single horizon |
|---|---:|---:|
| Moves / paths | 201 / 240 | 41 / 12 |
| Pairs per path | 20,302 | 862 |
| Total distinct pairs counted across paths | 4,872,480 | 10,344 |
| Targeting solves | 4,872,480–9,744,720 | 10,344–20,676 |
| Treatment Newton fits | 30,300–1,188,600 | 1,260–2,400 |
| Censoring Newton fits | 30,912–1,212,612 | 1,392–2,652 |

Models are cached by branch and term set. For w = 20 the treatment path needs 210 nonempty sets and shares at least the 20 singletons. The empty treatment set uses a weighted share. Censoring needs 232 sets and shares at least 22 including the empty set. Two paths per branch and six contributing splits give treatment bounds of 6 × 210 through 6 × (20 + 2 × 190), and censoring bounds of 6 × 232 through 6 × (22 + 2 × 210). These internal fits, targeting solves, solver iterations and top-level learner fits are separate quantities.

**R0 preflight.** [Plan and warning](runs/R-res-mid/search.jsonl#L7-L13) show a serial price with speedup 1, central 39,436,789.76 core-seconds and range 15,873,594.97–183,527,489.28. The plan emitted no warning. The estimate emitted one `CostWarning` before the [required sentinel](probes/R/res_mid.py#L235-L261) at `_SequentialEstimator._fit_preflighted`, with one price record and no counted solver entries. A caller skipping the preview would see about 11,000 core-hours (4,400–51,000), 184–2,124 days on one core, explicit extrapolation and alternatives including fewer horizons, LTMLE and SurvivalDRTMLE. It also names fewer covariates or selection folds as analysis choices. These are library forecasts only. The [guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/survival-fitting.md#L211-L240) states quadratic width growth and gives a different all-horizon example with ten outer folds.

The plan notes forecast 25,043,210,122 bytes with both sample size and width beyond calibration. This exceeds the probe's 16 GiB address ceiling and 20 GiB tree ceiling. The preflight's sampled fit-phase peak was 533,323,776 bytes over a starting RSS of 478,138,368 bytes, a 55,185,408-byte rise. Neither full feasibility nor the extrapolated price was tested.

**Completed cold searches.** Each of the six entries in each arm's pair vector was 862. The [record order](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/collaborative.py#L1641-L1648) is full data followed by the five selection folds. The [entry counters](probes/R/res_mid.py#L121-L130) wrap `solve_per_horizon`, `_logistic` for treatment and `_logistic_blocked` for censoring. They count invocations, with no independent initial learner count.

| Case | Arm 1 targeting solves | Arm 0 targeting solves | Report sum / counted entries | Treatment / censoring entries | Cold estimate wall s |
|---|---|---|---:|---:|---:|
| [h10](runs/R-res-mid/h10.jsonl#L10-L15) | 895, 897, 890, 889, 890, 886 | 913, 904, 890, 897, 903, 909 | 10,763 / 10,763 | 2,329 / 2,577 | 532.82 |
| [h5](runs/R-res-mid/h5.jsonl#L10-L15) | 891, 883, 913, 899, 894, 889 | 900, 920, 906, 906, 900, 911 | 10,812 / 10,812 | 2,385 / 2,597 | 543.43 |

The 419 and 468 extra solves over pair counts fit the restart bounds. All four Newton counts fall inside their respective ranges. Both serial prices were 510.29 core-seconds (335.89–1,481.02). Both whole-estimate wall readings lie numerically within that interval. They include more than the priced selection, so cannot independently establish the selection cost. Neither plan nor estimate warned in either small call, consistent with the guide's one-hour trigger. The archived inner warning collectors and outer records agree.

The printed contrasts were −.132433 at 10 and −.094564 at 5, both `experimental` with `working_mechanism_plugin`. Moving the horizon changes the estimand. It leaves one horizon each time, so the [inventory's halving of the horizon count](R-scale.md#L114) remains untested. The all-horizon preview also changes n and w and supplies no completed count control.

## X169-F2 · Full-term pooled censoring candidate

**The historical 100k candidate excess did not recur.** [X169-F2](../library-audit-2026-12-06/findings/X169-F2.md) reported a rise labeled 5.24 GB at R0 from retaining the pooled rows, stacked design and additional working copies. Its concern was the 3 GB R0 line and extrapolation to a million rows, even though the old copy ratio itself was below eight. [Archived p04](https://github.com/esbraun/cleverly-beta-plans/blob/579b79c8eb1e24bb0e1f2115a9c87e05c73381c0/rows/X169/probes/p04_g2_memory.py) exercises a single full-term retention candidate (g2), then the treatment candidate (g1), with one in-sample split. Only n changes. The retention logistic model pools fitted nodes regardless of the initial hazard pooling option.

The [stack hook](probes/R/res_mid_fixed.py#L88-L108) observed exactly one blocked g2 entry per task, with a 65,536-row block limit. The [current implementation](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/collaborative.py#L1049-L1102) excludes held nodes and [streams the stack](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/collaborative.py#L620-L686). Here fitted rows equal all eligible person-nodes minus n. With 19 fitted nodes, the 100 covariates, treatment and 18 indicators give 119 columns before the intercept. The old finding table labels the all-eligible comparator 121 columns, while the frozen print uses p + 20 = 120 on **all** eligible rows. Neither is the fitted-row denominator. The two byte columns below use actual fitted rows, with and without the intercept, as recorded.

| Case | Eligible / fitted rows | 120-column bytes | 119-column bytes | Sampled g2 rise / 120-column unit | Rise / 119-column unit |
|---|---:|---:|---:|---:|---:|
| [g10](runs/R-res-mid/g10.jsonl#L7-L15) | 121,407 / 111,407 | 106,950,720 | 106,059,464 | .374 | .377 |
| [g30](runs/R-res-mid/g30.jsonl#L7-L15) | 364,888 / 334,888 | 321,492,480 | 318,813,376 | .410 | .413 |
| [g100](runs/R-res-mid/g100.jsonl#L7-L15) | 1,213,938 / 1,113,938 | 1,069,380,480 | 1,060,468,976 | .358 | .361 |

| n | Sampled data peak RSS | g2 start RSS | g2 peak RSS / PSS | g2 peak above start | g1 start RSS | g1 peak RSS / PSS | Cold g2 / g1 s |
|---|---:|---:|---:|---:|---:|---:|---:|
| 10k | 276,615,168 | 286,519,296 | 326,524,928 / 323,326,976 | 40,005,632 | 290,471,936 | 330,313,728 / 327,291,904 | 2.2 / .1 |
| 30k | 350,932,992 | 331,939,840 | 463,757,312 / 460,499,968 | 131,817,472 | 335,900,672 | 456,335,360 / 453,053,440 | 8.1 / .3 |
| 100k | 575,410,176 | 473,653,248 | 856,432,640 / 852,422,656 | 382,779,392 | 476,807,168 | 927,055,872 / 923,616,256 | 27.8 / 1.0 |

All memory readings in this table are bytes. The [sampler](probes/R/res_mid.py#L28-L60) polls about every 50 ms and can miss peaks, particularly the single g1 sample at 10k. The old script divides Linux KiB by a million for RSS and compares a process high-water mark with current RSS. Its rounded “GB” values mix units with the design print, which divides bytes by a billion. The phase readings above avoid both the unit mismatch and attribution of an earlier peak to g2. At 100k even the whole process including g1 peaked below 1 GB.

**Guard scope.** The [current guard](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/longitudinal-tmle.md#L4405-L4459) includes search positions, retained selected positions and stacked vectors. The two completed small p01 previews both predicted 82,296,735 bytes. Their fit-stage sampled RSS peaks were 360,529,920 and 354,086,912 over respective starts of 286,801,920 and 287,150,080, rises of 73,728,000 and 66,936,832 bytes. Corresponding PSS peaks were 358,424,576 and 352,041,984. That stage also includes result formatting. The predicted amount covers both sampled rises. The isolated p04 calls bypass this whole-fit guard. No explicit refusal check, 100k complete search, million-row test or claim under the [historical pooled-stack amendment](../library-audit-2026-12-06/README.md#L379-L385) follows.
