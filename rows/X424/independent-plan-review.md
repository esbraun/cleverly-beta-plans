# X424: independent review of plan rev 1

2027-01-01. **Verdict: amend, then implement. The amendment needs one more reading, because the rule changes.** Plan at plans `974c0bfd`. Code at cleverly-tmle `ab7b9df6`.

**1 blocker, 1 major, 4 minors.** Moving both means together is right. Skipping the direction where the moved denominator reaches 0 is not: it leaves supported intervals that are too narrow. One formula removes the case.

Scripts: [pole.py](independent-plan-review/pole.py) and [logratio.py](independent-plan-review/logratio.py), with their own seeds.

## The three points asked

1. **Skipping O' ≤ 0 is not safe** (B1).
2. **Keep S1.** The plan reads S2 from a coverage of .909. At the law `extrap` below, `supported` intervals cover .600 on main. That is under .90 with no caution, which [cautions](../../guide/cautions.md) section 4 calls urgent.
3. **No label change first. Agreed.** Cautions section 5 starts no work that only changes which label prints, and the repair is close. If the repair is not merged by the end of 2027-01-03, raise it again: withholding the limits would then be the first change, not a label.

## Claims checked

| claim | verdict |
| --- | --- |
| the remainder v(Ou − Bv)/(O²(O + v)) | right, derived apart |
| the exact change equals the linear one times O/O' | right |
| one absolute value after averaging the signed changes over folds | right: the estimate is that average |
| the addition never lowers a bound and is o(1/n) under the stated mass condition | right |
| all pole cases screened covered (72 of 72) | true at those laws, and not in general (B1) |
| 3,724 of 4,000, and the control's power at .909 | right |
| the studies stand | agreed for the gates on a single fit. Larger limits only help them |

## Blocker

**B1. A skipped direction leaves the interval too narrow.** The plan subtracts the full movement q from the fitted mean. That is right when the fitted risk sits at the endpoint. An empty group has no endpoint: its fitted risk is a prediction from the other groups. Subtracting a whole unit of risk then takes O below 0, although O cannot fall by more than the group contributes. The plan skips that direction, and the linear step is all that is left.

Law `extrap`: n 2,000, W and A each .5, response .9 except .002 for A=1, W=1 (one expected responder). Risks are .01, .30 (A=0) and .05, .01 (A=1). The outcome model has the interaction. When the group is empty, the model predicts a high risk there and the truth is low. 500 fits per law:

| law | fits | main | plan | pole repaired | farthest risk |
| --- | --- | ---: | ---: | ---: | ---: |
| `extrap` | all | .602 | **.882** | .992 | .962 |
| | supported (493) | .600 | **.884** | .992 | .961 |
| | O' ≤ 0 (63) | .111 | **.111** | .984 | .984 |
| | empty group (203) | .034 | .724 | .995 | .921 |
| `extrap_mild` | all | .952 | .966 | .972 | .972 |
| `few` | all | .928 | .990 | .990 | .990 |
| `ref_p2` | all | .958 | 1.000 | 1.000 | 1.000 |

A separate run of 250 fits of `extrap` gave .888 for the plan.

*Repair: farthest risk.* For each cut and direction, set the risk of the cut to the farthest value the responders allow, and recompute both means:

- up (only zeros, or empty): risk q. Down (only ones, or empty): risk 1 − q.
- B' = B + Σ_cut w H (M(to) − M(fitted))/Wt, and the same for O' with G. At tilt 0, M is the risk itself.

O' is then what the other rows contribute plus a term that cannot be negative, so the case O' ≤ 0 goes away except for rounding, or when the cut holds all of O. At an endpoint fit it equals the plan's movement. It is also shorter: in the empty groups of `extrap` the median length is 2.3, against 7.5 for the plan. The fitted risk in my script is the initial prediction that the record already holds. Use the targeted risk if it can be had at every row, and say which. Keep a guard: if O' is still 0 or less, state what happens.

"Pole repaired" uses this formula only where O' ≤ 0. It also works, but it keeps two rules and the longer intervals. I recommend the single formula. Rerun oracle.py and attack.py with it.

X399's rev 2 must use the same formula with its tilt, and repeat the laws of its B1 table. My prototype there used the movement that this review replaces.

## Major

**M1. The study cannot see B1.** Its poles all sit in `few` and `reference`, where skipping is harmless. Add `extrap` as a gated cell, with the slope-only rule as its control (it covers about .60). At .962 the cell passes its gate almost surely. Report the empty group separately and declare beforehand that it is expected near .92. Cost: about .07 CPU-hours per added cell.

## Minors

1. **Fold reports.** The fold formula is new and no fit has run through it. Besides the arithmetic test, run one screen of 1,000 draws on a complete-outcome law with few treated rows and `cv_evaluation=True` (cautions section 4).
2. **Name the caution.** A new plan names the caution beside the label (cautions section 5). Few responders are `thin_data` with `few_events`, which the plan mentions in §8. Say that `extrap` must fire it.
3. **Docs.** Say that the interval can reach below any plausible fraction, and that an empty group's fitted risk is a prediction.
4. **Log ratios.** Your finding holds and is larger than the plan suggests. In 400 fits per law on main, `rr` covers .52 (`few`), .65 (`extrap`) and .36 (`ref_p2`), and `ey0` over `ey_obs` covers .95, .78 and .92. All are labelled `experimental`. This is now X426. Clustered PAF has one example and no coverage figure, so it goes in the same scope as a question.

## Study design

Not cleared yet. With `extrap` added and the rule amended, the laws, gate, seeds and runner brief are fine, and I will clear it with the amendment.
