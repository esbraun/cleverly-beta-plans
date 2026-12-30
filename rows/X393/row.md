---
priority: S3
title: [A jackknife or replicate refit whose targeting did not converge counts without a warning](scope.md)
status: two plan runs stopped, each on a rule that failed its own test; a fresh planner takes the third
owner: free
next: test the rule of [evidence.md](evidence.md), section 7 (one bound per estimate on the effect of all short solves), then the plan. X369 item 3.5 keeps its own decision until a rule here survives
---

## Log

- 2026-12-30: X393 opened from the challenge of X369's plan and ranked S3: a silent wrong share of a standard error, so far seen only with a small step bound and few iterations.
- 2026-12-30: claimed for the plan.
- 2026-12-30: stopped before plan. A whole-refit failure removes five other-arm intervals in 30 default rare-event fits. See [evidence](evidence.md).
- 2026-12-30: the rule "a refit whose score is within its own tolerance counts" failed: with `sample_size` and one short step all 16 refits pass and the standard error is 4.34% too small. A third rule is written down and not tested.
