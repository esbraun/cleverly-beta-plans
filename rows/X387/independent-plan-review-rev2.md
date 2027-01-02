# X387: second reading, plan rev 2 and its study design

2027-01-01. Plan at `bf0f735e`, library at `ce2f794c`. I read the amendment only.

**Verdict: clear. 0 blockers, 0 majors, 1 minor. The study design is cleared too, but the study cannot start yet.** Its driver reads the public interval of the finished change and stops on today's library. It runs after X385 has merged, the change is built and the build is reviewed.

## The three majors

| finding | reading |
| --- | --- |
| M1, follower count | closed. SE = sqrt(V) + D/z, with the exact largest hidden sum. Its closed form agrees with a numerical maximum in 200 of 200 random cases with 1 to 6 unequal weights. At 10,000 people the interval has length .017 |
| M2, two visits | closed. The plan mass now carries the treatment and retention of the first visit. With a wrong model at the second visit 400 of 400 cover, against .923 without the mass |
| M3, the study | closed. Six cells on constant levels, a gate on length in the half-treated cell, and two controls that fail for the two faults |

The four minors are in as well.

## The study design

I ran every cell on draws that the study does not use ([pilot.py](independent-plan-review/pilot.py), [output](independent-plan-review/pilot.out)). No fit failed.

| cell | draws | new rule: coverage, length | ordinary interval | the gate needs |
| --- | ---: | --- | --- | --- |
| 1 thin law, one visit | 500 | .990, .094 | .970, .078 | 1,871 of 2,000 (.936) |
| 2 the same, five folds | 500 | .988, .095 | .956, .078 | the same |
| 3 half treated | 500 | 1.000, .126 | .908, .075 | 3,724 of 4,000, and a length ratio up to 2.5 (1.67 here) |
| 4 two visits, wrong model | 400 | 1.000, .348 | .860, .100 | 1,871 |
| 5 six heavy rows | 500 | 1.000, .341 | .516, .134 | 1,871 |
| 6 four followers | 500 | .994, .025 | .674, .012 | 1,871 |
| 7 control, mass left out | 400 | .930 against 1.000 with it, so 7.0% rescued | | 8 of 1,000, about 70 expected |
| 8 control, ordinary interval | 200 | | .580 | at most 896 of 1,000 |

Each gate can fail for the fault it is there for: rev 1 would give cell 3 a length ratio near 12.7. The computed chance of .98 that a right method passes all cells is reproduced, and the pilot rates are above the .95 it assumes.

## Minor, for the builder

Cell 0 holds fits with more than one status: 1 of 16 draws had `sparse_arm_plugin`, the rest `influence_curve`. Both supply an interval, and the comparison of bytes includes the status, so nothing has to change. Say in the evidence page that the cell is not one status only.

## A correction to my first review

Section 1 there said that targeting forces the fitted risk of a constant level to 0. That holds when the level has its own fitted value. With a regression pooled over levels it need not, as the plan now says. So "the larger of the two is enough" rests on the plan's stated assumption, that the unscored people of the level have no higher mean risk than the scored ones, and on the draws above. It is not a theorem for every outcome model. The rule does not change, and the plan claims no conditional guarantee.

## Next

X385 merges, Codex builds from `bf0f735e`, and this thread reviews the build. After that the study goes to Google with the [runner brief](runner-brief-level.md), its pins filled in.
