# H2 price-b review

**Conditional GO for quote 17 only, on one seven-hour lease.** Require separate coordinator release after current budget, fleet, isolation, credentials, custody and expiry checks. No release of any competing quote, R1x key or later wave. I inspected the [price deposit](../runs/H-post-main/scale-post-main-price-b/) at `713b1ff4016d8b9624f278a5230087a2075df2c1`, the [design](../briefs/H-post-main-design.md), [supervisor brief](../briefs/H-post-main.md), [pilot review](../H-post-pilot-results.md) and [R1 read](../H-post-R1-results.md). Static review only. The coordinator reports five verified packets and checks of the 73 inventory digests and 71 original prerequisites. I did not repeat private reconciliation, run probes or authorize a worker.

## Exact proposal

Use [line 17](../runs/H-post-main/scale-post-main-price-b/price.jsonl#L17), schema 2, T = 120 s, library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, [pricing revision](../runs/wave-scale-post-main-price-b.txt) `7d50aaff3f08dd920a815d9a277e32e42b4df405`. I verified the SHA-256 of the serialized sheet against the quoted digest below. Its eleven script identities agree with the launch sources, including dispatcher `13db826c76e239f5bba5e4371c973e3e73f939a3b895e0eebabd67f27ee67d8f`. Local Windows post_routes_work.py has mixed line endings. Its LF text matches the quoted digest and Git records LF. Use a fresh clean Linux checkout at the pricing revision. Never copy Windows working files to the worker.

After the brief's syntax checks, use this command only if attempt b and the private destination are unused. LIMIT is remaining lifetime at dispatch less 120 s, including setup. Use the exact specification without line breaks inside the quotes.

```bash
bash briefs/short.sh scale-post-main-run 7d50aaff3f08dd920a815d9a277e32e42b4df405 "$LIMIT" b run \
  'A0:3-4,A0:9-9,A0:11-12,A0:15-16,A0:18-19,A0:25-26,A0:29-30,A0:33-34,A0:43-43,A0:45-46,A0:49-50,A0:52-53,A0:59-60,A0:63-64,A0:67-68,A0:77-77,A0:79-80,A0:83-84,A0:86-87,A0:93-94,A0:97-98,A0:101-102,A0:145-145,A0:147-148,A0:151-152,A0:154-155,A0:161-162,A0:165-166,A0:169-170,A1a:3-3,A1a:9-9' \
  120 7f65e96986573d8444dedd3906d251cfe9f9e47bcaeefde4e29d91cf76b9ccbc 7
```

## Why 17

The 56 keys include 30 ready and 26 conditional, with no hold, wait, blocked or unpriced conditional successor. The 52 L0 numeric keys cover A, B, C and E for 13 series. P, A and C can supply three sizes at p = 100. B, C and E can supply three widths at n = 100,000. The grouped defaults add sensitivity at A under both learners, refutation at A under L0 and sensitivity at B under L1. This preserves a matched learner comparison at A and both first steps toward L1 grouped sensitivity. L0 grouped B and all joint sizes remain open. No path here measures a joint extreme.

[Lease arithmetic](../probes/H2/post_main_plan.py) agrees with the numeric subtotal of 1,527.471486 s in quote 8 and four full 3,300 s allowances. S = 14,727.471486 s. Including 56 checkpoints gives 21,447.471486 s, just 152.529 s below six hours before adding the prescribed hour. The last allowance is 3,300 s. Setup 300, dispatch 120, S less that last allowance, 55 checkpoints and 3,500 s reserve give 21,947.471486 s. Both rules require seven hours. The last-start margin is 3,252.529 s. The small margin in the first calculation matters if measured checkpoint costs increase. The prior run's 4,992 s supervisor clock versus 2,436.736 and 2,512.335 s measurement clocks supports 120 s for planning, with limited evidence about repeated transfers. Reprice if known allowances increase.

| Other quotes | Trade-off under seven hours |
|---|---|
| 6 | Same 52 numeric keys and total cost. Exchanges L1 sensitivity for L0 grouped B sensitivity and refutation. Better for L0 joint prerequisites but no L1 comparison. Last allowance only 114.887 s. Last-start requirement 25,132.584 s leaves 67.416 s before the final gate transfer and any slippage. |
| 7, 8 | Six or four hours with both numeric axes. Lose both grouped L0 calls or all grouped calls. Prefer 7 if the seven-hour reservation cannot be supported, subject to fresh review and release. |
| 4, 5, 16, 19 | Retain subsets of the width path. In 16 the same grouped coverage costs seven hours with seven fewer complete numeric width series. |
| 2, 3, 9, 11, 14, 15, 18, 20–22 | Narrower coverage of numeric axes or grouped calls. A paired B without E cannot complete the three-point width series. |
| 10, 12 | Useful for the existing balance signal or L1 coverage, respectively. Neither provides the same two-axis and grouped evidence. Keep balance as an explicit follow-up. |
| 1, 13 | Eight hours, outside this reservation. |

## Controls and gates

The [check](../runs/H-post-main/scale-post-main-price-b/check.jsonl) reports eight CPUs in affinity, 33,664,737,280 total bytes, unlimited listed ancestor quotas, Debian 12, Python 3.13.18, matplotlib 3.11.2 and six native limits of one. The 546 lines include the 544-key partition and passing [controls](../probes/H2/post_main_checks.py) covering admission equality, missing versus blocked dependencies, changed work, binding and interrupted evidence. [Transfer controls](../runs/H-post-main/scale-post-main-price-b/boundaries.txt) give 75 at 3,499 s, zero at 3,500 and 67 on failed transfer at equality. The [550-line inventory](../runs/H-post-main/scale-post-main-price-b/inventory.jsonl) retains five smoke, 66 pilots and two R1 measurements, zero invalid. R1 stays outside the original prerequisite map. Check, inventory and price stderr are empty. [Exit](../runs/H-post-main/scale-post-main-price-b/exit.txt) is done, zero, 28 s. Repeat the preflight on the actual dedicated worker. Reconcile any intervening measurement, attempt or partial before release.

| Ready group | Admission seconds | Projected peak bytes |
|---|---:|---:|
| L0 grouped A sensitivity | 34.652 | 943,976,448 |
| L0 grouped A refutation | 76.634 | 971,390,976 |
| L0 numeric A | 33.83–43.48 | at most 1,189,711,872 |
| L0 numeric B | 112.76–144.93 | at most 3,965,706,240 |
| L1 grouped A sensitivity | 152.701 | 1,610,170,368 |
| L1 grouped B sensitivity | 509.003 | 5,367,234,560 |

These are whole P clocks and absolute peaks times three or ten, including B without a width discount. All clear the 3,300 s and 28 GiB limits at the 31 GiB planning floor. Require actual total 31–33 GiB, matching hold decisions at order creation and unchanged host through verification. Require 4,294,967,296 bytes available for A, B and C, 5,621,225,472 for E. Retain the live 3 GiB reserve and tree RSS cap at total less 3 GiB, the 3,300 s watchdog and 3,340 s backstop.

- Grouped sensitivity inherits unknown robustness solver work. Grouped refutation lacks inner targeting paths. Their pilots had four model fits in 12 calls per estimate, one estimate, no prediction-only stage or recorded warning. Keep the full scheduling allowances. Inspect sensitivity members and omissions. For refutation keep the separate preview, three serial blocks of 20 finite draws and per-block model counts. Never transfer a cost verdict from L0 to L1.
- Standard numeric predecessors cover support, influence, score equations, E-value, elements, contour, binary marginal bounds and forest, overlap, influence, repeats, curve and weights plots. Their operations had no learner access. Check the 400 contour and three bound rows, two-split repeats fit (8 models, 24 calls), two-time survival fits (10, 24) and ordinary fits (4, 12). Curve drew one of two axes, weights two of two. Use the matched H1 point and survival ratios only for scheduling. Binary bounds and repeats use no proxy. Preserve zero rises in the seven non-plot P cells. They preclude n-axis RSS slopes through P. Require three comparable positive points for each metric and inspect warning, payload and rendering changes separately.
- The null C and E projections are intentional. C needs verified P and A, E needs verified B and C, all for the same series. The P fallback budgets their work only. The [driver](../probes/H2/post_main.py) recomputes actual gates and binds standard predecessor signatures before a conditional start. Hold at equality, block affected descendants and stop on changed work requiring review. Never fill missing anchors from another tool. A stop during numeric work can leave both L1 keys untouched.

Check 3,500 s remaining before each decision and again after durable transfer. Preserve no-start markers, all logs, outcomes, decisions, verification, 1,650 s snapshots, checksums and final exit. Monitor through transfer and cleanup. Stop on discrepancies or failed receipts, reconcile before any recovery and never repeat a started key. Attach this approval to the restored order under the [reader rules](../briefs/H-post-final.md) before the next separately released read. No slopes, clearance or finding follow from pricing.
