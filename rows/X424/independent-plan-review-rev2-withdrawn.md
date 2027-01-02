# X424: the clearance of plan rev 2 is withdrawn

2027-01-01. **Verdict: amend, then implement.** This replaces the verdict of the [second reading](independent-plan-review-rev2.md), which missed the fault. It came out of [X399 rev 3](../X399/independent-plan-review-rev3.md). Nothing is built.

**1 blocker, 1 study change.** Script: [targeted.py](independent-plan-review/targeted.py), with its own seeds.

## Blocker

**B2. The formula removes the wrong fitted part.** Rev 2 subtracts the group's *initial* prediction from B and O. The reported B and O are averages of the *targeted* predictions. In a group with almost no responders, targeting can move the prediction a long way, because its weight is the inverse of a very small response chance. What is left after the subtraction then still holds part of the group, and the replacement risk is added on top.

In sample, with a logistic outcome model that has the interaction and no tilt, the initial fit already solves the equation, so targeting moves nothing. All of rev 2's screens, its study, and my second reading except one law had that form. It fails with cross-fitting or a model that shrinks:

| law, no tilt | outcome model | fits | main | rev 2 | targeted part |
| --- | --- | ---: | ---: | ---: | ---: |
| `extrap` | 5 folds | 500 | .596 | **.840** | .962 |
| `extrap`, empty group | 5 folds | 213 | .066 | **.638** | .920 |
| `few`, supported | shrinking | 199 | .920 | .920 | .980 |
| `ref_p2` | shrinking | 200 | .950 | .950 | .995 |
| `ref_p2` | 5 folds | 160 | .925 | .994 | .994 |
| `ordinary` | logistic | 250 | .968 | .968 | .968 |
| `few` | logistic | 250 | .924 | .980 | .980 |
| `extrap` | logistic | 250 | .592 | .976 | .976 |
| `extrap_mild` | logistic | 250 | .932 | .976 | .976 |

The median lengths of rev 2 and of the targeted part are equal to within .01 in every line.

**Repair, tested.** Take the fitted part from the surface that the reported mean averages.

- B: over the rows of the cut, when the arm is the reference, subtract w Q*(reference, W) and add w T. Q* is the targeted regression of the reference mean.
- O: over the rows of the cut *that received this arm*, subtract w Q*(A, W) of the natural-course solve and add w T. G is no longer used in O's movement. The cuts and their order still use it.

Both parts now add up to B and O exactly (largest gap 1e-14 in every run). So O' is a sum of nonnegative terms, and it is 0 only when the cut holds everything else at zero. Keep the guard for that case. No fit met it.

**Routes to settle in the amendment**

1. Complete outcomes: O is the mean of Y, so the fitted part of a row is its own Y.
2. AdaptiveIPTW's one-step form does not average a regression. Use the regression inside its plug-in part, and say that the sum does not hold there.
3. Folds, strata, CTMLE, DRTMLE and mapped inputs: name the surface for each. Where the reported mean is an average of a regression, a test checks that the fitted parts add up to it. Rev 2's reason for the initial prediction was that no common surface is recorded. Two surfaces are needed, one for each mean, and each solve has its own.
4. The condition for a vanishing addition now reads |Q* − v| in place of |U − v|.

## Study

The six cells cannot see B2, because all are in sample with the logistic model. Add `extrap` with 5 folds as a gated cell, and a control that uses rev 2's initial prediction in it. The cell is expected at .962. The control is expected at .84 and must fail the gate. Report its empty group separately, near .92. State the new cost after a smoke run.

## Rounds

This is the third reading with a blocker open, and the [rule](../../guide/early-challenge.md) is then to stop amending unless the owner decides. The choice is with Eric: one more amendment with the tested repair, or the simple safe form, which withholds the PAF interval where few responders agree.
