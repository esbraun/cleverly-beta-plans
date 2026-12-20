# H1 and H2 · Completed numeric L0 ladder

**All 70 L0 cells completed.** The point, two-visit longitudinal and two-time survival fits reached one million rows and 300 numeric covariates on the dedicated Linux workers. At that size their warm median wall times were 12.884, 70.475 and 66.038 seconds respectively. All eight tested families reached both axis endpoints. These measurements establish no new [§7 scale finding](../external-follow-up-audit.md#7-lens-c-scale-appropriate-to-each-method). Two mediation memory readings warrant a closer look at live buffers.

## Evidence and measurement boundary

The [readout](runs/H-ladder-2/summary-L0.jsonl) at plans `5eb56819fba` used the [recorded input revision and environment](runs/wave-scale-read-l0.txt) at `ab52b41473bfc07e443fcac20af31a74db772ece`. The library pin is `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The [reader](probes/H1/axis_summary.py) exited [zero](runs/H-ladder-2/summary-L0.status) with [empty stderr](runs/H-ladder-2/summary-L0.stderr). Its [0.38 seconds](runs/H-ladder-2/summary-L0.time) measures extraction alone. The [final record](runs/H-ladder-2/summary-L0.jsonl#L88) reports 70 measured of 70. No holds, guard stops, refusals, timeouts, crashes or recorded warning classes appeared in these timing cells. Deliberate control refusals are separate.

| Summary lines | Source records | What they cover |
| --- | --- | --- |
| [1](runs/H-ladder-2/summary-L0.jsonl#L1) | [Controls](runs/H-ladder-2/controls.jsonl) | Guard boundaries and simultaneous baseline arrays at learner entries |
| [2–9](runs/H-ladder-2/summary-L0.jsonl#L2-L9) | [Original pilot](runs/H-ladder-pilot/) | 10k × 100 |
| [10–33](runs/H-ladder-2/summary-L0.jsonl#L10-L33) | [Early](runs/wave-scale2-early.txt) | 30k × 100, 100k × 20, 100k × 100 |
| [34–49](runs/H-ladder-2/summary-L0.jsonl#L34-L49) | [Light-wide](runs/wave-scale2-light-wide.txt) | 300k × 100, 100k × 300 |
| [50–71](runs/H-ladder-2/summary-L0.jsonl#L50-L71) | [Extension records](runs/H-ladder-2/) | Both axis endpoints and the six joint measurements |
| [72–87](runs/H-ladder-2/summary-L0.jsonl#L72-L87) | [Readout rules](briefs/H-axis-summary.md) | Separate n and p slopes, no missing coordinate or extrapolation |

[Worker configuration](runs/H-ladder-2/long-L0-1000000-300.jsonl#L1) was Debian 12, eight available CPUs, 32 GiB provisioned, Python 3.13.18, cleverly 0.2.11, NumPy 2.5.4, pandas 3.1.1, SciPy 1.18.1, scikit-learn 1.9.1 and psutil 7.2.2. One job, two folds and native thread environment limits of one. [L0](probes/H1/ladder.py#L68-L102) fits logistic or least-squares regression on the first five supplied columns. The fit still receives a full study. Seeds were 402 for point, long and surv and 7319 otherwise. Treat each as a fixed-input timing measurement, independent of the Windows observations.

The [pilot protocol](briefs/H-ladder-pilot.md#measurement-and-interpretation) uses a separate planning process and a fresh estimation process per cell. Cold means the first study construction through estimate. Three fresh studies on the same frame supply the warm medians. Setup, planning, garbage collection and post-fit analyses are outside the fit clock. Learner time is the union of timed fit and prediction intervals, including column selection. Overhead is wall less that union within a repeat. It includes wrapper bookkeeping and work driven by model predictions. Separate medians need not add. Each raw file gives the environment, plan, four estimates and summary in lines 1–7.

## Fitted slopes and plan agreement

[The reader](probes/H1/axis_summary.py) fits ordinary least squares on log size and log warm median overhead, and separately on log size and log maximum RSS rise across the four estimates. The n fit uses 10k, 30k, 100k, 300k and 1M at p = 100. The p fit uses 20, 100, 300 and 1,000 at n = 100k. Both include their intersection once. Neither includes joint cells. Plan and actual columns give top-level learner fits **per estimate**. [Verification](probes/H1/axis_release.py#L49-L78) and [record checks](probes/H1/axis.py#L69-L97) cover every repeat, including zero learner calls during planning.

| [Fixed route](probes/H1/ladder.py#L111-L166) | Cells completed | Plan | Actual | Overhead slope n / p | Maximum RSS rise slope n / p |
| --- | ---: | ---: | ---: | ---: | ---: |
| [point](runs/H-ladder-2/summary-L0.jsonl#L72-L73) · binary ATE, continuous outcome | 10 | 4 | 4 | 0.988 / 0.808 | 0.865 / 0.791 |
| [cond](runs/H-ladder-2/summary-L0.jsonl#L74-L75) · linear contrast on one modifier, per-arm outcome | 8 | 6 | 6 | 1.050 / 0.191 | 0.699 / 0.648 |
| [tilt](runs/H-ladder-2/summary-L0.jsonl#L76-L77) · incremental factors 1, 2, 0.5 | 8 | 4 | 4 | 1.028 / 0.175 | 0.733 / 0.598 |
| [shift](runs/H-ladder-2/summary-L0.jsonl#L78-L79) · zero and two capped dose shifts | 8 | 8 | 8 | 1.068 / 0.327 | 0.815 / 0.698 |
| [long](runs/H-ladder-2/summary-L0.jsonl#L80-L81) · two treatments, one later covariate, two regimes | 10 | 8–12 | 12 | 1.076 / 0.242 | 0.779 / 0.657 |
| [surv](runs/H-ladder-2/summary-L0.jsonl#L82-L83) · two grid times, one horizon, two regimes | 10 | 6–10 | 10 | 1.069 / 0.230 | 0.775 / 0.663 |
| [med](runs/H-ladder-2/summary-L0.jsonl#L84-L85) · interventional mediation with binary intermediate confounder | 8 | 20 | 20 | 1.059 / 0.773 | 0.984 / 0.674 |
| [imed](runs/H-ladder-2/summary-L0.jsonl#L86-L87) · incremental mediation, factors 0.5 and 2 | 8 | 20 | 20 | 0.947 / 0.456 | 0.928 / 0.645 |

## Direct measurements

Both time columns show **wall / learner / overhead** in seconds. Fit RSS is the highest sampled absolute worker-plus-descendants RSS during an estimate (`peak_fit_bytes`). The final column gives that repeat's increase above its own baseline divided by the larger of the baseline design and the largest matrix passed to a learner, priced as float64 before the five-column slice. This is `peak_equiv`. It differs from the largest increase across repeats and from whole-process or plan peaks. The [sampler](probes/H1/ladder.py#L211-L264) polls about every 10 ms and can miss short spikes or count shared pages twice.

### At 1M × 100

| Route | Cold s | Warm median s | Fit RSS bytes | Rise / design |
| --- | ---: | ---: | ---: | ---: |
| [point](runs/H-ladder-2/point-L0-1000000-100.jsonl) | 5.379 / 0.513 / 4.866 | 5.233 / 0.511 / 4.722 | 2,450,165,760 | 1.630 |
| [cond](runs/H-ladder-2/cond-L0-1000000-100.jsonl) | 40.394 / 0.570 / 39.824 | 40.375 / 0.546 / 39.832 | 2,431,021,056 | 1.642 |
| [tilt](runs/H-ladder-2/tilt-L0-1000000-100.jsonl) | 43.265 / 0.699 / 42.566 | 43.320 / 0.678 / 42.642 | 2,705,207,296 | 2.018 |
| [shift](runs/H-ladder-2/shift-L0-1000000-100.jsonl) | 49.906 / 3.133 / 46.773 | 52.293 / 3.158 / 49.135 | 3,180,032,000 | 2.512 |
| [long](runs/H-ladder-2/long-L0-1000000-100.jsonl) | 57.724 / 0.913 / 56.812 | 57.348 / 0.924 / 56.423 | 3,185,360,896 | 2.521 |
| [surv](runs/H-ladder-2/surv-L0-1000000-100.jsonl) | 52.360 / 0.619 / 51.741 | 52.184 / 0.609 / 51.575 | 3,160,211,456 | 2.360 |
| [med](runs/H-ladder-2/med-L0-1000000-100.jsonl) | 14.737 / 2.649 / 12.088 | 14.706 / 2.631 / 12.076 | 4,185,800,704 | 3.726 |
| [imed](runs/H-ladder-2/imed-L0-1000000-100.jsonl) | 23.510 / 2.645 / 20.865 | 23.269 / 2.589 / 20.676 | 3,704,262,656 | 2.704 |

### At 100k × 1,000

| Route | Cold s | Warm median s | Fit RSS bytes | Rise / design |
| --- | ---: | ---: | ---: | ---: |
| [point](runs/H-ladder-2/point-L0-100000-1000.jsonl) | 3.856 / 0.058 / 3.799 | 3.709 / 0.050 / 3.659 | 2,298,138,624 | 1.521 |
| [cond](runs/H-ladder-2/cond-L0-100000-1000.jsonl) | 6.686 / 0.070 / 6.615 | 6.659 / 0.062 / 6.597 | 2,321,534,976 | 1.500 |
| [tilt](runs/H-ladder-2/tilt-L0-100000-1000.jsonl) | 7.135 / 0.081 / 7.054 | 7.116 / 0.072 / 7.044 | 2,334,773,248 | 1.500 |
| [shift](runs/H-ladder-2/shift-L0-100000-1000.jsonl) | 12.461 / 0.323 / 12.139 | 12.634 / 0.325 / 12.309 | 2,780,467,200 | 2.109 |
| [long](runs/H-ladder-2/long-L0-100000-1000.jsonl) | 10.164 / 0.099 / 10.064 | 9.926 / 0.094 / 9.832 | 2,755,035,136 | 1.999 |
| [surv](runs/H-ladder-2/surv-L0-100000-1000.jsonl) | 9.229 / 0.068 / 9.161 | 9.096 / 0.063 / 9.033 | 2,746,880,000 | 2.000 |
| [med](runs/H-ladder-2/med-L0-100000-1000.jsonl) | 8.982 / 0.279 / 8.703 | 8.814 / 0.265 / 8.549 | 3,180,765,184 | 2.572 |
| [imed](runs/H-ladder-2/imed-L0-100000-1000.jsonl) | 9.535 / 0.281 / 9.254 | 9.315 / 0.262 / 9.054 | 3,139,842,048 | 2.499 |

### Joint numeric cells

| Route and size | Cold s | Warm median s | Fit RSS bytes | Rise / design |
| --- | ---: | ---: | ---: | ---: |
| [point 300k × 300](runs/H-ladder-2/point-L0-300000-300.jsonl) | 3.744 / 0.164 / 3.580 | 3.587 / 0.153 / 3.434 | 2,131,001,344 | 1.558 |
| [long 300k × 300](runs/H-ladder-2/long-L0-300000-300.jsonl) | 17.143 / 0.286 / 16.856 | 17.055 / 0.282 / 16.774 | 2,588,487,680 | 2.147 |
| [surv 300k × 300](runs/H-ladder-2/surv-L0-300000-300.jsonl) | 15.960 / 0.200 / 15.760 | 16.299 / 0.190 / 16.110 | 2,583,113,728 | 2.088 |
| [point 1M × 300](runs/H-ladder-2/point-L0-1000000-300.jsonl) | 12.973 / 0.512 / 12.461 | 12.884 / 0.514 / 12.367 | 6,445,953,024 | 1.557 |
| [long 1M × 300](runs/H-ladder-2/long-L0-1000000-300.jsonl) | 71.340 / 0.916 / 70.423 | 70.475 / 0.876 / 69.574 | 7,991,156,736 | 2.053 |
| [surv 1M × 300](runs/H-ladder-2/surv-L0-1000000-300.jsonl) | 66.501 / 0.648 / 65.853 | 66.038 / 0.616 / 65.421 | 7,960,940,544 | 2.106 |

Planning itself used substantial memory at 1M × 300 despite zero learner calls. It took [1.259 s and 5,131,649,024 bytes for point](runs/H-ladder-2/point-L0-1000000-300.jsonl#L2), [10.326 s and 7,600,095,232 bytes for long](runs/H-ladder-2/long-L0-1000000-300.jsonl#L2) and [8.933 s and 7,665,139,712 bytes for surv](runs/H-ladder-2/surv-L0-1000000-300.jsonl#L2). These are absolute sampled peaks including the input. The plan clock also includes study construction. The measurements cannot isolate the planning method's own allocations.

## Assessment against §7

**Growth.** The [algorithm counts](H-theory.md) include a dense input pass plus row-level work at fixed projection width, policy count, visits, regimes and horizons. The largest row slope was 1.076 for long. Its five warm overhead medians were [0.401](runs/H-ladder-2/summary-L0.jsonl#L6), [1.206](runs/H-ladder-2/summary-L0.jsonl#L14), [4.286](runs/H-ladder-2/summary-L0.jsonl#L30), [14.598](runs/H-ladder-2/summary-L0.jsonl#L38) and [56.423](runs/H-ladder-2/summary-L0.jsonl#L54) seconds. At 1M all three warm readings lay between 55.760 and 56.601 s. The increase deserves attention when budgeting large panels. Five sizes across worker assignments cannot establish a superlinear operation. No component profile was recorded, and no planted quadratic step tested the sensitivity of the slope check. Likewise tilt's low column slope of 0.175 is specific to these sizes. Its overhead already cost [3.513 s at 20 columns](runs/H-ladder-2/summary-L0.jsonl#L20) against [7.044 s at 1,000](runs/H-ladder-2/summary-L0.jsonl#L60). Width-independent row work can dominate. Neither exponent warrants an asymptotic or capacity guarantee.

**Counts, guards and documentation.** The [plan guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/run-time-and-memory.md#L38-L43) explains inclusive ranges. Both panel routes attained their upper bound throughout. All exact plans matched. No miss exceeded the twofold threshold. The [direct controls](runs/H-ladder-2/controls.jsonl#L2-L10) on 12k × 100 refused 1 MiB and one byte below the predicted threshold before a learner call. They completed at the threshold, 10,303,200 bytes for point, 156,389,164 for long and 154,799,428 for surv. This checks the comparison rule. The [point](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#memory) and [panel](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/longitudinal-tmle.md#memory) checks concern fit arrays. The [guide excludes learner workspace](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/run-time-and-memory.md#L281-L285). The point preview reports estimated bytes without enforcing that limit. The panel preview can refuse. The timing records omit the byte estimates from both previews and have no independent feasibility test at the same budget. No measured out-of-memory failure or contradictory plan claim emerged. Guard calibration, false refusals and per-method memory guidance remain unjudged.

**Copies.** Only the two [100k × 20 mediation cells](runs/H-ladder-2/summary-L0.jsonl#L24-L25) exceeded eight design units of maximum RSS rise. The design denominator was 18,400,000 bytes in both.

| Route | Cold rise in bytes | Warm rises in order, bytes | Cold rise / design | Rise / design at highest absolute peak |
| --- | ---: | --- | ---: | ---: |
| [med](runs/H-ladder-2/med-L0-100000-20.jsonl#L3-L6) | 149,594,112 | 48,099,328 / 38,977,536 / 38,977,536 | 8.130 | 2.118 |
| [imed](runs/H-ladder-2/imed-L0-100000-20.jsonl#L3-L6) | 167,923,712 | 96,468,992 / 96,468,992 / 96,468,992 | 9.126 | 5.243 |

The [planted control](runs/H-ladder-2/controls.jsonl#L1) distinguished one from nine disjoint copies. On the **different** 12k × 100 input, the same witness saw one extra baseline block each for point, long and surv and [two each for med and imed](runs/H-ladder-2/controls.jsonl#L11-L14). Learner-entry snapshots miss other phases, native memory and some references. RSS rises include temporary buffers and model allocations. Retained pages can raise later baselines. No measured cell has an exact simultaneous copy count at its RSS peak. To adjudicate the two narrow signals, review simultaneous buffer ownership through the cold phases on matching inputs under a separate approved instrumentation brief. These ratios alone neither establish nor exclude excess copies.

## Remaining gates

- Close only the assigned numeric L0 estimator cells. Keep the [frozen predecessor checks](briefs/H-ladder-2.md#safety-and-projections), 3,300-second cell limit and 3 GiB reserve. They protect the experiment and cannot certify library guards. No L0 repeat or new assignment follows from this readout.
- L1 has its own [midpoint review](briefs/H-ladder-mid-review.md) and independent release decision for each edge and the joint assignment. A measured same-route 300k × 300 predecessor is required for L1 at 1M × 300. Use the [separate L1 readout](briefs/H-axis-summary.md) only after its complete terminal ledger. Keep holds unmeasured.
- Still outside these observations are high-cardinality categorical designs, longer histories, growing grids and candidate sets, other estimators, defaults, actual native thread use, refit counts and post-fit cost. The [post-fit pilot](briefs/H-post-pilot.md) has separate gates. The requested joint default sensitivity and refutation calls remain open. These timing cells assess neither interval validity nor support labels.
