# X428: independent review of plan rev 1

2027-01-01, plan at 520dbaed, library at `ab7b9df6`. I wrote the rule from the two targeted solves ([clus.py](independent-plan-review/clus.py)) and then ran it on the plan's draws. It gives the plan's counts: PAR and PAF cover 100 and 97 of 100 with ids (main 29 and 28), 100 and 99 with shared outcomes, 100 and 100 with unequal sizes.

**Verdict: amend, then one reading of the amendment.** 0 blockers, 1 major, 4 minors. Counting clusters, crediting by cluster and taking the two targeted surfaces are right.

## M1 (major). The PAF misses the study's own line in `extrap`

The study asks for 3,724 hits of 4,000, which is .931. In its `extrap` cell (ids in fours, 5 folds) I get, over 450 fits:

| | PAR | PAF | PAF, no responder |
| --- | ---: | ---: | ---: |
| main, 390 fits | .608 | .605 | |
| plan | 449 of 450 | **414 of 450 (.920)** | 104 of 132 |
| repair, 390 fits | 389 of 390 | **388 of 390 (.995)** | 132 of 132 |

At .920 the cell passes with a probability under 1%, so the study would go red after the build. The plan saw 38 of 40.

Cause, the same as in X426: in a group without responders the move is a fixed bound and no random error. Its square must not simply be added to the variance, because the noise comes on top when the truth lies near the bound. Fits without ids reach .962 on this law, and I have not traced that difference.

**Repair, tried** (column `sum`). On a cut without a responder let the squared reach of the PAF be (D + z s')² − z² s². Here s is the cluster standard error of the PAF at the reported means, and s' the same with the slopes at the moved means. Other cuts and the PAR stay as planned. The price is a median width that grows from 1.00 to 1.06, 1.23 to 1.36 and 1.41 to 1.52 times main's in the three laws of the next point with few events.

## Minors

1. **Say what ordinary fits pay.** With three continuous covariates and a shared cluster effect, 60 fits per law, in sample. PAF under the plan, width against main:

   | law | widened | median | 95% quantile | main covers | plan covers |
   | --- | ---: | ---: | ---: | ---: | ---: |
   | 500 clusters of 4, 10% events, good overlap | 0% | 1.00 | 1.00 | 58 | 58 |
   | 200 of 10, 10%, good | 0% | 1.00 | 1.00 | 58 | 58 |
   | 50 of 40, 10%, good | 7% | 1.00 | 1.05 | 58 | 58 |
   | 500 of 4, 2%, good | 47% | 1.00 | 1.49 | 58 | 60 |
   | 200 of 10, 5%, poor | 70% | 1.21 | 2.57 | 58 | 60 |
   | 50 of 40, 5%, poor | 88% | 1.41 | 2.77 | 58 | 59 |

   I accept this. Fits without ids already pay the same kind of addition on main, and a clustered fit should not look more certain. But §2a speaks only of lost intervals. Put the widths in the user impact, and add one such law to the study as a reported cell.
2. **Match X424 rev 3**, which is cleared. Its names are `_ratio_inputs` and `_qualifying_cuts` with an optional count; this plan has `Move` and `units`. Take X424's helpers and add only the count, the credit and the new reach of M1.
3. `mixed` PAF covers 95 of 100 in the plan's screen and in mine. That passes the line, but run 300 draws before the study is declared.
4. Where responders disagree, nothing is added (26 of 29 for the PAF). Keep the docs sentence and name `poor_overlap` in it, as in X424.

**Study design.** Not cleared, because of M1. The laws, truths, controls and seeds are right. After the repair run `extrap` on at least 300 new draws first, and expect about .99.

Priority stays S1: these intervals are labelled supported.
