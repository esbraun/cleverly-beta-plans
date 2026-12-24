# X315 repeat independent review, plan rev 6

**Verdict: replan §3's yield before any run. The hold stays, for one reason.** The new rule is safe,
and the findings about safety are settled. But it narrows so little that the owned cells it exists to
repair stay red, and the plan's own screen would not notice until the whole safety programme had been paid for.

Counts: 1 blocker, 0 majors, 2 minors.

Read at plans `36a35b09`. The review was asked for on rev 5 (`59903c6d`). Rev 6 (`3b94eb54`) landed while it
ran and changes one test mutation and one citation, not the rule, so everything below holds for both.
There is no code for the rule yet. I wrote a prototype from the text of §3
([probes/independent_plan_review_2.py](probes/independent_plan_review_2.py)) and ran it on cleverly-tmle
`19982e5de59` with fresh seeds, not on registered or reserved streams.

## Why the prototype can be trusted

- It reproduces the plan's pinned witnesses: inverses 10c and 2 + (1 − c)/8 with SD ratio .96653, and .83247
  without the floor; the three-level ratios (c, 36/37, 2 + 1/37 − c); the refused merge at T = 1/3 and 1.3;
  and 25c/9 and 50(2 − c)/27.
- With the rev 3 rule the same harness agrees with the row's
  [development reading](diagnostic-reading-review.md) within sampling error: J=1 EY0 .037 (MCSE .004) against
  .046 (.004), J=3 EY0 .017 (.002) against .013 (.002), OVB lower .0087 against .0087, medium vs high ATE
  .0123 against .0122, and declared case-cohort ATE .0104 against .0100.

## Finding 1. Blocker. The rule cannot repair the cells the row owns, and the relevance screen passes it anyway

"Needed" is the fall in log SE that brings the registered upper endpoint to its limit, under the pure
scaling the plan itself uses for J=3 EY0 (.01268). "Rev 6" is the mean fall on fresh draws.

| owned cell | needed | rev 6 (MCSE) | draws | rev 3 |
| --- | ---: | ---: | ---: | ---: |
| Case-control J=1 EY0 | .0254 | .0024 (.0006) | 660 | .037 |
| Case-control J=1 log RR | .0056 | .0014 (.0004) | 660 | .024 |
| Case-control J=3 EY0 | .0127 | .0019 (.0004) | 400 | .017 |
| OVB ATC upper, worst case | .0072 | .0035 (.0002) | 349 | .0083 |
| OVB ATC lower, worst case | .0036 | .0036 (.0002) | 349 | .0087 |
| Medium vs high ATE, OR, RR | .0024 to .0026 | .0031 to .0032 (.0003) | 250 | .012 |
| Low vs high RR | .0004 | .0025 (.0003) | 250 | .010 |
| Case-cohort ATE, declared sampling | .0020 | .0023 (.0003) | 140 | .010 |

- Four cells fall clearly short, and the three case-control cells get between about a tenth and a quarter of what they need. The
  OVB lower end is a coin flip. The other two case-cohort routes were not run.
- The rule widens about a third of the case-control fits.
- §5 "Development" asks only for a strictly positive mean and 80 changed draws of 160. At these rates J=1 EY0
  passes the sign test with probability about .97, log RR .95 and J=3 EY0 above .99. So the screen would pass a rule that repairs
  none of the three. That is a gate passing for the wrong reason.
- The new projections come "before any replay", which is after the sizing pilot and the safety runs. The result is
  known to be red before those runs start.
- The exposure floor is not the only cause. Without it the J=1 EY0 fall is .013 (.002, 180 draws). Without the
  floor and the T²/20 cap it is .017 (.003, 130 draws). Both are still short of .025, and dropping the floor is unsafe on law 25.

**Remediation.**

1. Make the development screen test what the row needs. For each owned cell, compare the lower 99% limit of the paired
   fall with the fall its registered endpoint needs, worst-case failures included. Declare it before
   the run, and stop there on a miss. This belongs before the sizing pilot, not after safety.
2. Then either find a safe rule with more yield, or show that none reaches these cells. The scope allows
   the second: "or the row shows that they cannot and Eric accepts it". A narrow result that repairs
   the multi-arm and case-cohort cells may be worth shipping, but the plan must then say which cells it
   claims and which it takes to Eric, before the runs.
