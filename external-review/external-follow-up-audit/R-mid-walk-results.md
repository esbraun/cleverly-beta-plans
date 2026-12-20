# R mid · Continuous-time survival walk

**Partial replay of X170-F3 and F4.** The 100,000-unit price and advance warning meet the amended F3 condition for the exact-time call. At 10,000 units the default and 1 GB fits kept the historically expected numbers of blocks and returned the same 24 estimates and 24 variances at full recorded precision. The old excess retention did not recur in this pair. The tied-time variant exposes one qualification missing from the explanation of growth (R-132 below). No new serious defect emerged. This packet contains no completed R0 estimate or R0 walk peak.

## Evidence and controls

[Brief](briefs/R-res-mid.md#L115-L116) · [inventory](R-scale.md#L116-L117) · [environment](runs/wave-rmid-walk-a.txt) · [preflight](runs/R-res-mid/check-rmid-walk-a.jsonl) · [driver](probes/R/res_mid_routes.py) · [archived route](https://github.com/esbraun/cleverly-beta-plans/blob/3b49d2bad7b3adad1c8da6cda6f9cab484b20eb9/rows/X170/probes/scale/x170_route.py).

Wave `rmid-walk-a` through `f99921242e1` used plans `251857bbd2d5599d0267abddac1e5afbc23a1aac`, library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, four harness files at `1ca15c3b195c08bf4dbd2c10f4dee542cc291330` and X170 route blob `9b20eaa4244a9ca045f571afb6b1de1a27bd1d3f`. The coordinator verified seven transfers. Linux reported eight CPUs, 31 GiB RAM and no swap. Python 3.13.18, cleverly 0.2.11, one job, six one-thread settings and three native pools each at one. The nine-design control read 8.995361 and the Newton control saw all three planted entries.

| Record | Endpoint | Process seconds / cap | GNU peak KiB | Process high water, bytes |
|---|---|---:|---:|---:|
| [Check](runs/R-res-mid/check-rmid-walk-a.jsonl) | Both controls | 5.79 / 90 | 402,148 | 411,799,552 |
| [grid](runs/R-res-mid/grid.jsonl) | Before initial nuisance fits | 8.04 / 90 | 671,448 | 687,562,752 |
| [binned](runs/R-res-mid/binned.jsonl) | Same stop, rounded times | 8.08 / 90 | 669,932 | 686,010,368 |
| [exact10](runs/R-res-mid/exact10.jsonl) | 24 report rows | 171.27 / 660 | 2,094,788 | 2,145,062,912 |
| [budget10](runs/R-res-mid/budget10.jsonl) | 24 report rows | 172.60 / 660 | 1,119,148 | 1,146,007,552 |
| [tied10](runs/R-res-mid/tied10.jsonl) | 24 report rows | 83.32 / 480 | 616,356 | 631,148,544 |

All six status files and GNU exits were zero. All had completion markers and live samplers. The three completed fits wrote only walk plans and pass telemetry to stderr, consistent with the JSON. The other stderr files were empty. The one captured warning was the expected `grid` fit warning. No sampled descendants, at most three OS threads during fit and six during reporting. Process figures include startup, harness generation, instrumentation and reporting.

## X170-F3 · Price before training

[Historical F3](../library-audit-2026-12-06/findings/X170-F3.md) concerned an unpriced walk at `f29d9f85`. The first R0 fit hit three hours. The [remeasurement](https://github.com/esbraun/cleverly-beta-plans/blob/3b49d2bad7b3adad1c8da6cda6f9cab484b20eb9/rows/X170/scale/remeasure/reading.md) also timed out at R0 after four passes. The subsequent December 17 decision exempts the intrinsic exact-time n × G arithmetic from the old overhead threshold subject to advance pricing, warning, alternatives and documentation. It gives no exemption for unrelated overhead. The [technical reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/continuous-time-survival.md#L264-L287) reports measured costs and calls the price range typical. The warning threshold applies when best-case wall time exceeds an hour.

The point family used p = 100, categorical codes and seed 0. The route drops the generated binary outcome and draws event and censoring times with seed 1700. It fits two causes, horizons 0.5, 1 and 2, ten outer folds, default Cox library and switched variance. Only the two n = 100,000 preflights supply harness L0 for treatment. The three 10,000-unit runs use the engine's own treatment selection despite the harness learner field. `binned` and `tied10` change only observed follow-up to `ceil(10 * time) / 10` within their respective pairs. Both retain the continuous engine.

| Case | Distinct follow-up times overall | Distinct event times through 2 | Priced default / full grid | Point [low, high] walk core seconds | Fit warning |
|---|---:|---:|---:|---:|---|
| grid | 100,000 | 37,911 | 37,913 / 57,980 | 9,857.38 [6,900.166, 22,612.2] | One CostWarning |
| binned | 261 | 20 | 20 / 20 | 5.2 [3.64, 7.8] | None |
| exact10, budget10 | 10,000 | 3,789 | 3,790 / 5,830 | 98.54 [68.978, 227.37] | None |
| tied10 | 180 | 20 | 20 / 20 | 0.52 [0.364, 0.78] | None |

The [full grid](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/survival/engine.py#L1815-L1819) ends at the last target. [Event support](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/survival/engine.py#L2887-L2947) also keeps target positions, explaining the extra two or one. Each completed fit's `grid_size` is the full size and its actual walk used the default size above. Each preview reports 40 exact top-level fits, consistent with [two causes, censoring and treatment per fold](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/survival/engine.py#L1564-L1607). The records do not independently count internal candidate fits. The price appears under serial work with speedup 1, while the overall peak and default core-hours fields are null.

Both preflights stopped at `ContinuousSurvivalTMLE._initial` with no harness calls. The explicit preview itself was quiet. Before that stop, `grid` fit warned of 2.7 core-hours (1.9–6.3), named both grids, marked extrapolation, explained serial execution and offered fewer or earlier targets and `TimeToEvent(grid=...)` with its changed risk target. No empirical check of the 100,000-unit band follows from these stops. Neither rounded call tests the separate binned estimator.

## X170-F4 · Retention, replays and output agreement

[Historical F4](../library-audit-2026-12-06/findings/X170-F4.md) reported a free-memory-dependent cache, about 4.5 GB vs 1.1 GB at 10k in the cold pilots and 8.9 GB at the interrupted R0. The later remeasurement recorded 1.86 GB at the interrupted R0. Its 10k default retained 203 of 455 blocks in 160.5 s (warm median of three) and 1 GB retained 82 in 171.3 s (one warm fit). The [reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/continuous-time-survival.md#L902-L922) describes the extra cost of replay, including the 17-step case. These older numbers have different timing conditions from this packet.

| Pass log | Cold fit wall s | Sum of rounded pass s | Blocks kept / total | Units per block | Passes (initial, step, final) | Cumulative replayed steps at final |
|---|---:|---:|---:|---:|---:|---:|
| [exact10](runs/R-res-mid/exact10.stderr) | 163.4645 | 74.217 | 203 / 455 | 22 | 1, 3, 1 | 1,008 |
| [budget10](runs/R-res-mid/budget10.stderr) | 164.6875 | 76.267 | 82 / 455 | 22 | 1, 3, 1 | 1,492 |
| [tied10](runs/R-res-mid/tied10.stderr) | 75.5017 | 0.405 | 2 / 2 | 6,553 | 1, 8, 1 | 0 |

All converged with 6,377 events, two accepted steps and six halvings. [A pass can try multiple step sizes](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/survival/_chunked.py#L953-L1013). Replay counts are cumulative. The exact-time runs replayed four accepted-step applications per discarded block across passes. All three pass sums fall within the respective price bands, with no twofold point discrepancy. These are logged elapsed subcalls, a limited one-job comparison with the walk prices. Internal nuisance work is unmetered. Neither zero harness calls nor zero calls to the optional subclass prediction counter establishes zero learner time.

The `estimates` records match across budgets for every key, value and variance string, covering 12 regimen risks, six differences and six ratios. Each run reports both experimental and supported labels in aggregate. Changing time resolution changes the data and the outputs, for example arm 0 cause 1 risk at 0.5 goes from 0.13180336047105337 to 0.13074738374989076. There is no equality requirement across time resolutions and no validation of coverage or labels here.

### Memory accounting

All figures below are bytes. After-data RSS is the `build` marker after frame generation. Deltas use the sampled fit peak less that marker and less the `fit` entry RSS respectively. Fit includes the two short stops. The roughly 50 ms samples can miss transient peaks.

| Case | After data | Fit entry | Available at fit entry | Fit RSS / PSS peaks | Above data / above fit entry | Samples |
|---|---:|---:|---:|---:|---:|---:|
| grid | 331,763,712 | 399,007,744 | 32,567,504,896 | 571,641,856 / 568,483,840 | 239,878,144 / 172,634,112 | 4 |
| binned | 330,440,704 | 397,897,728 | 32,568,430,592 | 511,410,176 / 486,732,800 | 180,969,472 / 113,512,448 | 4 |
| exact10 | 272,392,192 | 283,193,344 | 32,672,174,080 | 2,145,062,912 / 2,113,030,144 | 1,872,670,720 / 1,861,869,568 | 2,614 |
| budget10 | 272,998,400 | 282,935,296 | 32,671,326,208 | 1,145,012,224 / 1,132,911,616 | 872,013,824 / 862,076,928 | 2,729 |
| tied10 | 272,785,408 | 282,402,816 | 32,651,513,856 | 422,084,608 / 388,790,272 | 149,299,200 / 139,681,792 | 1,320 |

The input frame was 60,200,132 or 6,020,132 bytes. Historical design size is 8 × n × 103, hence 82,400,000 or 8,240,000 bytes. Each completed fit exceeds eight designs above data (roughly 227, 106 and 18 designs). That comparison flags working memory, without establishing duplicate designs. The 3 GB above-data R0 test remains open because both R0 calls stopped before training. Data generation alone peaked in samples at 676,823,040 and 651,689,984 bytes for the preflights and 543,150,080 for tied10, above those sampled fit peaks.

The archived wrapper calls `peak_bytes(**plan.shape)` without resident blocks. It reports the streamed off-grid prediction of 186,285,824 bytes in both exact-time runs and 185,112,392 with ties. Its `peak_rss_before_walk` values of 630,697,984, 631,312,384 and 631,148,544 are prior process high waters. The [cache calculation](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/survival/_memory.py#L1173-L1248) uses the smaller of 75% available and 2 GiB subject to the streamed working set, or the explicit override, with a 1.15 allocator margin when choosing retention. The 1 GB total process high water exceeds 1 GB while both sampled increments stay below it. The budget sizes working arrays. These records lack a prediction including the chosen blocks, so they cannot establish a prediction miss or verify its exact margin.

No 30k pair, completed R0, 300k, R1, long walk, model-calling variant, all-resident exact-time comparison, p ladder, warm repeat or independent growth measurement is supplied.

### R-132: The continuous-time price describes quadratic growth even on a fixed time grid

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** scale
- **Area:** SURV
- **Component:** ContinuousSurvivalTMLE serial work explanation
- **Location:** [engine.py lines 1651–1669](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/survival/engine.py#L1651-L1669) and [technical reference lines 266–269](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/continuous-time-survival.md#L266-L269)

**What is wrong.** Both rounded previews tell the reader that work grows “about as the square of the units” because observed event times grow with them. The explanation is unconditional even when both displayed grid counts are 20.

**Why it is wrong.** A pass costs about n × G × J. With follow-up recorded in tenths through 2, there are at most 20 positive times. Both grids already contain all 20. With fixed support, horizon and cause count, this part of each pass grows linearly in n. The grid can grow on new data when previously unobserved times appear, time support changes or resolution increases. The usual quadratic description fits many distinct-time samples. A single preview cannot infer the future sampling design.

**Reproduction.** The [seeded route](probes/R/res_mid_routes.py#L49-L59) and [rounding control](probes/R/res_mid_routes.py#L79-L91) were run from the audit directory with `bash briefs/short.sh rmid-walk-a 251857bbd2d5599d0267abddac1e5afbc23a1aac all`. Compare `serial[0].why` and `core_seconds` in [tied10](runs/R-res-mid/tied10.jsonl#L10) and [binned](runs/R-res-mid/binned.jsonl#L10). Their 0.52 and 5.2 second point prices scale with the tenfold unit count. The same wording appears in the [distinct-time control](runs/R-res-mid/grid.jsonl#L10). This is a deterministic preview comparison. The two sample sizes use different treatment learners, and no fit-time slope is inferred.

The point data used seed 0 and the two-cause event and censoring times used seed 1700. Follow-up was rounded upward to tenths. Read the recorded comparisons from the audit directory.

```python
import json
from pathlib import Path

for case in ("tied10", "binned", "grid"):
    lines = Path(f"runs/R-res-mid/{case}.jsonl").read_text(encoding="utf-8").splitlines()
    price = json.loads(lines[9])["serial"][0]
    print(case, price["core_seconds"], price["why"])
```

**Impact.** A reader planning a larger sample with unchanged time resolution could overstate the growth of the walk. The numeric grid-specific prices and warning decisions agree with the design here. No estimate error or missing warning follows.

**Suggested fix.** State the per-pass dependence on units, kept times and causes. Qualify the quadratic case by growth in distinct times and give the fixed-grid case separately. Keep the disclosure that switching estimators to a binned target changes the question.

**Related.** X170-F3 concerned missing advance cost disclosure. This qualification concerns the explanation added with the price. X170-F4 concerned retention. Neither historical defect is reopened by this wording issue.
