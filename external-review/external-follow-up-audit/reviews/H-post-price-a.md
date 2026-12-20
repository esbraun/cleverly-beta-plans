# H2 post-fit price review · attempt a

**Conditional GO for quote 3 only, both L1 refutations on one three-hour serial lease.** The coordinator must release the exact command after checking live spend, capacity, private receipts and cleanup. All other timing, substitutions and successor keys remain on hold. I inspected the [price deposit](../runs/H-post-main/scale-post-main-price-a/) at `b76263ae4e49169fe2fd19e5546be856d498cfc3` against the [design](../briefs/H-post-main-design.md), [supervisor](../briefs/H-post-main.md), [five controls](../H-post-smoke-results.md), [66 pilots and reader](../H-post-pilot-results.md). This review used the stored records and source only. I did not independently download or hash private archives, run the driver, reserve resources or verify live balances.

## Identity and release

Use the [pricing worker's](../runs/wave-scale-post-main-price-a.txt) plans revision `c9d693b52d106cef13ec4559bf662cb91378f9aa` and library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. **The deposit revision already has a different `short.sh`.** That unrelated R addition changes the sheet fingerprint. No timing attempt or missing original pair intervened in the reviewed paths. Before using the pricing revision confirm this remains true in the branch and all private prefixes, including any inflight, no-start, started, orphan or incomplete records.

The coordinator verified five packets. The [boundary record](../runs/H-post-main/scale-post-main-price-a/boundaries.txt) gives 3,499 s → 75, 3,500 s → 0 and failed transfer at 3,500 s → 67. The [546-line check](../runs/H-post-main/scale-post-main-price-a/check.jsonl) shows the pinned host, eight CPUs, no tighter listed ancestor caps, 33,664,737,280 total bytes, 544 ordered keys with the expected partition and passing controls. The [550-line inventory](../runs/H-post-main/scale-post-main-price-a/inventory.jsonl) has 71 measured including the five smoke records, 478 pending and zero invalid. Both R1 keys were pending. Check, inventory and price stderr are empty. The [supervisor](../runs/H-post-main/scale-post-main-price-a/exit.txt) recorded phase done, zero exit, 23 s.

The command below is the only recommended release, on a clean dedicated worker after the brief's syntax checks. Use lowercase attempt `a` only if the run job name and private destination are unused. LIMIT is the remaining lifetime at dispatcher entry less 120 s. Include setup in that clock and enforce external expiry.

```bash
bash briefs/short.sh scale-post-main-run c9d693b52d106cef13ec4559bf662cb91378f9aa "$LIMIT" a run \
    'R1:1-2' 120 5ed26a1adbc7b0d2816ccf4e062c188105b1f0e119f00abcbdda818dd2502418 3
```

## Independent R1 checks

[Quotes 1–3](../runs/H-post-main/scale-post-main-price-a/price.jsonl#L1-L3) agree on each kind's inputs and outputs. The first two are alternatives to the pair. Never run them in addition. Each row uses its own 1k L1 smoke and its own 10k L1 assessment, diagnostics and sensitivity. The [inventory smoke](../runs/H-post-main/scale-post-main-price-a/inventory.jsonl#L4-L5), [numeric trio](../runs/H-post-main/scale-post-main-price-a/inventory.jsonl#L40-L42) and [grouped trio](../runs/H-post-main/scale-post-main-price-a/inventory.jsonl#L70-L72) match the eight dependency digests and the earlier reviewed results. Each base fit used four model fits in 12 wrapper calls and returned one estimate. The smoke previews used no learner calls and the three serial blocks delivered 20 finite draws apiece with zero failures. No synthetic warm repeats or borrowed grouped timings enter the formula.

| Input or projection | Numeric, first | Grouped, second |
| --- | ---: | ---: |
| 1k fit / refutation s | 8.367543 / 486.946071 | 8.318427 / 489.232512 |
| V, 1k preview s | .022338181 | .024158571 |
| r, refutation / 60 / fit | .969910470 | .980218356 |
| Slowest fit by 10k input, s | 9.963155 / 9.730614 / 9.730697 | 9.823027 / 9.790632 / 9.801354 |
| Setup residuals by 10k input, s | 12.221077 / 12.085476 / 12.119732 | 12.035056 / 12.068895 / 12.039040 |
| F / U, separate maxima s | 9.963155 / 12.221077 | 9.823027 / 12.068895 |
| 1k peak / largest 10k peak, bytes | 492,355,584 / 607,387,648 | 475,410,432 / 622,743,552 |
| **Extrap. 10k four-repeat elapsed s** | **2,444.124331** | **2,409.853864** |
| **Extrap. peak bytes** | **4,923,555,840** | **4,754,104,320** |

F is the largest individual fit across the 12 corresponding repeats. U keeps plan and startup in elapsed less all four fit and tool walls. Both F values came from cold assessment. Grouped U came from diagnostics. Both r values floor to one, so the predeclared `U + 4 × (10V + F × (1 + 60 × max(1,r)))` reduces to `U + 40V + 244F`. Ten times the smoke peak dominates both memory estimates. Inner targeting is unresolved and the dedicated R1 allowance applies only here.

Both projections clear 3,300 s and the smallest eligible RSS limit, 28 GiB. Schema 2 uses a fixed 31 GiB planning floor. Require 31–33 GiB actual RAM, eight dedicated vCPUs and no tighter limits, unchanged hold decisions at order creation, actual-host recomputation at admission and exact host total through work and verification. Both entry floors are 4 GiB available. Stop below 3 GiB available, at process-tree RSS of total less 3 GiB or at the whole-cell cap. Recheck at least 3,500 s remaining both before the decision and after its durable upload. A missing or contradictory start requires reconciliation.

Combined S is 4,853.978195 s and two 120 s checkpoint allowances give 5,093.978195 s. One hour plus the ceiling in hours is three. The last-start calculation is 300 + 120 + 2,444.124331 + 120 + 3,500 = 6,484.124331 s, requiring two hours. The larger requirement governs. Each separate quote requires two hours. Three reserved hours cost USD 0.39 at the [guide](../../../guide/study-vm.md) allowance before storage and transfers. No live funds or slot are inferred. The 23 s price job supports setup headroom. It cannot measure a full main gate, inflight, result and verification cycle. Treat 120 s as a planning allowance, confirm it covers known costs, and check actual overhead on the first cell. Reprice if that allowance needs changing.

Require the new manifest, inventory, ordered labels and reconstituted sheet digest before launch. Retain decisions, started records, 1,650 s snapshots, measurement/status pairs, logs, verification and exit receipts. Monitor in the foreground through transfers and cleanup. Reconcile both independently before any extension. Keep 20 placebo, 20 random-common-cause and 20 subset draws on each of four fresh results per kind. Compare block model fits and totals, failed draws, warnings, previews, ratios, clocks and sampled peaks. Measured elapsed ≥330 s holds B and ≥1,100 s also holds A. The projections suggest both holds are plausible. A forecast earns no measured disposition.

## Other quotes and priorities

The [28 lines](../runs/H-post-main/scale-post-main-price-a/price.jsonl) are independent proposals on one snapshot. A is 30k × 100, B is 100k × 20 and C is 100k × 100 in raw columns. Every direct projection uses the proper same-series P, with factors three or ten for A or B. No direct hold, wait, blocked row, split over 12 h or unpriced conditional transition appears. Only quote 25 includes conditional rows. Full 3,300 s scheduling costs for unresolved work are distinct from the lower admission projections.

| Quote | Coverage | Hours | Review |
| --- | --- | ---: | --- |
| 4, 5, 6 | L0 grouped assessment, diagnostics, sensitivity and refutation at A, B or both | 5, 5, 9 | 6 combines the siblings if all four series are priorities. |
| 7, 8 | Same four numeric L0 calls at A or B | 5, 5 | Separate from grouped progress. |
| 9, 16 | Balance and its plot at A and B for L0 or L1 | 5, 5 | Prefer 16 for the clearest follow-up to the L1 excess over fit time. Redraw regimes remain unknown. |
| 10, 11 | L1 assessment, diagnostics and sensitivity on both kinds at A or B | 7, 7 | Six unresolved transitions each. No L1 refutation. |
| 12, 13 | L1 ordinary numeric group at A or B | 11, 11 | Each has 11 standard calls, nine full caps and one prepared E-value plot. For that plot alone the two-curve allowance raises projected work from 3.316 to 6.605 s at A and 11.054 to 22.016 s at B. No rendering slope follows. |
| 14, 15 | Five special numeric L1 calls at A or B | 5, 5 | Three full caps plus binary bounds and repeats under the no-discount fallback. |
| 17, 18, 19 | Grouped L0 sensitivity and refutation at both, A only or B only | 5, 3, 3 | Prefer 17 for both joint-default paths. A and B are only predecessors of later joint work. |
| 20, 21, 22 | Numeric L0 sensitivity and refutation at both, or refutation only grouped or numeric at both | 5, 3, 3 | Choose once by target. Quotes 21 and 22 duplicate parts of 23. |
| 23 | L0 refutations, both kinds at A and B | 5 | Four ready full-cap keys. Best if the encoding comparison takes priority. Overlaps 17, 20, 21 and 22. |
| 24 | L1 grouped sensitivity at A and B | 3 | Two ready full-cap keys. Protects the grouped L1 default path independently of R1. |
| 25 | 13 L0 numeric series at A and conditionally C | 3 | Best immediate coverage per reserved hour. S = 555.111 s, last-start requirement 7,415.413 s. Only A is ready. |
| 26, 27 | 11 L1 standard numeric series at A or B | 2, 2 | S = 1,118.977 and 835.817 s. Direct starts only. Overlap 12 and 13 respectively. |
| 28 | L1 binary bounds and repeats plot at A and B | 2 | S = 2,356.802 s. The modified fits use no H1 proxy. Overlaps 14 and 15. |

**First priority after R1** is to price the work in 25 alongside the grouped default paths in 17 and 24. Select 23 in place of overlapping refutations if the numeric comparison matters more. Protect later joint steps and readout capacity. For 25 the A observations can complete three n sizes with P and C only after verified A receipts, matching standard work and a new gate at C using P and A. The 13 series are support, influence, score equations, E-value, elements, contour, binary bounds and six plots (forest, overlap, influence, repeats, curve and weights). The seven non-plots already have zero P rise, so a segment containing P cannot support a log fit to the RSS increments. B and E are still needed with C for the p axis.

Quotes 26–28 cover the same 13 series at L1 across A and B. Those two coordinates alone complete neither axis. Consider fresh exact combined quotes for disjoint subsets and conditional C when comparing lease costs. The lower B fit allowances in 27 reflect the observed [point](../runs/H-ladder-2/point-L1-100000-20.jsonl) and [survival](../runs/H-ladder-2/surv-L1-100000-20.jsonl) four-fit ratios of .76643 and .79954 against the matching [pilots](../runs/H-ladder-pilot/). They change scheduling only. The admission gates still scale elapsed and peak by ten. Prioritize 16 over the broad 11-hour alternatives if testing the balance timing signal.

## When a new sheet is required

- The [driver](../probes/H2/post_main.py) rebuilds the proposal at order creation. Its digest binds the library pin, 11 script hashes including the dispatcher, all original smoke and pilot digests, literal specification, checkpoint allowance, planning RAM floor, selected dependencies, costs, states and lease. A plans SHA alone is outside this digest. A new SHA still needs explicit review and release. A documentation-only change with identical bound inputs can preserve the sheet. The actual revision is recorded in decisions and checked at work.
- Changing a bound script, selected order or slice, T, relevant measurement, dependency state, signature, projection, proxy contribution or quote arithmetic requires a new quote and review. A new eligible boot can retain the fixed-floor quote only if actual-host holds agree. Never retarget a quote by dropping completed keys, editing a price or joining separate proposals.
- An unrelated completed key need not change the digest. Restore and verify **all** prior attempts and partials anyway. After R1 use a current reviewed revision carrying its complete receipts. Here the changed dispatcher already requires fresh prices at the deposit revision. A selected key already attempted cannot be ordered from its old quote. A formerly conditional dependency measured before a new order changes that proposal. An ordinary conditional successor *inside* its approved order uses the real verified predecessor and must match the quoted work. Changed or unresolved work stops progression for review. After interruption price only untouched keys after reconciliation. No automatic retries or smaller ladders.
