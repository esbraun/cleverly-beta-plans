# X393 A jackknife or replicate refit whose targeting did not converge counts without a warning

Found by the independent challenge of [X369](../X369/independent-plan-review.md)'s plan, finding 4, and confirmed on cleverly-tmle `3e2fe8ff`.

## The finding

`LTMLE(cluster_variance="jackknife")` refits without each cluster. A refit that raises, or that gives no finite estimate, is a failed refit and the interval is withheld. A refit whose targeting stops at its iteration limit has `converged == False` and a finite estimate. It enters the variance like the others, and no warning or record says so.

Reproduction: [bound.py](../X369/evidence-review/bound.py), with a small `step_bound` and 10 iterations. At seed 370 the full fit converges, 2 refits do not, 0 failures are recorded and no warning is given. The standard error is .07509, and .07355 with 20 iterations.

## What X369 already does

[X369](../X369/plan.md) rev 3 makes such a refit a failed refit in the jackknife of `LTMLE`, for fitted and static regimens. The interval is then withheld with a warning.

## What is not known

- How often it happens. It was forced by the settings. With default settings none of 1,200 refits in one design and none of 2,808 in the cells of a registered study did it.
- Which other routes do it. Read from the code and not run: the jackknife of the point TMLE (`src/cleverly/estimators/tmle.py:6284`) and the replicate refits of both estimators.

## Scope of the plan

1. For each of these routes, what does a refit that did not converge do?
2. Take X369's rule unless a route gives a reason against it.
3. A test per route with a forced case, and one that fails when the flag is ignored.
