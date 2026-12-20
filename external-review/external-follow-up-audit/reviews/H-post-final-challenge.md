# H2 final post-fit readout challenge

**Accept the measured comparisons and only the fitted segments below.** The strongest §7 signal is one balance calculation exposed by two entry points. Report it prominently even with the method-specific exception below. The ledger adds evidence to EFA-006. I find no independently established new S1 or S2. This is a static challenge of the deposited reader, receipts and source, without a fresh timing or finding reproduction.

## What closed

The [worker record](../runs/wave-scale-routes-hfinal-final-a.txt) identifies library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` and plans `4be041379c16faae41df02788242d03fdb5db824`. The [readout at deposit 1599b1eaf28](../runs/H-final/scale-routes-hfinal-final-a.jsonl#L680) includes controls, five smoke entries, product keys on lines 8–551, axes on 552–679 and the complete footer. The [reader](../probes/H2/post_final.py#L299-L331) aggregates occurrences from product keys only. Smoke alerts are outside both totals. Reader runtime and RSS describe ledger processing.

| Level | Measured | Budget deferred | Forecast hold | Blocked |
|---|---:|---:|---:|---:|
| L0 | 88 | 68 | 0 | 116 |
| L1 | 36 | 63 | 4 | 169 |

The [66 pilots](../H-post-pilot-results.md), [two R1 calls](../H-post-R1-results.md) and [56 run-b cells](../H-post-run-b-results.md) account for 124 measured keys. The other 420 have [explicit dispositions](../H-post-disposition-review.md). A hold or blocked dependency supplies no evidence of runtime failure or success. Even among measurements the footer lists 46 with unresolved work, including calibration, changing report members, redraw decisions and inner solver paths. Empty price-review and Python warning summaries do not resolve that work, report-member warnings, advance disclosure, statistical validity or actual thread concurrency.

## Why 91 memory alerts

The [stage check](../probes/H2/post_routes_work.py#L205-L228) tests sampled process-tree peak minus that stage's base, divided by eight bytes times the larger of row count times encoded width and the largest supplied matrix element count. Each stage and repeat above eight such units contributes once.

| Where | Occurrences | Evidence |
|---|---:|---|
| Cold L1 fit | 35 | All 34 numeric or grouped 10,000 × 100 pilot-size L1 keys including R1, plus [grouped A sensitivity](../runs/H-final/scale-routes-hfinal-final-a.jsonl#L112) at 8.012685 |
| Numeric pilot operation | 48 | All four repeats at both levels for assessment, diagnostics, nuisance models, calibration plot, balance and balance plot |
| Grouped pilot operation | 8 | Repeats 2 and 3 at both levels for assessment and diagnostics |

No warm fit, L0 fit, plan, preparation or preview contributes. The [L1 balance plot](../runs/H-post/plot_balance-num-L1-10000-100.jsonl) rose 230,596,608 bytes over 497,430,528 cold, or 28.825 units. Both balance routes exceeded 22 units even warm. Compare the larger absolute whole-cell peak of 1,168,367,616 bytes on the [L0 curve at 100,000 × 300](../runs/H-final/scale-routes-hfinal-final-a.jsonl#L380). Relative rise and absolute feasibility are different questions. Retained objects affect the baseline. Redraw batches, native allocations, calibration and rendering can occupy that space, allocator reuse can hide increments, and polling can miss peaks. A simultaneous live-buffer inventory is still needed to establish undocumented duplication of the design. The ratio alone neither establishes nor rules out the §7 copy defect.

## Why 84 wall alerts

[Pairing](../probes/H2/post_routes_work.py#L249-L266) uses operation wall divided by the greater of one and the number of full refits, then by the same repeat's fresh fit wall. Each ratio strictly above one counts. The warm summary takes the median of ratios for repeats 1–3. Dividing separately reported warm medians can give a different value. Repeat 0 is cold. Plan, preview and separate input preparation are outside this comparison. Drawing includes the Agg canvas. The sensitivity and confounding figures use prepared inputs. A call with no supplied learner access can still perform substantial internal work.

| Pattern | Occurrences | Reconciliation |
|---|---:|---|
| 17 pilot keys with warm median above one | 67 | Sixteen keys crossed in every repeat. L0 missingness crossed only in the three warm repeats. |
| Cold-only plots | 15 | Four pilot keys (forest, repeats, curve, weights) and [eleven later L0 keys](../H-post-run-b-results.md#numeric-results) (forest, overlap and influence at A, B and C, repeats at A and B) |
| Isolated L1 refit ratios | 2 | Numeric simulation warm 2 at 1.00622, median .99970. Grouped R1 refutation warm 2 at 1.025621, median .992887. |

Refutation divides the whole call by 60, with 20 draws apiece in the three serial blocks. The 240 supplied model fits agree with the 160–240 preview. Benchmark and simulation use one and three full refits respectively. These ratios include residual work and do not isolate a refutation test or an individual retraining. The isolated crossings warrant reporting as near parity. There is no sustained per-refit excess in these observations. Budget for the full grid even at parity. [Grouped R1](../H-post-R1-results.md#what-was-measured) took 612.344 s median warm.

## Disposition of the sustained signals

The [pilot paired table](../H-post-pilot-results.md#comparisons-with-the-paired-fit) supplies all 17 warm-median crossings. Apply [§§4, 7 and 9](../../external-follow-up-audit.md) together.

- **Point balance and balance plot from a fit** crossed at L0 (320.307× and 320.525×) and L1 (1.965× and 1.99953×). At L1 warm operation medians were 18.971 and 19.178 s against 9.664 and 9.596 s for the fits. The [plot resolves a fit into a balance table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/plotting/_weights.py#L607-L613). These measurements overlap. They cannot price rendering an existing table. I would use the documented redraw envelope here in place of a one-fit ceiling. The [guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/assessment.md#L297-L318) describes repeated treatment draws, links cost and recommends table reuse. The [reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/validation-methods.md#L242) prices default draws within 30 s, describes 256 MB batches and a normal fallback, and gives `draws=0` for differences alone. The price is a deterministic work budget. Observed time around 19 s does not show that the price understates actual work or that [X177-F4](../../library-audit-2026-12-06/findings/X177-F4.md) recurred. Nor does one size verify pricing, memory bounds or the switch. A serious new finding would need independent evidence such as actual selected draws and method versus predicted cost across the switch, or unexplained simultaneous buffers.
- **Assessment, diagnostics, nuisance models and calibration plot** crossed at L0. Numeric medians were 6.231×, 5.790×, 5.690× and 6.859×. Grouped assessment and diagnostics reached 4.596× and 4.397×. The [calibration figure from a fit](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/plotting/_diagnostics.py#L228-L242) requests the nuisance report. This is consistent with the profiled first-call cost and misleading speed expectation in [H2-001, EFA-006](../H2.md). Keep the sibling measurements visible without assigning every second to the same kernel or opening four duplicate findings.
- **Truncation, missingness and tipping gamma** reached 1.823×, 1.311× and 5.509× at L0. The corresponding warm calls took .108, .108 and .468 s. Compare these methods against their repeated update, tilt or search work. The observed eight truncation rows, eleven missingness rows and no tipping crossing do not count inner solves. A single lightweight-fit wall does not bound that work. Retain these §7 exceedances with the unresolved work caveat.
- **Overlap, influence, sensitivity and confounding plots** reached 1.805×, 1.092×, 2.673× and 1.425× at L0. Use the cost of preparing marks and drawing the requested figure as the comparison for rendering. Warm calls took .067–.163 s. Overlap and influence have larger numeric measurements without warm excess. Cold latency remains user-visible, but the timings cannot separate imports from rendering. No larger-size inference follows for the two prepared-input figures.

## Supported scale statements

[Axis construction](../probes/H2/post_final.py#L250-L297) and [segment rules](../probes/H2/post_routes.py#L179-L222) support **26 overhead slopes across 13 L0 numeric tools**. At width 100 the three row counts are 10k, 30k and 100k. At 100k rows the three widths are 20, 100 and 300. These are log-log fits of warm median operation wall less instrumented learner time per repeat, conditional on matching work. Support, influence, score equations, E-value, elements, contour, binary marginal bounds and six plots (forest, overlap, influence, repeats, curve, weights) qualify. The largest row slope was .92582 for [support](../runs/H-final/scale-routes-hfinal-final-a.jsonl#L560) and the largest width slope .01409 for [E-value](../runs/H-final/scale-routes-hfinal-final-a.jsonl#L573). No fitted segment shows superlinear overhead.

The **13 rise slopes** use maximum sampled operation increment including cold, for the six plots on both axes and binary marginal bounds on width alone. A zero at any contributing size prevents that regression. Tiny negative slopes do not show resource savings. Three points cannot establish asymptotic complexity. No slopes follow for L1, grouped inputs, balance, assessment or refutation. No claim follows for the missing joint extremes, one million rows or 1,000 columns.
