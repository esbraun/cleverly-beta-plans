# H2 R1 terminal receipt review

**Conditional GO for one fixed R1 read only.** At deposit `2380e8edbf264d1d5f68c8f9092aff919c6f902e` I found no conflicting tracked attempt or measurement. Require coordinator reconciliation of private evidence and a separate release under the [reader brief](../briefs/H-post-final.md) and [synthetic review](H-post-final-controls.md). No timing, price, successor, recovery or statistical clearance follows. This was a static inspection without a probe, replay, independent hash run or private access.

## Attempt a

- The [run environment](../runs/wave-scale-post-main-run-a.txt) matches [price-a](H-post-price-a.md) at plans `c9d693b52d106cef13ec4559bf662cb91378f9aa`, library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The entire [reviewed sheet](../runs/H-post-main/scale-post-main-run-a/reviewed.json) appears verbatim in [quote 3](../runs/H-post-main/scale-post-main-price-a/price.jsonl#L3), including all 11 fingerprints. Both decisions cite `5ed26a1adbc7b0d2816ccf4e062c188105b1f0e119f00abcbdda818dd2502418`. The dispatcher fingerprint is `fb42e7cb1b448d7f63c756247710095f90da901a0fb985d50d2802b6a1502ae0`. The deposit dispatcher differs. The other ten bound sources have no Git changes since launch. Use the launch bytes for independent digest verification.
- The [546-line check](../runs/H-post-main/scale-post-main-run-a/check.jsonl) reports the expected partition and passing controls. [Transfer boundaries](../runs/H-post-main/scale-post-main-run-a/boundaries.txt) give exits 75, 0 and 67 at 3,499 seconds, equality at 3,500 and failed transfer at equality. The [550-line inventory](../runs/H-post-main/scale-post-main-run-a/inventory.jsonl) has the same Git blob as pricing, 71 originals including five smoke, zero invalid, both R1 labels pending at lines 43 and 73. Only the two R1 pairs were added to the measurement directory.
- [Order](../runs/H-post-main/scale-post-main-run-a/order) matches the two ready keys of R1:1-2, numeric then grouped, 120 s checkpoint allowance per cell, three hours. Each [decision](../runs/H-post-main/scale-post-main-run-a/decisions/) uses its own smoke and three matched pilots. The time and peak projections match the reviewed inputs, with no holds. Each has one start marker, one [snapshot](../runs/H-post-main/scale-post-main-run-a/inflight/) matching the terminal text prefix through preview 2, a zero status and a [verification aggregate](../runs/H-post-main/scale-post-main-run-a/logs/) agreeing with the terminal clocks, peak and host. No no-start marker is present. Deposited gate, stderr and verify-error logs are empty.
- [Supervisor exit](../runs/H-post-main/scale-post-main-run-a/exit.txt) records done, grouped label, zero status and 4,992 s. The combined gap above the two measurement clocks is about 43 s, compatible with the allowance within that clock. It cannot isolate each transfer or establish external lease overhead. Git preservation order differs from execution order, including the grouped gate before numeric verification and exit before grouped verification. Confirm actual sequencing against private uploads, checksums, logs, start margins before and after gate transfer, exits, missing files, process and disk cleanup. The [supervisor](../briefs/H-post-main.sh) archives selected logs only. Require independent confirmation of the decision and measurement digests and complete attempt set.

## Measurement evidence

Both cells used 10,000 rows and 100 raw columns, seed 402, two folds, one job, CatBoost 500 iterations at depth six with eight requested threads, six native limits of one, eight CPUs in affinity and no tighter listed ancestor caps. Total RAM was 33,664,737,280 bytes throughout, entry availability above 32 billion bytes against 4 GiB required. Neither receipt reports a 3 GiB reserve guard, 3,300 s cap or 3,340 s backstop event. Samples cannot establish continuous thread or memory behavior.

| Recorded quantity | [Numeric](../runs/H-post/refute-num-L1-10000-100.jsonl) | [Grouped](../runs/H-post/refute-cat-L1-10000-100.jsonl) |
|---|---:|---:|
| Forecast / observed whole cell s | 2444.124 / 2436.736 | 2409.854 / 2512.335 |
| Four fits / previews / operations s | 40.973 / 0.098 / 2382.019 | 41.205 / 0.145 / 2457.334 |
| Cold / warm median operation wall s | 601.661 / 592.893 | 623.194 / 612.344 |
| Warm median learner union / residual s | 590.044 / 2.848 | 608.669 / 3.663 |
| Paired ratios, cold then warm 1 to 3 | .935611, .976845, .976235, .989287 | .984438, .992887, **1.025621**, .974367 |
| Warm median paired ratio | .976845 | .992887 |
| Absolute sampled peak bytes | 524,980,224 | 548,007,936 |
| Maximum operation rise bytes | 27,869,184 | 47,124,480 |
| Cold fit rise in encoded design units | 24.19456 | 14.5152 |

Every fit returned one estimate from four planned model fits in 12 wrapper calls. Plans and previews used no learner calls. Each preview licensed 60 refits and 160 to 240 models. Each operation recorded 720 calls and 60 entries of four model fits, totaling 240. Ordered placebo, random common cause and subset each delivered 20 successful finite draws, zero failures and 80 model fits within the respective 40 to 80, 80 and 40 to 80 bounds. No count discrepancy, warning category, prediction-only access or summary problem appears. Only model counts support block attribution. Inner targeting work remains unresolved.

Each operation followed preview. The ratio uses that repeat's operation wall divided by 60 and then by its fit wall. Grouped warm 2 alone exceeded one, with 614.084 s against a 9.979 s fit and 610.428 s in the operation learner union. Retain the crossing even though both warm medians are below one. The cold fit rises exceed eight units, while operation rises stay below four. Grouped fit summary design units at peak RSS refer to repeat 3. The largest rise was repeat 0, 171,859,968 bytes against 11,840,000 per encoded design. Neither rise identifies simultaneous copies.

Both elapsed clocks exceed 1,100 s, so both A and B time scenarios should hold for each kind. These remain projections. Require the 680-line read with five smoke, 34 measured per level, 476 pending, no exceptions, extra order or slope. Stop on any disagreement.
