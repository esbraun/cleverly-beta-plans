---
priority: S1
title: [A score in extreme units gets a wrong calibration slope and interval](scope.md)
status: plan rev 2 waits for its second independent review, of the amendments only; statistical
owner: plan thread of X381 (claimed 2026-12-30)
next: the second review of [plan rev 2](plan.md) at cleverly-tmle `fcae02df`, then the build
hold: no build, launch or merge until the second review finds the two blockers of [independent-plan-review.md](independent-plan-review.md) repaired
---

## Log

- 2026-12-29: X381 opened, found by the thread of X343. The [scope](scope.md) has the reproduction. Severity not set yet.
- 2026-12-29: Severity S1 by the audit's rule: a wrong estimate and interval that read `supported`, with no warning. The slope at 1e-10 is .0002 (SE .0003) and should be .108, with status and label `supported` for all three estimates. The input is rare, so it goes behind the other S1 rows. Statistical.
- 2026-12-30: claimed for the plan.
- 2026-12-30: [Stopped before a plan](findings.md). The shared log fit moves calibration with the unit. A separate solve loses all seven supported intervals on an ordinary draw. S1 stands.
- 2026-12-30: [Decision](decision.md), by the session that runs the local builds and open to the owner: one shared fit stays, equal results are asked on the difference scale only, and the score is centred as well as scaled. [X388](../X388/scope.md) opened for the working models.
- 2026-12-30: Second attempt [stopped](second-attempt.md). With known treatment probabilities and fixed wrong outcome regressions the log slope gap between units 1 and 10 remains first order. S1 stands.
- 2026-12-30: The [decision](decision.md) is corrected: the second attempt is right that wrong regressions leave a first-order difference between units. The repair it tried passed every hard input so far, so the third attempt starts from it. Two points are added, for very small units and for the Jacobian.
- 2026-12-30: claimed for the third plan attempt, by a session that wrote neither of the two.
- 2026-12-30: the requirement on units judged on its own before planning. Right in substance, one condition short: the gap between units vanishes against the standard error only when both nuisances converge, not the outcome regressions alone ([decision](decision.md), second correction). [X392](../X392/scope.md) opened for the Jacobian of the reported interval, which no supported interval rests on.
- 2026-12-30: [plan rev 1](plan.md). The calibration is solved in a centred and scaled coordinate, and the risk columns of the log-ratio scale are centred and scaled too. That second step removes the low coverage at very small units, which came from a lost direction. No supported ordinary interval is lost in 2,288 paired fits, and no study reruns. A nanosecond time stamp shows the defect today, so it needs no exotic unit.
- 2026-12-30: the [independent review](independent-plan-review.md) of plan rev 1: stop, 2 blockers, 5 majors, 2 minors. The [check](independent-plan-review-check.md) ran its scripts and confirms all nine. Hold set.
- 2026-12-30: the blockers that the review found: a supported fit of two close scores fails or loses its label, and the paired interval collapses to a supported point at 1e-20. Both are in today's code too, the first at other offsets.
- 2026-12-30: the majors that the review found: row order changes the fit through rows of weight 0; the line at a high level cannot be read from the reported covariance; the coverage claim with wrong regressions held for two laws only; T8 rejected correct results; the replay of the study could not decide its stop.
- 2026-12-30: [plan rev 2](plan.md). The fallback of the rank search starts from the widest rank, which removes the failures at every offset tried, where a looser cut only moved them. The paired row is built from the difference of the scores. All registered log-ratio draws of the study were refitted with the trial: no fit fails and no verdict changes.
