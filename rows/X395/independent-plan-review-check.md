# X395 independent plan review check

Checked against cleverly-tmle `fcae02df`, the [review](independent-plan-review.md)
and the [rev 2 plan](plan.md). S1 and the strict switch stand.

| Finding | Verdict and check | Answer in rev 2 |
| --- | --- | --- |
| M1 wider reference | Confirmed. On 3,000 paired primary attempts the shift alone covers .95767 vs .97300 in rev 1 and .902 today. Mean added log length falls from .30711 to .16681. Rejection returns from .22334 to .32055. Fixed confirmation keeps 3,063 hits. | §§2, 2a.1–3, 3 item 4, 4 T1/T3, 5 |
| 1 missing replicates | Confirmed. Both parquets read for 30/30, 841,000 candidate rows. Two complete, one partial, four experimental switches and no checked reversal. | §5 and [ledger](probes/audit2.md) |
| 2 mostly-off limitation | Confirmed by rerunning the conditional sums. At 25 vs 475 and .60 vs .99 the switch has mass .0095 and both readings cover .9282. Eleven of 571 mostly-off laws remain under .94. The package comparison at .60 vs .98 reads .9544. | §§2a.3, 7 |
| 3 curvature | Confirmed. The quadratic term factors as −(u1−u0)(u1+u0)/2. Projecting the sum on the difference gives covariance s1²−s0². The confounded minimum stays .9469 in the review comparison, while .70/.80 log cost rises from .41% to .50%. No general equality claim. | §§2, 7 |
| 4 severity | Confirmed against the allocation and fold settings and supported counts in the review. Fixed .936 at 15 folds gives .8892 vs .9178 by chance. Smaller totals also vary folds (10/5/5). | §1 |
| 5 untouched side | Confirmed. Seed 2 upper 1.019329 stays fixed, lower .966482 moves to .953859. Reversal holds the lower side fixed. A reversed acceleration or smaller df fails this check. | §§2, 4 T1/T3 |
| 6 explanation | Confirmed. Only 2 of 102 treated lack the outcome in seed 2. A high numerator risk gives negative third moment and moves the lower endpoint. | §§1, 3 item 4, 7 |

[Saved-draw replay and sizing](probes/revision.txt) use the original draws, including
the search screens and separate confirmation. [Route and grid checks](probes/checks2.txt)
use the base library and both grids. The neighbour and curvature comparisons use
the review's [settings](evidence-review/sim.py), [calculation](evidence-review/short.py)
and [table](evidence-review/short.txt). No dispute remains on the seven findings.

## Shared-policy boundary

[check2.py](probes/check2.py) replays the first 1,000 seeds per law of nine point contrasts in the
[X352 pilot](https://github.com/esbraun/cleverly-beta-plans/blob/b380f195d0917cd15f389b2b14646808d84a9a40/rows/X352/evidence/pilot.py). Triples give today, a wider t with the
shared variance addition and skew shift, then the same addition and shift with
today's t. No static screen. Length is the mean log length factor, rejection
tests 1. Restrict to a finite, positive log length today (970 natural, 998 empty_side, 1,000 otherwise). The base lacks X334 records, so both alternatives use the pilot's
cell approximation. These are sensitivity checks, with no change to X352.

| Shared law | Coverage | Length | Rejection |
| --- | --- | --- | --- |
| skewed | .922/.983/.969 | 1/1.334/1.204 | .346/.279/.336 |
| shared_rare | .843/.985/.967 | 1/1.929/1.708 | 1/.950/.955 |
| natural | .868/.990/.984 | 1/2.311/2.122 | 1/.998/.999 |
| two_parts | .871/1/.992 | 1/2.755/2.628 | .427/.005/.005 |
| hidden_side | .849/.992/.989 | 1/1.806/1.609 | .151/.008/.011 |
| empty_side | .710/.979/.975 | 1/13.968/12.112 | .272/.115/.148 |
| tilt | .920/.983/.969 | 1/1.207/1.133 | 1/1/1 |
| two_ways | .937/.944/.943 | 1/1.023/1.019 | .266/.248/.253 |
| large | .939/.940/.940 | 1/1.003/1.001 | .997/.997/.997 |

The same cost appears on skewed contrasts. Rejection recovers only partly on some laws, and two_ways stays below .95 under both readings. The evidence does not settle
X352's full set of laws or its registered gates.
