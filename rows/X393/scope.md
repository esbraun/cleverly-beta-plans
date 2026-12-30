# X393 A jackknife or replicate refit whose targeting did not converge counts without a warning

Found by the independent challenge of [X369](../X369/independent-plan-review.md)'s plan, finding 4, and confirmed on cleverly-tmle `3e2fe8ff`.

## The finding

`LTMLE(cluster_variance="jackknife")` refits without each cluster. A refit that raises, or that gives no finite estimate, is a failed refit and the interval is withheld. A refit whose targeting stops at its iteration limit has `converged == False` and a finite estimate. It enters the variance like the others, and no warning or record says so.

Reproduction: [bound.py](../X369/evidence-review/bound.py), with a small `step_bound` and 10 iterations. At seed 370 the full fit converges, 2 refits do not, 0 failures are recorded and no warning is given. The standard error is .07509, and .07355 with 20 iterations.

## What is not known

- How often it happens. It was forced by the settings. The few fits tried with default settings had none.
- Which other routes do it. Read from the code and not run: static regimens under the jackknife, and the replicate refits. To check: the jackknife of the point TMLE.

## Scope of the plan

1. Find every resampling route that refits a targeted estimator, and what each does with a refit that did not converge.
2. Decide one rule for all: count it with a warning that gives the number, or treat it as a failed refit. The full fit's own rule for a targeting that did not converge is the place to start.
3. A test per route with a forced case, and one that fails when the flag is ignored.
