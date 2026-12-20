# H2 post-fit pilot review

**Accept all 66 original pilot cells and the read-only diagnostic. Conditional GO for one read-only price job with its own inventory, subject to coordinator release. HOLD price approval, orders, both L1 refutations and all larger timing cells.** Static review of the [pilot](briefs/H-post-pilot.md) at plans [9b1dc4775fe23d96614296a0cd58a8070783f0bd](runs/wave-scale-post-pilot.txt), library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. No local runs, estimator calls or resource operations in this review.

## Reader gate

The [check worker](runs/wave-scale-routes-check.txt) identifies plans `626d265f7794e46b2060bf12b27d54adfff12e25`. Its [combined check](runs/H-routes/scale-routes-check.jsonl) at `0b0c4b3cc0814432c999bdfe63de8b8a8c455c23` has two lines, correct library pin, mode and host, passing controls and 544 keys. [Time](runs/H-routes/scale-routes-check.time) was 0.76 s, status zero and stderr empty. Check mode returns before the live ledger. The [earlier shell boundary checks](reviews/H-post-routes-remediation.md) remain separate.

The [coordinator record](handoff.md#december-20--0450-pacific) reports verification of the 67 private pilot receipts (environment and 66 pairs), no surviving work, main attempts or exceptional dispositions. The [five smoke controls](H-post-smoke-results.md) include the raw refusal. The [reader brief](briefs/H-post-routes.md) required stopped timing, a fresh job prefix and the immutable pushed deposit as REV. The one authorized diagnostic was

```bash
bash briefs/short.sh scale-routes-pilot "$REV" pilot
```

The reviewed snapshot is `07708115a8ee4c866ef43016eab284a173b6fb48`. Its H1 references, H1/H2 probes and main evidence tree are unchanged since the combined check. The only [dispatcher](briefs/short.sh) edits add R jobs. The pilot measurement, original verifier, learner wrappers and pilot supervisor match the launch revision. Changes under the pilot receipt paths from launch are exactly the environment and 66 new JSONL/status pairs. The smoke files remain intact. Private archives and actual host cleanup are outside this repository review.

## Diagnostic reconciliation

The [diagnostic worker](runs/wave-scale-routes-pilot.txt) used that snapshot. Deposit `c9d693b52d106cef13ec4559bf662cb91378f9aa` has [status zero](runs/H-routes/scale-routes-pilot.status), empty stderr and [0.87 s elapsed](runs/H-routes/scale-routes-pilot.time). The [680-line ledger](runs/H-routes/scale-routes-pilot.jsonl) has the expected host and controls on lines 1–2, five smoke outcomes on 3–7, 544 distinct manifest keys on 8–551, 60 n and 60 p rows plus eight grouped summaries on 552–679 and the complete pilot footer on 680. The footer counts **66 measured and 478 pending** outside smoke. The [original verifier](probes/H2/post_cells.py) and [independent reader arithmetic](probes/H2/post_routes_work.py) agreed on the recorded measurements, sequence, count bounds, cold and componentwise warm medians, paired ratios and RSS denominators.

**No slope or extrapolation.** All 26 nonempty segment lists contain only P at n = 10,000 and p = 100. Each learner contributes support, influence, score equations, E-value, elements, contour, binary marginal bounds and plots of forest, overlap, influence, repeats, curve and weights. Each overhead and RSS fit is withheld for fewer than three comparable sizes. The seven non-plot operations at both levels also have zero maximum sampled rise. All p segments are empty. Seven categorical series reach only 10,000 × 148 encoded. L1 grouped refutation has no maximum. Both J and K remain pending in every grouped series.

The empty `review_price` list means no **additional** alert on a route marked `pilot_fixture`. The remaining 40 measured keys have unresolved work alongside the 478 pending keys. No repeat disagreement or prediction-only access surfaced. Across both learner levels the unresolved reasons are as follows.

- Balance and its plot lack the tested family and actual reference. With every column eligible, the two-arm scenario gives width 606, batch 5,005 and a reduction from 80,000 to 55,848 draws. This is conditional only.
- Assessment, diagnostics, nuisance models and calibration plots lack tested members, omitted rows, slopes, work rows or solver details. Assessment and sensitivity also inherit unknown robustness solver paths from omitted confounding and robustness value, as do those separate calls.
- Tilt, tipping and truncation lack internal solve, search or targeting paths. The sensitivity plot inherits truncation uncertainty and lacks grid selection and interval details. For the confounding plot the E-value preparation is stable and only the optional limit curve remains unknown. Permit the [two-curve allowance](briefs/H-post-main.md#work-changes-and-receipt-review) solely for scheduling while this remains the only uncertainty.
- Benchmark, simulated confounding and both L0 refutations have the expected counts but lack inner targeting paths. Keep the full 3,300 s scheduling allowance for unresolved transitions absent a reviewed bound, with the two deferred L1 refutations priced under R1. Review affected predecessors before successors.

## Original receipts

All **66 cells completed** with status zero. L0 provides 30 numeric and four grouped cells, L1 29 and three. Both L1 refutations are absent by design. There were 264 paired fit/tool calls and 24 separately timed preparations or previews. No guard, refusal, timeout, crash, partial, count discrepancy or more-than-twofold miss appears. Whole-cell elapsed ranged from [11.28 s](runs/H-post/evalue-num-L0-10000-100.jsonl) to [173.69 s](runs/H-post/simulate-num-L1-10000-100.jsonl). Plan times ran about 0.084–0.104 s.

The [worker](runs/wave-scale-post-pilot.txt) used Debian 12, Python 3.13.18, cleverly 0.2.11 at the library pin, NumPy 2.5.4, pandas 3.1.1, SciPy 1.18.1, scikit-learn 1.9.1, CatBoost 1.2.10, matplotlib 3.11.2 and psutil 7.2.2. Headers report eight CPUs in affinity, 33,664,729,088 bytes RAM, six native limits of one, two folds, one job and seed 402. L0 uses five supplied columns. L1 uses the full width, 500 depth-six trees and eight requested threads. These fields do not measure thread enforcement.

Each fit returned one finite estimate. Width was 100 for numeric or 148 with 99 numeric columns and x99__c001 through x99__c049. The [grouped input](probes/H2/post.py) collapses 500 original levels to 50. The 500-level raw refusal remains a separate smoke observation. First estimates agree within each fixture to the displayed precision.

| Fit input | L0 estimate | L1 estimate | Planned model fits | Observed fits / wrapper calls per fit |
| --- | ---: | ---: | ---: | ---: |
| Numeric continuous | .520133 | .523210 | 4 | 4 / 12 |
| Grouped continuous | .520133 | .524875 | 4 | 4 / 12 |
| Binary | .115053 | .115128 | 4 | 4 / 12 |
| Binary with missing outcomes | .108905 | .107953 | 6 | 6 / 18 |
| Two splits | .521032 | .523071 | 8 | 8 / 24 |
| Two-time survival | −.018950 | −.020070 | 6–10 | 10 / 24 |

### Returned work

- Each [assessment](runs/H-post/assess-num-L1-10000-100.jsonl) had the same membership as the two separate default calls. Of seven diagnostic entries, support returned a payload, nuisance models returned a **warning** with payload and score equations recorded `passed`. Corrections did not apply to this estimator. Truncation, refutation and learner checks were deferred. The sensitivity report had ten entries. Omitted confounding, robustness value, elements, contour and E-value returned payloads. Benchmark, simulated confounding and continuous marginal bounds were deferred. Missingness and tipping did not apply to the complete outcome. No unavailable member. Deferred or inapplicable members earn no timings. The separate support call returned a `PositivityReport`. The frozen fields do not record the estimate's inferential support label, warning text, individual calibration findings or the claim a user would see.
- Captured Python warning maps were empty throughout. That is consistent with a report-level nuisance warning. Support, nuisance, influence, score, truncation and non-refitting sensitivity and plot calls had no supplied learner access. No prediction-only case appears. The balance, contour, binary marginal bounds, missingness and truncation tables respectively had 100, 400, 3, 11 and 8 rows. Both [L0](runs/H-post/tipping_gamma-num-L0-10000-100.jsonl) and [L1](runs/H-post/tipping_gamma-num-L1-10000-100.jsonl) returned no tipping crossing on any repeat, an allowed search result. Binary marginal bounds give no timing for continuous quantile fits.
- Each benchmark dropped x1 and used one full replay, four model fits and 12 wrapper calls. Each simulated grid returned four cells with zero failures, the anchor and three full replays, 12 fits and 36 calls. No planning or preparation stage accessed a learner.
- Every [numeric](runs/H-post/refute-num-L0-10000-100.jsonl) and [grouped](runs/H-post/refute-cat-L0-10000-100.jsonl) L0 refutation matched the seed-402 preview. For each of placebo, random common cause and subset there were 20 finite draws and zero failures. Each complete call made 60 successful four-model refits, 240 model fits against 160–240 and 720 wrapper calls. In [serial order](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/validation/refute.py#L7058-L7078) the 20-entry sums are 80, 80 and 80 against 40–80, exactly 80 and 40–80. Only model fits are attributable by test. The [uncached preview](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/assessment.py#L4831-L4837) could warm imports.
- All 80 figures drew data. Balance and curve used one of two axes, sensitivity and weights two of two, the other six plots one of one. The sensitivity plot used the same repeat's eight-row truncation input and confounding used its E-value. Neither axis counts nor those payload types identify every rendered curve.

### Refitting work and separate input clocks

Each triple is wall / learner interval union / residual seconds, cold then componentwise medians of repeats 1–3. The residual includes instrumentation and work outside supplied learners. Raw intervals are unavailable. The last column is separate from operation wall and had zero learner time.

| Operation | Cold | Warm | Warm paired ratio | Preview or preparation s, cold / warm |
| --- | --- | --- | ---: | ---: |
| L0 refute numeric | 2.651 / .412 / 2.240 | 2.651 / .412 / 2.239 | .737 | .02487 / .02194 |
| L0 refute grouped | 3.407 / .440 / 2.967 | 3.376 / .432 / 2.945 | .688 | .03617 / .03345 |
| L0 benchmark | .055 / .007 / .047 | .052 / .007 / .045 | .846 | — |
| L1 benchmark | 9.453 / 9.399 / .055 | 9.483 / 9.430 / .053 | .986 | — |
| L0 simulate | .169 / .033 / .136 | .167 / .033 / .134 | .833 | — |
| L1 simulate | 30.207 / 30.046 / .161 | 30.267 / 30.113 / .155 | .99970 | — |
| L0 plot sensitivity | .917 / 0 / .917 | .163 / 0 / .163 | 2.673 | .38542 / .11139 |
| L1 plot sensitivity | .903 / 0 / .903 | .165 / 0 / .165 | .0173 | .11349 / .11856 |
| L0 plot confounding | .840 / 0 / .840 | .086 / 0 / .086 | 1.425 | .00338 / .00205 |
| L1 plot confounding | .837 / 0 / .837 | .086 / 0 / .086 | .0090 | .00333 / .00198 |

### Other operations with no supplied learner calls

These are the remaining cold / warm median operation seconds where no repeat exceeded the fit, excluding the prepared plots above. Dashes point to the excess table below. Operation residual equals wall in every entry. The robustness value's recorded length of three counts dictionary entries, separate from the tabular counts above.

| Operation | L0 | L1 |
| --- | ---: | ---: |
| Assessment, numeric | — | .39827 / .36659 |
| Assessment, grouped | — | .38946 / .36608 |
| Diagnostics, numeric | — | .36585 / .34019 |
| Diagnostics, grouped | — | .36385 / .34153 |
| Sensitivity, numeric | .02601 / .02424 | .02573 / .02424 |
| Sensitivity, grouped | .02572 / .02420 | .02811 / .02422 |
| Support | .00772 / .00638 | .00775 / .00631 |
| Nuisance models | — | .34428 / .33394 |
| Influence | .00181 / .00174 | .00184 / .00177 |
| Score equations | .00237 / .00108 | .00232 / .00109 |
| Truncation curve | — | .11294 / .11177 |
| E-value | .00329 / .00188 | .00340 / .00201 |
| Elements | .00336 / .00203 | .00354 / .00205 |
| Robustness value | .01074 / .00927 | .01089 / .00923 |
| Contour | .00492 / .00370 | .00475 / .00364 |
| Binary marginal bounds | .01658 / .01504 | .02133 / .01474 |
| Missingness | — | .13638 / .13429 |
| Tipping gamma | — | .78087 / .77396 |
| Omitted confounding | .01284 / .01133 | .01280 / .01124 |
| Plot forest | — | .79666 / .05128 |
| Plot overlap | — | .85025 / .10877 |
| Plot calibration | — | 1.15701 / .40341 |
| Plot influence | — | .80373 / .06705 |
| Plot repeats | — | .86517 / .05721 |
| Plot curve | — | .84007 / .09486 |
| Plot weights | — | .95129 / .21593 |

## Comparisons with the paired fit

These are first calls on fresh results from the [measurement worker](probes/H2/post.py). The [original records](runs/H-post/) keep one plan and a cold and three warm fit/operation pairs for each key. Wall times in seconds below show cold / median warm. Ratios give cold, warm 1, 2 and 3, then their warm median, dividing operation wall by the number of actual full refits if positive, then by the same repeat's fit wall. Medians of paired ratios can differ from quotients of medians. These are all cells exceeding one in **any** repeat. Unmarked inputs are numeric.

| Operation | Fit s | Operation s | Paired ratios 0, 1, 2, 3 | Warm median |
| --- | ---: | ---: | --- | ---: |
| L0 assess | .194 / .059 | .398 / .367 | 2.048, 6.231, 6.245, 6.184 | 6.231 |
| L0 assess grouped | .212 / .081 | .397 / .370 | 1.869, 4.732, 4.530, 4.596 | 4.596 |
| L0 diagnostics | .191 / .059 | .369 / .342 | 1.928, 5.773, 5.794, 5.790 | 5.790 |
| L0 diagnostics grouped | .213 / .078 | .369 / .344 | 1.733, 4.460, 4.397, 4.376 | 4.397 |
| L0 nuisance models | .193 / .060 | .355 / .341 | 1.833, 5.690, 5.668, 5.766 | 5.690 |
| L0 truncation curve | .191 / .059 | .380 / .108 | 1.992, 1.794, 1.831, 1.823 | 1.823 |
| L0 balance | .192 / .059 | 18.956 / 18.953 | 98.539, 314.080, 320.307, 324.198 | 320.307 |
| L1 balance | 9.739 / 9.664 | 18.960 / 18.971 | 1.947, 1.951, 1.972, 1.965 | 1.965 |
| L0 missingness | .211 / .083 | .110 / .108 | .519, 1.301, 1.323, 1.311 | 1.311 |
| L0 tipping gamma | .215 / .085 | .738 / .468 | 3.438, 5.385, 5.509, 5.521 | 5.509 |
| L1 simulated confounding | 10.260 / 10.092 | 30.207 / 30.267 | .98140, .99970, 1.00622, .99564 | .99970 |
| L0 plot forest | .195 / .061 | .890 / .052 | 4.572, .817, .841, .854 | .841 |
| L0 plot overlap | .194 / .060 | .855 / .108 | 4.409, 1.739, 1.805, 1.820 | 1.805 |
| L0 plot balance | .194 / .060 | 20.102 / 19.320 | 103.522, 316.103, 320.930, 320.525 | 320.525 |
| L1 plot balance | 9.688 / 9.596 | 20.041 / 19.178 | 2.069, 2.000, 1.998, 2.009 | 1.99953 |
| L0 plot calibration | .194 / .060 | 1.164 / .411 | 5.997, 6.785, 6.859, 6.872 | 6.859 |
| L0 plot influence | .193 / .061 | .802 / .067 | 4.155, 1.068, 1.119, 1.092 | 1.092 |
| L0 plot repeats | .216 / .083 | .798 / .058 | 3.687, .685, .693, .708 | .693 |
| L0 plot sensitivity | .195 / .061 | .917 / .163 | 4.714, 2.585, 2.735, 2.673 | 2.673 |
| L0 plot confounding | .194 / .060 | .840 / .086 | 4.325, 1.367, 1.425, 1.429 | 1.425 |
| L0 plot curve | .543 / .398 | 1.111 / .092 | 2.047, .231, .230, .231 | .231 |
| L0 plot weights | .531 / .392 | .943 / .204 | 1.776, .516, .520, .525 | .520 |

**Balance deserves priority for §7.** [Standalone](runs/H-post/balance-num-L1-10000-100.jsonl) and [drawn from a fit](runs/H-post/plot_balance-num-L1-10000-100.jsonl) consistently exceed even the CatBoost fit, with zero supplied learner calls. [The plot](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/plotting/_weights.py#L607-L613) obtains the table internally. The two timings overlap in scope. [Diagnostics guidance](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/assessment.md) already explains redraws, links the cost and suggests passing the computed table to the plot. The [default cap](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/validation-methods.md#L236-L244) prices redraw work at roughly 30 s on one thread, with a normal fallback. The observed ratio is real even though neither a cap breach nor excess growth follows from this single size.

At L0 the standalone nuisance check alone takes about as long as the diagnostic battery. The [guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/assessment.md#run-the-slower-checks-before-you-report) describes unflagged assessment as fast because it fits no new model. Its zero supplied fits coexist with about 0.37 s of warm work. Truncation, tilt and tipping can require repeated updates. Plot clocks include imports inside the call and Agg draw. Forest, repeated splits, survival curve and weights exceed only when cold. Warm influence exceeds by about 6 ms. The [L1 simulation](runs/H-post/simulate-num-L1-10000-100.jsonl) exceeds by 0.62% in one warm repeat, with 30.113 s median learner time and 0.155 s median residual per grid. Retain that observation as variable near parity. No sustained excess per refit appears. Keep the measured comparisons for the [scale review](H-post-theory.md) without assigning a growth law, documentation defect or statistical verdict.

The assessment comparison adds Linux evidence to [H2-001](H2.md), already EFA-006. The point balance comparison alone cannot demonstrate a return of [X177-F4's old redraw pricing error](../library-audit-2026-12-06/findings/X177-F4.md), [X181-F4's longitudinal mask cost](../library-audit-2026-12-06/findings/X181-F4.md) or [C5's earlier design copying](../scaling-review-2026-12-03/diagnostics.md#L77-L83).

## Sampled process-tree memory

The largest absolute whole-cell peak was [758,652,928 bytes](runs/H-post/plot_balance-num-L1-10000-100.jsonl) on L1 plot balance, warm 1. The largest operation **increment** came in that cell's cold repeat, 230,596,608 bytes above 497,430,528, or 28.825 design units. The peak repeat's increment was 23.907 units. Denominators were 8,000,000 bytes numeric and 11,840,000 grouped, using eight times the larger of encoded and largest supplied matrix element counts. Review every repeat because the highest retained base need not precede the largest allocation.

- Every L1 cold fit exceeded eight units, ranging from 14.49 on grouped sensitivity to 24.41 on numeric robustness value. No L0 fit, warm fit, plan, preview or preparation exceeded eight.
- Both levels exceeded eight on all repeats of numeric assessment, diagnostics, nuisance models, calibration plot, balance and balance plot. The first four reached 11.33 units or less. Both balance operations remained above 22 units even warm.
- Grouped assessment and diagnostics crossed only in repeats 2 and 3 at both levels, up to 8.28 units. No other operation crossed. Zero rises are retained, including on grouped L1 sensitivity.

These are sampled increments with a fitted object retained during post-fit work. The [balance budget](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/validation-methods.md#L242) describes batched arrays. Native learner, rendering and calibration workspaces, allocator reuse and missed spikes complicate attribution. The [eight-copy question](../external-follow-up-audit.md#7-lens-c-scale-appropriate-to-each-method) remains open pending a direct buffer witness.

## Live pricing and main

**Read-only price preflight only.** At `c9d693b52d106cef13ec4559bf662cb91378f9aa` the pricing path and inputs are unchanged since the diagnostic snapshot. The intervening manual forecast-floor change affects the final reader and synthetic fixture only. Require its new control before relying on any manual disposition. The [supervisor](briefs/H-post-main.md) repeats the shell boundaries and controls, 546-line manifest and 550-line inventory before producing prices. A separate inventory lease is unnecessary. Require both diagnostic packet hashes, process and worker cleanup, a new private job prefix and attempt, clean pins, exact reviewed slices, a checkpoint allowance T of at least eight seconds covering actual transfer and verification work, live budget and fleet checks and coordinator release. Keep a dedicated eight-vCPU, 32-GiB worker, one hour including setup, the 120 s dispatch deduction, external expiry and foreground monitoring through transfer. Verify all packets, statuses, stderr, boundaries, final exit and cleanup. No approved price, reservation for timing, order, timing successor, final disposition or restart follows from this read.

- Keep the numeric L1 smoke refutation with numeric L1 assessment, diagnostics and sensitivity. The three pilot fits took 9.963, 9.731 and 9.731 s cold, 9.569, 9.562 and 9.555 s median warm. Their whole-cell peaks were 607,387,648, 604,897,280 and 496,283,648 bytes.
- Match the grouped L1 smoke only to the grouped L1 trio. Its corresponding fit walls were 9.823, 9.791 and 9.801 s cold, 9.652, 9.655 and 9.634 s median warm. Peaks were 606,396,416, 622,743,552 and 536,723,456 bytes.
- Neither trio measures L1 refutation at 10k. Review each R1 independently using its own smoke preview, per-refit ratio and peak and the actual slowest individual fit (9.963155 s numeric and 9.823027 s grouped), largest setup residual and peaks across its three 10k inputs. Preserve the [design's](briefs/H-post-main-design.md) separate admission, lease, actual-host, budget and successor gates.
- Prioritize quotes for `R1:1-1`, `R1:2-2` and their joint dedicated `R1:1-2` alternative. The direct A and B grouped L0 siblings are `A0:1-4,A0:35-38`. Standalone and drawn balance together at A and B are `A0:14-14,A0:27-27,A0:48-48,A0:61-61` or `A1b:6-6,A1b:15-15,A1b:27-27,A1b:36-36`. Keep nonstandard conditional successors out of orders and split oversized quotes. Only 13 fixed numeric operations per level currently have an initial candidate for a comparable segment. Each successor still needs its own admission and matching work.
