# Queue after fixes. X314 separate route availability review

One blocker and one should-fix. Static review of plans 26a7a10e5e63,
library C 26a892ca2a3b against D eccc61e254d and R e8935ffeb594.
The hold remains. No estimator, smoke, test or runner was started.
The judgment below concerns only the separate check in
[frozen acceptance](frozen-acceptance.md#read-ordinary-and-explicit-fits-first).

| Kind | n | Smallest expected count described below | Pass under exact preservation | Detection of one included loss with corrected reader | Earlier fit losses |
| --- | ---: | ---: | ---: | ---: | ---: |
| mar | 2000 | 125 | 1 | 1 | 39 |
| multimar | 2000 | 60 | 1 | 1 | 40 |
| comp:binary_observational_mar | 2000 | 80 | 1 | 1 | 18 |
| comp:binary_mar_outcome_and_treatment | 2000 | 72 | 1 | 1 | 8 |
| canon:outcome_correct | 3000 | 150 | 1 | 1 | — |
| canon:treatment_correct | 3000 | 150 | 1 | 1 | — |
| canon:both_correct | 3000 | 150 | 1 | 1 | — |
| ord_g_only | 2000 | 100 | 1 | 1 | 1 |
| ord_Q_only | 2000 | 100 | 1 | 1 | — |

The joint zero-loss check passes with probability 1 conditional on exact
preservation, valid records and fixed keys. This follows from set inclusion
for every baseline and output. It needs no independence. It gives no
forecast of C's behavior. The same loss on just one scheduled key fails
with certainty, including a loss paired with a gain elsewhere. Prior
losses are historical witnesses from [review 4](independent-plan-review-4.md),
not controls rerun in this schedule. Dashes mean no historical loss needed
for that check. For independent draws within one kind, detection is
1 − (1 − p)^40, or 0.8715 at 5% and 0.3310 at 1%. The two-sided 99%
zero-count upper endpoint is 1 − .005^(1/40) = .1241. No pooling across
guards, power claim for rare failures, calibration gate or expected red.

## Findings

1. **Blocker. Count the simultaneous output independently.**
   At C, src/cleverly/inference/multiplier.py:1380–1400 includes a
   bounded out-of-range plug-in in an identity band even when its
   pointwise interval is withheld. Conversely a node supplement can
   exclude a member. src/cleverly/estimators/tmle.py:5684–5708 also
   checks family-wide conditions. route_compare.py:102–116 rejects any
   band when pointwise inference is false. A valid baseline band on such
   a member followed by its disappearance with unchanged pointwise status
   records zero band losses. The reverse error is pinned by
   test_route_compare.py:149–156, which leaves the band present while
   changing only pointwise eligibility. Moreover route_capture.py:211–239
   stores no reason for an absent automatic band despite the declaration.
   Count valid reported bands by member independently, keep pointwise
   withholding, and retain structured band membership and omission reasons
   from the fit. Flag unexplained absence. Test both directions, including
   a retained band and a lost band under unchanged withheld status.
   No change to the declared outcomes or schedule.

2. **Should-fix. Make smoke shape defects stop the full phase in code.**
   route_driver.py:193–200 checks pairing and directional losses.
   route_compare.py:145–164 reports target discrepancies separately.
   Delete one requested contrast in all three smoke roles. Pairing remains
   complete, neither baseline loses anything to C, and check_smoke accepts.
   test_route_driver.py:65–71 covers a C-only loss. Reject returned shape
   discrepancies explicitly and add this common-mode control. Require a
   recorded review before proceeding on warnings, expected omissions,
   refusals or R/D discrepancies. A report exit code of zero at
   route_driver.py:243 onward means complete pairing only. No change to
   the declaration. See guide/studies.md:335.

## Checks and scope

- The probe blobs at 8e279133f6bf, 4aa4040b12ba and the reviewed plans
  commit agree. The four study calls and the two single-guard settings
  preserve the draw definitions. Each of 360 keys gets three roles.
  Smoke repeats 18 keys across roles, giving 54 additional fits and no
  additional independent keys. Preserve the exact overlap check. The
  first two keys exercise plumbing only. The focused repeat including
  M1000 key 15 and M2000 key 165 remains separate.
- For the first four rows the count is the minimum expected observed
  outcome count by W and arm, multiplying n by W mass, treatment,
  response and, where applicable, treatment observation probabilities.
  These oracle fits use no fold split. For example the last binary row
  gives 2000 × .2 × .25 × .8 × .9 = 72. Binary arm means from
  tests/discrete_law_mar.py:56–68 are .38 and .59. The three means in
  low, mid, high order from tests/discrete_law_multi.py:47–69 are
  .38, .54 and .685. Response probabilities in
  tests/studies/mar_arm_indexed_laws.py are positive. Differences and
  ratios are defined. No efficiency bound or truth error gates a return.
- Remaining counts are expected observations per arm per held-out
  tenth by symmetry, with nine tenths for training. The canonical
  predictor changes sign with W2 and lies in [-2, 2]. Dropping W12
  affects both treatment and outcome. Ordinary Gaussian logits give
  positive probabilities without a uniform lower bound. Both guards
  deliberately share samples. Fixed sizes preserve the historical
  failure opportunities. No ladder or new nuisance claim is warranted.
- Keep both baselines, missing and unverified keys, absolute availability,
  paired losses and gains, and warning, exit and support changes separate.
  Synthetic role, fold, resume, duplicate, refusal and band-exchange
  controls are appropriate. No case can establish correct targeting by
  returning a fit. Scores and exit flags alone cannot certify the
  movement-limit disposition. Keep that proof, the other registrations
  and settings, AdaptiveIPTW and the independent composite comparator
  under their own gates. Review fixes before preparing dispatch.
