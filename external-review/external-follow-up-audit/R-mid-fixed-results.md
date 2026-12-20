# R · Fixed historical resource checks for X166 and X168

**All six fixed tasks completed.** Neither X166 failure recurred in the four fixed calls. The projection path was inactive while the curve calculation ran. Both density predictions covered the measured peaks. X168-F7's largest targeting increments fell below eight designs here, while whole-fit rises still exceeded that simple reference. The 25-interval variant lies outside the drift calibration. No new finding or large-scale clearance follows. This static review covers [the fixed group](briefs/R-res-mid.md#fixed-inputs-and-gates) through deposit `79ed71547cdd850b182b73c0a99e43ed60a7b0e0`.

The [worker](runs/wave-rmid-fixed-a.txt) used plans `251857bbd2d5599d0267abddac1e5afbc23a1aac`, library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, Debian 12, Python 3.13.18, eight CPUs, 31 GiB reported, no swap and six thread limits of one. The [preflight](runs/R-res-mid/check-rmid-fixed-a.jsonl) records the exact harness and probe blobs at `1ca15c3b195c08bf4dbd2c10f4dee542cc291330`. Its two OpenBLAS pools and OpenMP pool reported one thread each. Nine retained designs registered 9.003662 design units and three planted Newton calls registered three entries. Controls check the meter only.

All seven [receipt sets](runs/R-res-mid/) including preflight had zero status and GNU time exit, empty stderr, an active sampler at exit and a completion line. I found no printed exception or refusal in the mixed JSON and historical text. **All three historical scripts suppress warnings during estimation** inside the driver's capture context. Zero warnings recorded cannot establish what an ordinary caller sees.

| Task | Process seconds / cap | GNU peak KiB | Whole-process peak bytes | RSS at data entry → fit entry, bytes | Sampled fit peak RSS / PSS, bytes | Fit peak RSS above data entry / fit entry, bytes |
|---|---:|---:|---:|---:|---:|---:|
| [gf5](runs/R-res-mid/gf5.jsonl) | 62.93 / 330 | 610,016 | 624,656,384 | 261,214,208 → 286,408,704 | 594,874,368 / 594,235,392 | 333,660,160 / 308,465,664 |
| [gf3](runs/R-res-mid/gf3.jsonl) | 35.47 / 240 | 609,368 | 623,992,832 | 261,324,800 → 284,196,864 | 594,673,664 / 590,899,200 | 333,348,864 / 310,476,800 |
| [glm](runs/R-res-mid/glm.jsonl) | 50.29 / 240 | 4,063,080 | 4,160,593,920 | 261,070,848 → 267,874,304 | 4,160,593,920 / 4,158,991,360 | 3,899,523,072 / 3,892,719,616 |
| [logistic](runs/R-res-mid/logistic.jsonl) | 39.34 / 240 | 1,128,388 | 1,155,469,312 | 261,476,352 → 267,931,648 | 1,148,211,200 / 1,146,001,408 | 886,734,848 / 880,279,552 |
| [drift20](runs/R-res-mid/drift20.jsonl) | 74.16 / 480 | 656,560 | 672,317,440 | 261,046,272 → 367,153,152 | 672,317,440 / 670,375,936 | 411,271,168 / 305,164,288 |
| [drift25](runs/R-res-mid/drift25.jsonl) | 74.21 / 540 | 691,840 | 708,444,160 | 261,459,968 → 372,170,752 | 708,444,160 / 706,467,840 | 446,984,192 / 336,273,408 |

