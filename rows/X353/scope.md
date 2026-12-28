# X353 Bound the variance of a node with 1 to 5 followers and no event

Opened on 2026-12-28 by [X334](../X334/plan.md), which reuses the same bound. S1, triaged on 2026-12-28 ([plan](plan.md), [probes](probes/results.md)).

## Finding

The node-variance supplement bounds a row's residual variance by `h (1 - h)`, with h the exact upper limit of a risk with no event among m units (`inference/node_variance.py`, used at `longitudinal/sequential.py:5239` in cleverly-tmle `0c2e4d0b`). The residual variance at a risk below h is at most `h (1 - h)` only while h is at most 1/2. For m of 5 or less h passes 1/2 and the product falls again, so the term is no longer a bound.

| m | h | `h (1 - h)` | the largest variance at a risk up to h |
| ---: | ---: | ---: | ---: |
| 1 | .975 | .024 | .250 |
| 2 | .842 | .133 | .250 |
| 3 | .708 | .207 | .250 |
| 5 | .522 | .249 | .250 |
| 6 | .459 | .248 | .248 |

The error matters at m of 1 to 3. The docs state the bound without this condition.

## What to settle

1. Whether a fit can reach m of 1 to 3 at a flagged node under a `supported` label, and what its interval covers.
2. The repair: `p (1 - p)` with p the smaller of h and 1/2. It changes a variance, so the row is statistical. X334 already uses that form.
