# X433: review of plan rev 1

2027-01-02, plan at 49dcc395.

**Verdict: amend once. 0 blockers, 2 majors, 2 minors.** The rule for the PAF is right, and it is the rule of X426 and X428. The plan leaves out the PAR and asks for a rerun that is not due.

## Majors

**M1. Take in the PAR.** The scope I was given to review against said "leave the PAR unchanged". That was wrong, and I changed the scope after this plan was written. Without clusters the PAR has the same gap ([par433.py](independent-plan-review/par433.py), column `exact` is the repair):

| law | fits | as shipped after X426 | repaired | empty group only: as shipped | repaired | median width against no allowance: as shipped | repaired |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `small12`, in sample | 300 | 262 | 290 | 194 of 231 | 222 of 231 | 1.00 | 1.28 |
| `small12`, 5 folds | 200 | 179 | 192 | 131 of 152 | 144 of 152 | 1.00 | 1.28 |
| `small20` | 250 | 228 | 246 | 184 of 203 | 202 of 203 | 1.20 | 1.69 |
| `small8` | 250 | 218 | 238 | 186 of 216 | 206 of 216 | 1.00 | 1.13 |
| `extrap`, 5 folds | 200 | 199 | 200 | 80 of 81 | 81 of 81 | 16.7 | 16.7 |
| 500 people, 10%, good overlap | 150 | 141 | 142 | | | 1.00 | 1.00 |
| 2,000, 2%, good | 120 | 118 | 118 | | | 1.04 | 1.16 |
| 1,000, 10%, poor | 120 | 117 | 117 | | | 1.09 | 1.18 |
| 2,000, 2%, poor | 100 | 100 | 100 | | | 1.75 | 1.83 |

In `small12` the library calls these intervals `supported` and covers about 87%. So the row goes from S3 to S2.

*Repair.* On an empty cut `D = |(O' − B') − (O − B)|` from the two targeted solves, averaged with its sign over folds, squared reach `(D + zS)² − (zS)²`, `S` from `N − I`, the slope reach as a minimum. X428's repair run builds the same for clustered rows. Share its code. It holds at zero tilt and at nonzero tilts.

*Study.* Every cell already fits both targets, so score the PAR in each: in `small12` at −1 and in one more cell, `small12` at zero tilt, with the same two gates as the PAF. The control then needs a PAR too: switch the noise off on `small12` at zero tilt, gate on the empty group. Recompute the joint power.

**M2. X424's study does not rerun.** The change only widens production intervals, so its five passing laws stay passing by theory. The control `initial` is the one verdict that would turn: with the noise on, the wrong surfaces still cover (your 212 of 220). But that control makes no claim about what ships. It showed that the study could see wrong surfaces, and it did, for the version it ran. Its job passes to the direct enumeration in `test_policy_ratio_interval.py`, where each wrong surface fails a test. So:

- drop the rerun, the crossed diagnostic and the "block release" condition;
- give X424 a row in `recorded-before.md` and a sentence on its page: limits are wider now when nobody in a group responded, and with that extra width the `initial` control no longer separates in this law;
- keep the enumeration tests green with the noise on, and show in the build report that each of the four surface mutations still fails with it. If one survives, the new study needs a control for it.

## Minors

1. Clustered rows at a nonzero tilt have no allowance at all. Take them in when X428's code makes it one call, otherwise say in the docs that they have none, and leave it.
2. `small8` stays near .95 after the repair and near .87 before. Report, do not gate.

Everything else is clear: the theory, the pole guard, the unchanged routes, the exact gates at the realised counts, and the choice to leave mixed groups alone. Plan rev 2 needs one reading of these points only.

## Remediation

| Finding | Decision | Plan |
| --- | --- | --- |
| M1 | Adopted | §§1-5, PAR and its control |
| M2 | Adopted | §§4-5, enumeration and recorded evidence |
| Minor 1 | Adopted | §§3,7, document grouped tilt limit |
| Minor 2 | Adopted | §5, reporting only |