[Data entry](probes/R/res_mid.py#L28-L60) precedes data creation. Fit entry is the point with inputs prepared, just before tracing. Both differences use the sampled fit RSS maximum. Whole-process peaks include setup and data. Process clocks include startup, data generation and tracing. The sampler polls about every 50 ms and can miss transients. It saw no descendants and at most three OS threads for the g-formula fits and six for the density and drift fits. This does not measure active numerical parallelism. No internal learner clock, warm median, growth rate or statistical verdict follows.

## X166-F1 · Parametric g-formula

**Fixed attribution replay and node variant completed. The larger historical workload remains open.** [X166-F1](../library-audit-2026-12-06/findings/X166-F1.md) attributed 192 MB of a 497 MB traced peak at 1,500 × 100 to 41 simultaneously retained model projections. The old 20,000 × 100 baseline measured 4.00 GB whole RSS. Its blocker at 100,000 × 100 rested on extrapolation to about 13 GB including 12.8 GB of projections. Neither larger cell ran here.

[Archived p11](../library-audit-2026-12-06/evidence/X166/probes/scale/p11_gformula_memory.py) uses the longitudinal harness at 1,500 rows, 100 raw baseline columns, seed 0, normal time-varying covariates and always versus never with never as reference. The [wrapper](probes/R/res_mid_fixed.py#L9-L43) changes only five nodes to three in the variant, retaining the [default ten draws](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L13623-L13650). The wrapper observes live returned arrays through weak references.

| Case | Raw history width before intercept | Encoded history bytes | Traced peak bytes | Traced / raw history as printed | Traced / encoded history | Unique projection bytes / max live projections | Curve generator entries / max live yielded blocks |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Five nodes](runs/R-res-mid/gf5.jsonl#L7-L12) | 155 | 4,932,000 | 305,185,733 | 163.0 | 61.88 | 0 / 0 | 41 / 2 |
| [Three nodes](runs/R-res-mid/gf3.jsonl#L7-L12) | 133 | 4,668,000 | 288,272,967 | 179.3 | 61.76 | 0 / 0 | 21 / 2 |

The original denominator uses eight bytes × 1,500 × (raw width + 1). The wrapper substitutes 355 dummy-expanded baseline columns plus eleven columns per node and the intercept. Both traces still exceed eight encoded histories. The pre-fit data phase itself peaked at 617,373,696 and 594,169,856 sampled RSS bytes respectively. Whole-process maxima cannot be assigned to model retention.

The old “stacked models” counter counts distinct keys ever passed through `ModelBook.projection`. Its “held” total sums bytes once per such key regardless of simultaneous lifetime. Zero here means that path was unused. The active [curve loop](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/gformula.py#L2754-L2770) now takes models in turn, [solves against derivatives and multiplies scores by slices](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/gformula.py#L951-L970). Two yielded arrays can overlap as the loop advances. Entries count calls to the generator, not total arrays yielded. These probes do not inventory every temporary or verify curve equality.

The [current reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/parametric-gformula.md#L372-L381) describes roughly 160 MB per simulation chunk table, other retained histories, copies and curves, and no memory guard. This gives a reason for large ratios on a small input. An RSS or trace multiple alone cannot identify duplicate design buffers. The [20k baseline](R-scale.md#L107), R0 feasibility and the historical 3 GB above-data test at R0 remain unverified.

## X166-F8 · Longitudinal density memory guard

**The in-range GLM underprediction did not recur. The matched logistic control also cleared the comparison.** [X166-F8](../library-audit-2026-12-06/findings/X166-F8.md) reported the same 1.14 GB prediction with both learners at 20,000 rows and ten added columns. Against 3.85 and .86 GB traced peaks the historical GLM and logistic ratios were .30 and 1.33. At 5,000 rows the old readings were .32 and 1.17. The out-of-range 54-column GLM case read .22. Only the 20,000-row, ten-noise-column comparison was repeated.

[Archived p14](../library-audit-2026-12-06/evidence/X166/probes/p14_mtp_memory_guard.py) and its [wrapper](probes/R/res_mid_fixed.py#L46-L51) use two continuous treatments, one fold, sample and fit seed 0, ten Gaussian noise columns from seed 1 in addition to W, L2 at the second node, density ratios, GLM outcome, linear pseudo-outcome and no simultaneous band. The [four plans](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/longitudinal_mtp_common.py#L184-L196) include natural as reference, up, scale at 2 and up then history. Only the treatment learner changes to `LogisticRegression(max_iter=200)`. Both report `ltmle_continuous`, 92 bins, four plans and `outside_range=None`. The archive prints `p=?` because the queried field is absent. Ten is the added-column count.

| Treatment | All captured predictions, bytes | Printed draw / learner, decimal GB | Whole fit traced peak, bytes | Predicted / traced as printed | Predicted / sampled fit RSS rise |
|---|---:|---:|---:|---:|---:|
| [GLM](runs/R-res-mid/glm.jsonl#L7-L14) | 5,355,821,097 | .91 / 3.06 | 3,853,801,044 | 1.39 | 1.38 |
| [Logistic](runs/R-res-mid/logistic.jsonl#L7-L14) | 1,222,561,197 | .91 / .00 | 857,448,544 | 1.43 | 1.39 |

Each trace starts immediately before `fit`, with one successful guard return. Use the pre-fit baseline for the last column. Even the absolute whole-process peaks were below the predictions here. The GLM rise exceeded 3 GB, outside the historical R0 comparison in size and route. The learner-specific cost was predicted. This was an admitted call without an imposed near-limit budget.

The [guard](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/_memory_guard.py#L2035-L2043) now charges 190,000 bytes plus 15.55 bytes per training row, bin and pooled column for main-terms LTMLE GLM. The [1.35 margin](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/_memory_guard.py#L2094-L2114) applies to combined work. The observed prediction difference of 4,133,259,900 bytes agrees exactly with `1.35 × (190000 + 15.55 × 20000 × 92 × 107)`. This infers a 107-column pooled price from the predictions, without observing a learner's actual matrix.

The [GLM calibration](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/longitudinal-tmle.md#L4639-L4665) reports 1.35–1.74 traced at one worker and 1.10–2.11 resident over measured cells. The separate part H sealed results at width 60 were 1.45 traced and 1.37 resident. The [base calibration](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/longitudinal-tmle.md#L4548-L4555) includes 1.33 on a checked in-range cell. These observed ranges do not guarantee a particular margin everywhere. Both pilot traces beat 1.35, and GLM also beats the measured 1.10 resident floor. These calls do not test refusal accuracy, larger widths, learner wrappers, classifier ratios or multithreaded fits.

## X168-F7 · Drift-corrected survival targeting

**Fixed phase replay completed. The old horizon-20 targeting excess did not recur at 30,000 rows.** [X168-F7](../library-audit-2026-12-06/findings/X168-F7.md) recorded 483 MB traced at 20 intervals, with increments near 55, 106, 185 and 287 MB at successive horizons. The old 287 MB increment alone represented 11.8 designs. The separate warm harness ladder measured 20.4 designs above data at R0 and extrapolated around 15 GB above data at one million rows. [That ladder](R-scale.md#L113) remains open.

[Archived p22](../library-audit-2026-12-06/evidence/X168/probes/p22_drift_memory.py) uses `make_point_survival` at n = 30,000 with seed 22, W1, W2 and 98 added normal columns from seed 22, logistic nuisance learners, default cross-fitting and fit seed 0. The [variant](probes/R/res_mid_fixed.py#L53-L61) sets 25 intervals instead of 20 in generation and the grid. It holds the four requested horizons fixed. The two records need not be identical outside the grid definition. Both fits target two static arms with DR-TMLE. The imported hazard LTMLE supplies a mechanism hook only. No standalone hazard comparator ran.

Each entry below gives **live bytes at entry / peak bytes above entry / live bytes at return** from the archived decimal-MB phase tuples. The two groups follow the [plan and horizon loops](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/drift.py#L1501-L1540). The trace does not independently label arm identity.

| Phase in execution order | [20 intervals](runs/R-res-mid/drift20.jsonl#L23) | [25 intervals](runs/R-res-mid/drift25.jsonl#L23) |
|---|---:|---:|
| Mechanism | 21,746,082 / 33,396,498 / 46,824,797 | 26,539,084 / 38,627,903 / 56,647,378 |
| Hazard fit | 46,824,548 / 67,440,812 / 56,471,493 | 56,647,295 / 71,185,545 / 68,707,227 |
| First arm view | 95,305,630 / 89,654,726 / 120,988,430 | 117,158,097 / 111,704,609 / 149,140,818 |
| First arm, 5 | 130,588,540 / 35,860,801 / 145,492,827 | 161,179,494 / 40,621,970 / 178,440,271 |
| First arm, 10 | 130,850,907 / 64,615,213 / 149,373,788 | 161,398,336 / 67,018,190 / 182,324,507 |
| First arm, 15 | 131,132,743 / 109,071,940 / 153,307,188 | 161,683,308 / 111,471,467 / 186,257,854 |
| First arm, 20 | 131,466,398 / 165,587,777 / 157,336,815 | 162,016,955 / 167,941,554 / 190,254,647 |
| Second arm view | 131,896,120 / 89,670,637 / 157,544,968 | 162,413,864 / 111,703,849 / 194,395,998 |
| Second arm, 5 | 136,663,273 / 35,886,108 / 151,558,174 | 168,414,247 / 40,732,154 / 185,709,464 |
| Second arm, 10 | 136,917,426 / 64,617,476 / 155,442,315 | 168,668,709 / 67,017,648 / 189,594,022 |
| Second arm, 15 | 137,201,691 / 109,071,000 / 159,374,693 | 168,953,252 / 111,471,378 / 193,526,823 |
| Second arm, 20 | 137,534,338 / 165,539,123 / 163,402,904 | 169,286,417 / 167,939,742 / 197,522,525 |

The largest increment occurred on the first arm at horizon 20 in each run. The highest **absolute** traced value occurred on the second arm at 20, when more was already live. Entry plus increment gives **303,073,461 and 337,226,159 bytes** (12.5 and 13.9 designs), matching the reconstructed trace after rounding the first float to bytes. The live base increases by less than 1 MB from horizon 5 to 20 within each arm, with a larger change between arms. Extra intervals raised the live base substantially despite unchanged maximum horizon. The outer `run_drift` tuples were 56,472,148 / 106,939,570 / 78,164,894 and 68,707,892 / 128,818,213 / 95,218,229. Nested entry and exit resets erase intervening peaks from that outer reading. The archive reconstructs the maximum using pre-reset peaks, phase starts plus increments, and the final trace.

The [coefficient arrays](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/drift.py#L510-L524) now pack the triangles. Together they require `8 n τ(τ+1)` bytes, or 100,800,000 at horizon 20 here versus 192,000,000 for the former two full squares. The loop deletes the targeted fit after saving records and outputs. The phase data are consistent with this change. They cannot attribute each allocation or establish numerical equivalence. Increasing T alone does not test growth in maximum τ.

One reference design is `8 × 30000 × 101 = 24,240,000` bytes. The largest targeting increments are below the 193,920,000-byte eight-design line, while both sampled whole-fit RSS rises above prepared input exceed it. The [historical survival amendments](../library-audit-2026-12-06/README.md#L379-L392) allow returned node records and, for the node-wise hazard walk, four n × T × L × J arrays under X168-F5. The pooled training stack allowance concerns the pooled million-row comparison. These allowances do not establish a separate credit for packed drift coefficients. This probe does not enumerate live records or duplicate buffers. It cannot settle that comparison, R0's 3 GB test or the million-row 8 GB test.

The [current guard](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/drift.py#L1669) is enabled. The [drift calibration](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/longitudinal-tmle.md#L4261-L4313) compares the drift phase with the nuisance and applicable pooled phases. The 20-interval dimensions fit its published drift box, subject to the other family limits. Above 20 nodes the [narrower box](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/_memory_guard.py#L1438-L1446) covers only 5,000–20,000 units at width five. The 25-interval variant exceeds both bounds. Neither p22 call captures a guard prediction, verifies extrapolation wording or tests refusal.
