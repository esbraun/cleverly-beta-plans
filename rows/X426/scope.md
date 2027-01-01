# X426: ratios of two means with missing outcomes and few responders

Opened on 2027-01-01 from the [independent plan review of X424](../X424/independent-plan-review.md) and the route audit in [its plan](../X424/plan.md).

**What is wrong.** When few responders decide a group, their outcomes can hide part of the risk. `rr` and `or` of two arms add no variance for that when outcomes are missing. A ratio against the natural course, such as `ey0` over `ey_obs`, adds it through the slope of the logarithm, which understates a large change.

**Size**, on cleverly-tmle `ab7b9df6` ([logratio.py](../X424/independent-plan-review/logratio.py), 400 fits per law, n 2,000, one to two expected responders in one group). All were labelled `experimental`.

| law | `rr` covers | `ey0` over `ey_obs` covers |
| --- | ---: | ---: |
| `few` | .518 | .945 |
| `extrap` | .653 | .778 |
| `ref_p2` | .355 | .918 |

**To settle**

1. Which ratios have no addition at all, and why `rr` is one of them.
2. Use X424's farthest risk on the scale of the ratio, in place of the slope.
3. The other routes that X424's audit names: shared policies, longitudinal and survival ratios, and relative mediation effects.
4. Clustered PAF skips the addition. One fit missed. Measure its coverage before deciding.
5. Whether a caution already fires on these fits. If not, the row is S1.
