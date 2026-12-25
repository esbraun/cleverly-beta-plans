# Queue as is for design only. X314 route availability repeat

No blockers or should-fixes remain in the [previous design review](route-design-review.md).
The hold stays. This static review of plans f2650a19f4cb and C 26a892ca2a3b
against R e8935ffeb594 and D eccc61e254d authorizes no launch.

| Kind | n | Smallest expected count | Pass if preserved | Detect one included loss |
| --- | ---: | ---: | ---: | ---: |
| mar | 2000 | 125 | 1 | 1 |
| multimar | 2000 | 60 | 1 | 1 |
| comp:binary_observational_mar | 2000 | 80 | 1 | 1 |
| comp:binary_mar_outcome_and_treatment | 2000 | 72 | 1 | 1 |
| canon:outcome_correct | 3000 | 150 | 1 | 1 |
| canon:treatment_correct | 3000 | 150 | 1 | 1 |
| canon:both_correct | 3000 | 150 | 1 | 1 |
| ord_g_only | 2000 | 100 | 1 | 1 |
| ord_Q_only | 2000 | 100 | 1 | 1 |

Counts retain the previous review's observed W-by-arm cells for the first
four laws and held-out arm counts for the rest. The joint zero-loss gate
passes with probability 1 given valid complete pairs and preservation of
every available output from both references. One loss violates inclusion
even with gains elsewhere. This deterministic check gives no forecast for C.
For independent draws within a kind, detection is 1 − (1 − p)^40, or
.8715 at p = .05 and .3310 at .01. The 54 smoke fits repeat 18 keys
from the 360 triples. Neither these nor the paired guards add independent
draws. The historical losses remain witnesses. No new ladder, calibration,
expected red, learner comparison or sequential acceptance is involved.

## Findings closed

- **Band availability.** The three versions agree on the family checks
  in TMLE._with_simultaneous and on multiplier.band_member. For these
  single repeats, route_capture.py:211–285 records actual names, endpoints,
  eligibility and reasons. route_compare.py:113–174 reads bands independently
  of pointwise withholding and flags unexplained absence. The controls in
  test_route_compare.py:152–200 isolate a retained band, a loss and gain
  with unchanged withholding, and explained versus unexplained omissions.
- **Smoke shape.** route_driver.py:202–211 checks shape separately from
  pairing and both loss directions before full collection. The deletion in
  test_route_driver.py:145 removes the same contrast in all roles, so no
  directional loss can explain the rejection. The declaration separately
  requires recorded review of warnings, omissions, refusals and baseline
  changes and an explicit full assignment. Report success alone cannot
  clear any of them.

No regression in schedule, margins or scope. Keep the focused outside
repeat, hold clearance, implementation and brief reviews as prerequisites.
The other affected settings, movement checks and frozen acceptance gates
remain separate. No code or study was run.
