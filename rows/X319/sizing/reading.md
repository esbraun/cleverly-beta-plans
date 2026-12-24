# The sizing pilot of `projection-thin-cells`, read

Run by [runner brief 0](../runner-brief-0.md) at cleverly-tmle `d36fd988`: 20,000 kept fits for each of the 25 gated cells, root `PILOT_SEED`. The files are on plans branch `claude/x319-sizing-ckpt`. [reading.csv](reading.csv) holds each gate: its rate, SE ratio, first-order rate, width ratio, and the predicted chance to miss at the declared size.

## One cell stopped the row for a diagnosis

`rows_competing`, a V of cause 2, read an SE ratio of 0.939, and 0.625 was its chance to miss at 60,000 fits.

- In 10 of the 20,000 fits (1 for cause 1, 9 for cause 2) no treated row with V = 1 has an event of that cause. The logit coefficient then has no finite solution. The fits gave -5.2 to -6.7 with an SE of 0.39 to 0.55, about 55 deciding units, status `influence_curve`, and coverage 0.
- Without those 10 fits the SE ratios are 0.963 and 0.958, the coverages 0.949 and 0.952, and the chance to miss is 0.0007. The correction itself is right in the cell.
- `rows_hazard` has no such fit: its a V reads 0.977 and 0.945.
- The point fits withhold this case already (`constant_arm_cell_plugin`). The working models of a longitudinal fit had no such rule. It is a gap of the library, older than this row.

**Decision.** The library withholds the coefficient (cleverly-tmle `6bacaa0d`, revised at `f245d568`, plan rev 8, section 2). The law stays, and dropping the fits in the study alone would hide a defect that a user can meet. The study counts such an attempt as `withheld`: 0.05% of the attempts, against the limit of 1%. Refits of pilot replicate 359 at the new code withhold the one coefficient of cause 2 and no other.

## The other readings

- Every SE ratio lies between 0.958 and 1.024.
- The joint tests reject 0.0468 to 0.0518 at 0.05. Every control fails its gate: first-order coverage 0.834 to 0.893, first-order joint 0.098 to 0.176.
- Dense widths move by at most 0.46% (`dense100_ltmle` d V 1.0046, `dense100_blip` V 1.0043). The plan said 0.2%. The gate is 0.5%, and the noise of a paired width is far below the gap.

## Sizes

At the first sizes (60,000 and 20,000) the misses sum to 0.90 without the 10 fits. They sum to 0.076 at these:

| cell | kept fits | tightest gate, pilot coverage | chance to miss |
| --- | --- | --- | --- |
| `rows_hazard` | 160,000 | a V, 0.9452 | 0.018 |
| `packed_ltmle` | 200,000 | V, 0.9448 | 0.024 |
| `dense50_ltmle` | 160,000 | duration, 0.9411 | 0.007 |
| `dense50_difference`, `dense50_msm`, `dense50_blip` | 60,000 | X 0.9428, one 0.9434, V 0.9425 | 0.004, 0.002, 0.006 |
| `dense100_blip` | 60,000 | one at node 1, 0.9430 | 0.003 |
| `dense100_msm`, `dense100_ltmle` | 40,000 | one 0.9451, duration 0.9446 | 0.0003, 0.001 |
| all others | as before | `packed_msm` V, 0.9472 | 0.011 together |

A chance to miss uses a flat prior on the true rate, so it holds the pilot's own error. The dense cells need more fits because coverage near 0.943 lies close to the lower band of 0.935 only at 20,000 fits, where the exact interval is 0.4 points wide on each side.
