# Size of S-l3's pending rerun

Measured for X380 on 2026-12-30, before its merge.

`cost3.py` (deleted with X380, in git at `232d74e5`) reads positive shares in the two
`rows/X54/diag/l3-rerun{,2}/timing.csv` files. The first lists 1,842 and the second
2,896 configurations, giving 4,738 distinct entries over 534 keys. X54's progress note
reports 4,680 actual configurations. The actual W and V shard outputs and the branch
with the rerun registry were unavailable here. Budget for the larger set. Reconcile
the discrepancy from X54's saved key lists before launching. Use the union and the
same declared exclusions, preserving the step keys and streams
(`few_cluster_longitudinal_designs.py:721-738,871-903,953-954`).

Timed draw zero on a simple random sample of 96 of the 4,738 configurations, seed 380.
All 96 ran the guarded fit through `few_cluster_longitudinal_msm.py:230-275`,
including draw and reading, in 27.0625 CPU seconds versus 12.5454 at pilot rates.
Early stopping in the two runs used 681 CPU-hours (390 and 291).
Expect about 700 and reserve 850 once, sharing X385's queue after X380, X353
and X385 reach one main. The owner decides on the twelve designs left at 40
(552 hours). Five remeasured designs took 81 and continuous designs 48.
Retain the registered looks, controls, exclusions and seeds.

## What the hours buy

[X385](../X385/plan.md), section 5, sets every working-model floor of the designs it touches to 40 until a complete new
run on its own code. So a rerun of the low counts alone restores no floor on those designs.

| designs | recorded, low counts only | what is needed |
| --- | ---: | --- |
| two continuous (`k1_lc_none_end`, `k2_lc_censored_end`) | 48 | this rerun: expect 50, reserve 60 |
| five in X385's queue | 81 | nothing here, X385's complete run measures them (150) |
| twelve outside that queue | 552 | the complete run, 966 by X385's price ([order](../X385/probes/rev4/order.csv)) |

Without the complete run the 64 entries of the twelve designs, now 8 to 39, stay at 40. The owner decides on it.
