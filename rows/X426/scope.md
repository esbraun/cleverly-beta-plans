# X426: ratios of two means with missing outcomes and few responders

Opened on 2027-01-01 from the [independent plan review of X424](https://github.com/esbraun/cleverly-beta-plans/blob/92424c8d4b9485fd06262dce9357f92331706a6f/rows/X424/independent-plan-review.md) and the route audit in [its plan](https://github.com/esbraun/cleverly-beta-plans/blob/92424c8d4b9485fd06262dce9357f92331706a6f/rows/X424/plan.md).

**What is wrong.** When few responders decide a group, their outcomes can hide part of the risk. `rr` and `or` of two arms add no variance for that when outcomes are missing. A ratio against the natural course, such as `ey0` over `ey_obs`, adds it through the slope of the logarithm, which understates a large change.

**Size**, on cleverly-tmle `ab7b9df6` ([logratio.py](https://github.com/esbraun/cleverly-beta-plans/blob/92424c8d4b9485fd06262dce9357f92331706a6f/rows/X424/independent-plan-review/logratio.py), 400 fits per law, n 2,000, one to two expected responders in one group). All were labelled `experimental`.

| law | `rr` covers | `ey0` over `ey_obs` covers |
| --- | ---: | ---: |
| `few` | .518 | .945 |
| `extrap` | .653 | .778 |
| `ref_p2` | .355 | .918 |

**To settle**

1. Which ratios have no addition at all, and why `rr` is one of them.
2. Use X424's farthest risk on the scale of the ratio, in place of the slope.
3. The other routes that X424's audit names: shared policies, longitudinal and survival ratios, and relative mediation effects.
4. The clustered PAR and PAF have their own row, [X428](../X428/scope.md). Clustered ratios stay here.
5. Whether a caution already fires on these fits. If not, the row is S1.
6. Means and differences have the same gap. With missing outcomes, `ate` covers .36 and `ey1` covers .40 in `few` (300 fits, [clustered.py](https://github.com/esbraun/cleverly-beta-plans/blob/92424c8d4b9485fd06262dce9357f92331706a6f/rows/X424/independent-plan-review/clustered.py)). Of those fits 255 are labelled `experimental`. The other 45 are labelled `supported`, and 1 of them covers. Decide whether this row takes them in, and raise it to S1 if those 45 would carry no caution.
