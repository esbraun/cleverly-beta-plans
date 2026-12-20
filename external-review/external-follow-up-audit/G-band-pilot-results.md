# G · Excluded band-rank pilot results

**Both laws clear the pilot gate for review.** The [frozen design](G-band-plan.md), [preflight](reviews/G-band-pilot-review.md) and [brief](briefs/G-band-pilot.md) apply. The coordinator verified eight GCP packets deposited at `9b41e14f030`. [Environment](runs/wave-g-band-pilot.txt) and [summary](runs/G-band-pilot/summary/0.jsonl) identify library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, plans `480b4c44cd85280df617e4d5488102a2e172f160`, Python 3.13.18, Debian 12 x86_64 and eight CPUs. All seven statuses are zero with empty stderr. Startup was 22 s and dispatcher total 156 s per the coordinator's GCP progress log, within 45 minutes. The six child packets and summary used one thread per math library, at least 32,069,428 KiB initially available and 31,834,340 KiB remaining at the lowest sample. Peak sampled process-tree RSS was 343,468 KiB. No limit fired.

## Decisions

At n = 2,000, phase 0 seeds 812000000 + 100i (PJ1) and 813000000 + 100i (LJ1) yielded the following public L2 results. Each row links the full record. Tests use the two-sided t reading on 20 refits. Every clean call passed and every paired stale call failed, in the anticipated direction.

| Law/index | Clean mean | Clean p | Stale mean | Stale t | Stale p | Changed per mask |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [PJ1/0](runs/G-band-pilot/PJ1/0.jsonl) | −.000913 | .82359 | .034976 | 8.840 | 3.69e−8 | 199–200 |
| [PJ1/1](runs/G-band-pilot/PJ1/1.jsonl) | −.006687 | .18285 | .030037 | 6.531 | 2.96e−6 | 198–200 |
| [PJ1/2](runs/G-band-pilot/PJ1/2.jsonl) | .001820 | .57417 | .037380 | 11.559 | 4.86e−10 | 199–200 |
| [LJ1/0](runs/G-band-pilot/LJ1/0.jsonl) | .004634 | .07389 | −.012251 | −5.155 | 5.62e−5 | 300 |
| [LJ1/1](runs/G-band-pilot/LJ1/1.jsonl) | −.002320 | .35123 | −.010622 | −5.183 | 5.29e−5 | 300 |
| [LJ1/2](runs/G-band-pilot/LJ1/2.jsonl) | −.000574 | .80986 | −.010107 | −4.124 | .000577 | 300 |

Each law has 3/3 signed detections against the required 2/3 and zero wrong-sign rejections. Clean decisions have no role in that gate. Each plant overwrote 200 point doses or 300 panel trajectories with its own observed values. A point donor can already equal the recipient. The observer recorded differences separately from overwrites. The four index-0 scope controls were all L0 descriptive with no Boolean verdict. Reduced-count p was .73528 (PJ1) and .10296 (LJ1), independent PJ1 draw .10594 and renamed policy .82359. The rename preserved the clean numerical reading and changed eligibility.

All seven originals and 318 real refits across 16 calls used the designated classifier and learners. The 636 assignments across preflight and replay matched the independently reconstructed positions, donor identities and doses. Maximum error was below 4.45e−16. Recorded checks include matching replay digests and paired folds, finite refit estimates and plug-in SEs, no failed draws, rejected identity and raw-dose or nearest-only and wrong-history mutations, swapped replay and flipped verdict. All 15 synthetic readings and deterministic decision, denominator and cutoff checks passed, including the independent summary pass.

Original inference was influence-curve throughout. PJ1 was experimental, with the closest support row using different ratio options. Original positivity warnings at indices 0 and 2 and warnings on point refits concern extrapolation beyond the observed maximum under a declared band. Keep them attached to those estimates. LJ1 was supported, with smaller event counts 972, 980 and 993, all above 688. The L2 readings concern the refutation alone. This pilot estimates neither calibration nor sensitivity. Exclude all six paired samples from every later denominator. It gives no evidence for density, other learners or laws outside the two design cells.

## Measured timing and prospective cost

Seconds from the six records, rounded. Reconstruction is embedded within call times. Scope includes the extra renamed fit. Total includes imports (5.21–5.45 s per process), setup inside each child and monitoring. Peak is sampled KiB.

| Law/index | Original | Clean | Extra plant | Reconstruction | Scope | Total | Peak |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PJ1/0 | .515 | 2.078 | 2.071 | .228 | 6.131 | 16.66 | 333244 |
| PJ1/1 | .517 | 2.079 | 2.056 | .098 | 0 | 10.60 | 333172 |
| PJ1/2 | .521 | 2.075 | 2.095 | .099 | 0 | 10.60 | 333876 |
| LJ1/0 | .843 | 8.616 | 8.516 | .653 | 8.133 | 32.30 | 343176 |
| LJ1/1 | .831 | 9.407 | 9.320 | .447 | 0 | 25.74 | 343468 |
| LJ1/2 | .761 | 8.684 | 8.332 | .442 | 0 | 23.73 | 340876 |

Use conservative rounded maxima of 2.601 s for original plus clean and 2.096 s per additional plant on PJ1, 10.251 s and 9.321 s on LJ1. The primary phase projects about 3,461 + 13,746 serial seconds (4.78 process-hours) for fits and checks. Each triggered repeat costs four times its own law's work, up to another 19.12 process-hours. Double those estimates for contention before adding dispatch, verification and transfer overhead. Seven slots at twice the largest observed RSS require about 4.59 GiB, within the 24 GiB worker cap. Neither sustained parallel throughput nor long-lived process growth was measured here.

For packets use twice (22 s setup + 6 s parallel import + maximum per-slot clean count × original-plus-clean + maximum per-slot paired count × additional plant), then allow 60 s more for verification and transfers. Stripe indices over seven persistent slots. PJ1 [0,1250) costs about 18.5 minutes, LJ1 [0,625) 37.4 and [625,1250) 32.7, about 89 worker-minutes total before separate readout. Every projection is below 40 minutes. Keep a 55-minute hard wall. A separate confirmation would use four PJ1 packets of 1,250 or nine LJ1 packets (375, seven of 625, 250), keeping even the first heavily paired packet below 40 projected minutes. Larger costs than projected, missing receipts or interrupted attempts require review of the remaining assignments. Preserve the planned sample sizes, seeds and trial counts.

The pilot clears review only. Production, readout and any single triggered repeat remain subject to the phase-specific brief and authorization. No pilot records can be pooled with them.