3. One direction to weigh, not a requirement. §2 and §3 set aside a correction for the reciprocal noise of T
   because it breaks exact balance. A sketch that scales each level's inverse by its own estimated noise, and merges nothing,
   narrows J=1 EY0 by .0047 (.0001), J=3 EY0 by .0044 (.0001) and both OVB ends by .0042 (.0001), and widens no draw
   (180, 100 and 299 draws).
   On law 25 its smoothed cover is .950 against .954 at 20. It beats rev 6 on these cells and brings
   in no neighbour's level error, but it also leaves the three case-control cells red. That suggests
   most of their excess width is not removable level noise.

## Status of the first review's findings

| finding on rev 3 | status | evidence |
| --- | --- | --- |
| 1 blocker, the guard undoes F18 | settled | Law 23: mean log SE fall .0008 for EY1, smoothed cover .971 at 20 and under the rule (280 draws). Rev 3 lost .033 |
| 2 blocker, the paired-loss gate | settled | Retired with the right reason. Direct cover and scale gates replace it |
| 3 major, no law shows the failure | settled | Laws 23 to 26, with failing controls on 23 and 25 |
| 4 major, no reading for a J=3 EY0 miss | reading settled, order not | The disposition is declared and case-control runs first, but the projection comes too late (finding 1) |
| 5 minor, assumed execution rate | settled | A bounded share of listed failures, read both ways |
| 6 minor, spread-out plan | settled | One controlling table, old briefs marked historical |

## The exposure rule and laws 25 and 26

No finding on the theory.

- **Variance estimate and risk.** Vhat is unbiased for Var(T) in the stated experiment, the pooled-minus-separate
  risk is right, and so are the .428 and (10 + √19)/9 constants.
- **Exposure floor.** H_P ≥ c H_20 on every carrier keeps at least .92 of Σ d H² for any d ≥ 0, so that component's SE
  falls by at most 4.1%. The baseline is always feasible, the minimiser is unique, and balance on the union
  holds before the cap. Applying the floor to the odds, not the inverses, is right for pairs.
- **Its limit.** The plan says the floor does not bound the whole SE. That is correct and needs to stay in the docs.
- **Law 25** (600 draws, exact SD .0576): SE/SD .971 at 20, .939 under the rule, .811 without the floor. Smoothed cover is
  .951, .944 and .902. The control fails as intended and the gates look reachable.
- **Law 26** (600 draws): smoothed cover .959 at 20 and .953 under the rule. The rule acts on 77% of draws.

## Minor findings

**2. Minor.** On law 24 the rule moves 92% of fits and widens about half of them, with a mean fall of −.0009 (.0004, 110 draws).
Where the model is right the rule adds noise and no gain. Report the share of widened fits in the
relevance screen, not only the mean.

**3. Minor.** The rule now has a merge test, a subrun test, a projection, a floor, a frequency screen and a support
veto, for a mean narrowing of .1% to .4%. If the yield stays there, say why the added code is worth it.

## Limits

The prototype is mine, so an implementation can differ in rounding and ties. Pure scaling is the plan's own
approximation: a mean fall need not move a bootstrap endpoint by the same amount. The shortfall on J=1 EY0 and
J=3 EY0 is a factor of six or more, far beyond that. "Smoothed" cover is defined in the
[first review](independent-plan-review.md).

## Owner remediation in rev 7

| Finding | Disposition | Change and reason |
|---|---|---|
| 1 blocker, insufficient yield | Adopted. Reopen the method and separate development feasibility from safety. | §3 replaces the estimated risk and subrun screens with one scale-range check while retaining the exposure floor, support and balance. §5 and [paired yield](yield-screen.md) require lower limits exceeding each actual hurdle before any safety pilot, plus arithmetic and adverse projections. Case-control first with a [class upper bound](yield-bound.md) even if P fails. All twelve or stop. No reduced claim without Eric. |
| 2 minor, widening | Adopted | Report both directions, proportions and denominators in development and on law 24. |
| 3 minor, complexity | Adopted | Remove the repeated variance tests. The remaining constrained projection has an explicit protection purpose. No production work on an immaterial sign or fraction changed alone. |

The diagnostic asks whether a sufficient correction is even feasible
under the protected class. It does not assume that the revised method
gets there. No extrapolation from the old safety readings and no rerun
authority. Keep the hold pending independent review.
