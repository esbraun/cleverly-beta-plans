---
priority: S1
title: [Withhold the interval of a longitudinal mean when one of its treatment levels shows one outcome value](scope.md)
status: plan rev 3 waits for a session that did not write it to read the answers to the last two blockers
owner: cloud thread, plan phase
next: that reading ([answers](independent-plan-review-repeat-check.md)). With both closed, the hold goes and the plan is final. The build waits until X345 is merged
hold: no build until a session that did not write the plan finds the two blockers of [independent-plan-review-repeat.md](independent-plan-review-repeat.md) closed
---

## Log

- 2026-12-29: X385 opened, split from X345 after the independent challenge of its plan rev 6.
- 2026-12-30: claimed for the plan phase.
- 2026-12-30: [plan rev 1](plan.md). Any constant level withholds the interval, for every outcome. A refined share gives back none of 306 registered estimates. Three findings widen the scope: hazard fits have the same gap, so does a treatment rule at one visit in `TMLE` (a cost covered in 0 of 95 draws), and a level at an earlier visit must be read too (0 of 91). [X386](../X386/scope.md) opened for event curves.
- 2026-12-30: the coordinator, not Eric, chose question 1 of the plan: this fix first, then [X387](../X387/scope.md) for a wider yes/no interval. Eric can change it until the build merges. The rule under review is unchanged.
- 2026-12-30: the [independent challenge](independent-plan-review.md) of rev 1 found 3 blockers, 6 majors and 2 minors, and the [check](independent-plan-review-check.md) confirms all. Blockers: a natural visit inside a plan was not read, the stacked regression has other coefficients than the clever covariate, and the floor replay could turn decisions around. Hold set.
- 2026-12-30: [plan rev 2](plan.md) answers each finding. The price for yes/no outcomes is higher than rev 1 said: most intervals that are lost there cover.
- 2026-12-30: the [second and last round](independent-plan-review-repeat.md) closed blockers 1 and 3 of the first and found 2 blockers, 2 majors and 5 minors. The [check](independent-plan-review-repeat-check.md) confirms all. Blockers: the correction of the floor sums can turn a decision around, and a working-model coefficient can read only some people of a regimen.
- 2026-12-30: [plan rev 3](plan.md) takes the simplest safe form for both. An entry of the floor table with a flagged draw goes to 40 unless a full new run gives less, and a coefficient is judged on its own rows.
