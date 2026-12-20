# H1 and H2 · Completed numeric L1 ladder

**All 70 CatBoost cells completed.** All eight routes reached 1M × 100 and 100k × 1,000. Point, longitudinal and survival also reached 1M × 300, with warm median wall times of 194.28, 440.37 and 326.52 seconds. No recorded warning class, hold, refusal, timeout, crash or count discrepancy appeared in the timing cells. Four small cells merit scrutiny for memory at peak. The readout alone establishes no new [§7 scale finding](../external-follow-up-audit.md#7-lens-c-scale-appropriate-to-each-method).

## Measurement boundary

This review uses the [final reader output](runs/H-ladder-2/summary-L1.jsonl) at plans `a9d60548ec8`. The [reader environment](runs/wave-scale-read-l1.txt) identifies input revision `79be410aeaa732e1a1aabc5a5cae603805dc44d4` and library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The coordinator verified transfers and prefixes. The [controls](runs/H-ladder-2/summary-L1.jsonl#L1) precede [70 measured cells](runs/H-ladder-2/summary-L1.jsonl#L2-L71), [16 axis fits](runs/H-ladder-2/summary-L1.jsonl#L72-L87) and the [completion record](runs/H-ladder-2/summary-L1.jsonl#L88). The reader's own runtime is separate from the measurements.

Under the [pilot specification](briefs/H-ladder-pilot.md), L1 uses all supplied columns, 500 iterations, depth six, eight requested CatBoost threads, one job and two folds. The fixed seeds are 402 for point, long and surv and 7319 otherwise. Unlike [L0](H-L0-results.md), the learner sees the full width. The first study construction through estimate is cold. Three new studies on the same frame supply warm medians. Planning and post-fit work are separate. Learner time covers the union of instrumented training and prediction intervals. Overhead is the remainder within each repeat, including wrapper costs and prediction-dependent work. Separate medians need not add. The reader retains each warm overhead and RSS rise, with warm wall and learner times summarized by their medians.

## Fit counts and observed growth

The [readout rules](briefs/H-axis-summary.md) use log-log slopes of warm median overhead and, separately, maximum RSS rise across four estimates. The n series is 10k, 30k, 100k, 300k and 1M at p = 100. The p series is 20, 100, 300 and 1,000 at n = 100k. Both include the common cell. **No axis required extrapolation.** Joint cells are direct measurements outside the regressions. Counts below are top-level fits per estimate across all four repeats at every size.

| Route | Cells | Plan | Observed | Overhead n / p | Maximum RSS rise n / p |
|---|---:|---:|---:|---:|---:|
| [point](runs/H-ladder-2/summary-L1.jsonl#L72-L73) | 10 | 4 | 4 | 0.958 / 0.810 | 0.541 / 0.621 |
| [cond](runs/H-ladder-2/summary-L1.jsonl#L74-L75) | 8 | 6 | 6 | 1.029 / 0.172 | 0.501 / 0.621 |
| [tilt](runs/H-ladder-2/summary-L1.jsonl#L76-L77) | 8 | 4 | 4 | 1.026 / 0.067 | 0.518 / 0.519 |
| [shift](runs/H-ladder-2/summary-L1.jsonl#L78-L79) | 8 | 8 | 8 | 1.034 / 0.315 | 0.568 / 0.573 |
| [long](runs/H-ladder-2/summary-L1.jsonl#L80-L81) | 10 | 8–12 | 12 | 1.039 / 0.242 | 0.580 / 0.591 |
| [surv](runs/H-ladder-2/summary-L1.jsonl#L82-L83) | 10 | 6–10 | 10 | 1.050 / 0.230 | 0.565 / 0.592 |
| [med](runs/H-ladder-2/summary-L1.jsonl#L84-L85) | 8 | 20 | 20 | 1.010 / 0.764 | 0.646 / 0.511 |
| [imed](runs/H-ladder-2/summary-L1.jsonl#L86-L87) | 8 | 20 | 20 | 1.015 / 0.163 | 0.634 / 0.533 |

All exact counts matched. Both ranges reached their inclusive upper endpoint. The counts do not price tree iterations or refits.

## Direct measurements

Times are **wall / learner / overhead** in seconds. Fit RSS is the sampled absolute peak including descendants. The last column gives the rise above that repeat's baseline in units of the larger of the baseline design and largest learner matrix, valued as float64. This is the reader's `peak_equiv`. The maximum rise across repeats can occur in a different repeat.

| [1M × 100](runs/H-ladder-2/summary-L1.jsonl#L50-L57) | Cold s | Warm median s | Fit RSS bytes | Rise / design |
|---|---:|---:|---:|---:|
| point | 89.87 / 84.94 / 4.94 | 90.46 / 85.71 / 4.75 | 3,121,135,616 | 1.67 |
| cond | 135.34 / 95.23 / 40.11 | 132.90 / 94.94 / 38.15 | 3,307,458,560 | 1.64 |
| tilt | 146.74 / 90.34 / 56.41 | 155.37 / 95.62 / 59.86 | 3,403,571,200 | 1.99 |
| shift | 359.59 / 307.50 / 52.09 | 340.76 / 294.53 / 46.23 | 4,506,021,888 | 2.95 |
| long | 215.29 / 162.04 / 53.25 | 214.67 / 162.63 / 52.03 | 4,076,552,192 | 2.32 |
| surv | 167.42 / 115.25 / 52.17 | 171.39 / 117.44 / 53.56 | 3,997,949,952 | 2.31 |
| med | 418.11 / 406.06 / 12.05 | 421.69 / 409.67 / 12.01 | 6,115,852,288 | 3.74 |
| imed | 484.19 / 413.61 / 70.58 | 495.59 / 424.08 / 71.45 | 5,479,424,000 | 3.88 |

| [100k × 1,000](runs/H-ladder-2/summary-L1.jsonl#L58-L65) | Cold s | Warm median s | Fit RSS bytes | Rise / design |
|---|---:|---:|---:|---:|
| point | 131.17 / 127.16 / 4.02 | 130.57 / 126.65 / 3.83 | 3,712,110,592 | 2.13 |
| cond | 177.83 / 170.88 / 6.95 | 174.24 / 167.68 / 6.57 | 3,860,393,984 | 2.20 |
| tilt | 134.35 / 126.20 / 8.15 | 135.47 / 127.43 / 8.04 | 3,546,800,128 | 1.80 |
| shift | 341.46 / 328.44 / 13.01 | 332.55 / 320.36 / 12.29 | 4,147,875,840 | 2.79 |
| long | 330.17 / 319.93 / 10.25 | 334.81 / 324.56 / 10.25 | 4,263,591,936 | 2.58 |
| surv | 267.63 / 258.16 / 9.47 | 266.95 / 257.71 / 9.23 | 4,213,784,576 | 2.72 |
| med | 637.35 / 628.20 / 9.15 | 648.53 / 639.62 / 8.91 | 4,543,623,168 | 4.26 |
| imed | 647.05 / 635.34 / 11.70 | 644.96 / 633.42 / 11.52 | 4,640,878,592 | 4.38 |

| [Joint measurements](runs/H-ladder-2/summary-L1.jsonl#L66-L71) | Cold s | Warm median s | Fit RSS bytes | Rise / design |
|---|---:|---:|---:|---:|
| point 300k × 300 | 76.41 / 72.83 / 3.58 | 76.30 / 72.88 / 3.43 | 2,900,205,568 | 1.56 |
| long 300k × 300 | 178.97 / 162.43 / 16.54 | 179.75 / 163.42 / 16.34 | 3,281,920,000 | 2.21 |
| surv 300k × 300 | 139.18 / 123.66 / 15.52 | 139.81 / 124.54 / 15.29 | 3,213,385,728 | 2.28 |
| point 1M × 300 | 197.92 / 185.66 / 12.25 | 194.28 / 182.23 / 12.07 | 7,701,131,264 | 1.54 |
| long 1M × 300 | 424.06 / 356.18 / 67.88 | 440.37 / 370.53 / 69.84 | 8,852,324,352 | 2.15 |
| surv 1M × 300 | 332.11 / 268.20 / 63.91 | 326.52 / 262.51 / 64.07 | 8,946,388,992 | 2.09 |

## Interpretation and limits

**Natural envelope.** The [algorithm descriptions](H-theory.md) allow dense input work and per-row work with fixed policy count, projection width, histories and horizons. The steepest n overhead slope was survival's 1.050. Warm overhead medians progressed from 0.409 through 1.184, 4.180 and 12.122 to 53.557 s. The [three final readings](runs/H-ladder-2/summary-L1.jsonl#L55) were 50.610, 53.949 and 53.557 s. This merits allowance in budgets, without demonstrating an extra asymptotic factor. Tilt's low p slope reflects a nonmonotone series of 5.854, 4.505, 4.680 and 8.038 s. Width-independent work and machine variation can obscure the dense pass. The reader has no component profile or planted superlinear timing control. The more expensive wide mediation fits spend most of their time in learners. The observed slopes cannot establish general sublinear memory or guarantee performance for longer panels, larger grids or denser policy sets.

**Memory.** All eight routes at [10k × 100, 30k × 100 and 100k × 20](runs/H-ladder-2/summary-L1.jsonl#L2-L25) exceeded eight design units on maximum rise, as did [med at 100k × 100](runs/H-ladder-2/summary-L1.jsonl#L32) with 8.198 cold versus 3.612 at the absolute peak. Only these four exceeded eight at the highest absolute fit RSS.

| Cell | Cold rise bytes | Three warm rises in order, bytes | Rise / design at peak |
|---|---:|---|---:|
| [med 10k × 100](runs/H-ladder-2/summary-L1.jsonl#L8) | 256,458,752 | 0 / 1,044,480 / 7,819,264 | 31.12 |
| [imed 10k × 100](runs/H-ladder-2/summary-L1.jsonl#L9) | 220,286,976 | 117,846,016 / 77,848,576 / 92,168,192 | 14.30 |
| [surv 30k × 100](runs/H-ladder-2/summary-L1.jsonl#L15) | 313,430,016 | 86,085,632 / 77,897,728 / 85,671,936 | 13.06 |
| [imed 30k × 100](runs/H-ladder-2/summary-L1.jsonl#L17) | 358,387,712 | 102,547,456 / 106,414,080 / 100,700,160 | 14.50 |

The signal persists into warm repeats for imed at 10k. A zero sampled rise for med is compatible with retained pages. Native learner workspace, temporary arrays, baseline changes and shared pages affect these ratios. Short spikes may escape sampling. The control record reports two extra baseline blocks at learner entry for L1 med and imed on a different input. It supplies no L1 survival count and cannot identify ownership at any timing peak. Matching live-buffer evidence would be needed to attribute an excess to library copies.

**Scope.** Close the assigned numeric L1 ladder only. No timed guard failure appeared. The control boundary values alone cannot validate fit budgets or detect false refusals. Effective thread use, default learner pricing, categorical expansion, post-fit work, accuracy and interval support remain separate questions. No joint estimate beyond the measured sizes follows.
