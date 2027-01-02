# X428: review of the finished change

2027-01-02. Library `codex/x428` at 325a6ae3 against 6773ab0c, build report on main.

**Verdict: one repair, in the same run as the join with X426. 0 blockers, 1 major with a tested repair, 2 minors.**

## Major: the PAR gets no sampling noise when nobody in a group responds

The change adds the noise of the moved fraction to the PAF (`(d + zs')² − (zs)²`) and leaves the PAR with its slope alone. The argument is the same for both: the move is a bound, the truth can lie at it, and the sampling noise comes on top. X426 had this fault for means and differences ([its review](../X426/independent-build-review.md)). My plan reading looked at laws whose small group is large enough to hide it.

Rows in fours, the laws of [clus.py](independent-plan-review/clus.py) and X426's `mar.py`, PAR:

| law | fits | main | as built | repaired | median width against main: built | repaired |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `small12` | 300 | 265 | 268 | 288 | 1.00 | 1.31 |
| `small20` | 250 | 206 | 231 | 246 | 1.20 | 1.70 |
| `small8` | 300 | 275 | 275 | 286 | 1.00 | 1.14 |
| `extrap`, 5 folds | 150 | 91 | 149 | 149 | 16.8 | 16.8 |
| 200 x 10, 5%, good overlap | 100 | 96 | 96 | 96 | 1.00 | 1.00 |
| 200 x 10, 5%, poor overlap | 100 | 99 | 100 | 100 | 1.15 | 1.30 |
| 500 x 4, 2%, good | 100 | 98 | 99 | 99 | 1.03 | 1.14 |
| 500 x 4, 10%, poor | 100 | 94 | 96 | 98 | 1.00 | 1.09 |

**Repair.** On an empty cut of a PAR use the exact move `D = |(O' − B') − (O − B)|` from the two targeted solves (averaged with its sign over folds), and the squared reach `(D + zs)² − (zs)²`, where `s` is the noise of `N − I` summed within units. The slope reach stays as a minimum. Cuts with responders stay as they are. This is X426's rule for a difference. [par428.py](evidence/review/par428.py) has it (`exact`). Putting the noise on the slope reach instead (`floor` there) covers the same and is wider.

**Study.** Two more cells on `small12`, rows in fours: cell 15 as shipped, both targets at 3,724; cell 16 with `_empty_squared` off, where the PAR must fall below. I expect .96 for the PAR, .97 for the PAF, and .89 for the PAR of cell 16. The PAF of 16 only reports. In cell 13 the PAR stays a report, but `_empty_squared` now reaches it. Adjust the counts, the joint power, the synthetic test and the brief.

**Test.** `test_empty_noise` asserts that the PAR does not change; it must change now. Add a mutation that drops the noise of the PAR.

## Minors

1. The brief calls `python -m tests.studies.x428 design`, which the module refuses. `smoke` runs the design check.
2. The docs say "for PAR take the largest slope reach". That sentence changes with the repair, and so does the width statement in `policy-ratio-interval.md`.

## Answers

- **The PAR at tilt zero** lost its variance only inside this build. On main a clustered fit has no allowance, and tilt zero gives the fit's own standard error (six fits). No release note.
- **Tilted PAR and PAF on clustered rows** exist only on the joined tree. Keep them as they are on main: no allowance, and the sentence in the docs that the rule does not extend to nonzero tilts. [X433](../X433/scope.md) takes them in.

## What I checked

- Limits against my own calculation, PAR without and PAF with noise: 810 fits of seven laws before the repair, in sample and with 5 folds, agree to 4e-14, and the table's fits use the same code.
- PAF: covers 79 of 80 (`few`), 79 of 80 (`ref_p2`), 78 of 80 (`extrap`), 290 of 300 (`small12`), 145 of 150 (`small20`).
- The declaration has the gate on fits with no or agreeing responders in cells 4 and 10, the reason for it, and reports of all 4,000.
- 159 tests in the three files nearest the change pass. The static tier runs with the join.
