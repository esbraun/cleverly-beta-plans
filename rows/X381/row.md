---
priority: S1
title: [A score in extreme units gets a wrong calibration slope and interval](scope.md)
status: the reading of the repairs is answered (cleverly-tmle f00c0d6c, PR 1382), waits for one more reading
owner: local builds (build)
next: a reading of commit f00c0d6c only, then CI and the merge of PR 1382 ([check](repair-reading-check.md))
hold: no merge until the repairs of the [review](independent-review.md) are read by someone who did not write them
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
- 2026-12-30: the [second review](independent-plan-review-repeat.md): amend, 1 blocker, 4 majors, 1 minor. The two blockers of the first are closed. The [check](independent-plan-review-repeat-check.md) confirms all six.
- 2026-12-30: the blocker that the second review found: for two scores about 1e-11 apart the fit drops the direction of their difference, and the paired interval is a sixth of its length and `supported`. Today's code has it too.
- 2026-12-30: the majors that the second review found: the gate on ordinary fits did not say how it treats a change of rank; a value on a row of weight 0 switches off the check for a fitted curve; T8 passed a one-step in raw coordinates; the replay comparison kept committed values for missing draws.
- 2026-12-30: [plan rev 3](plan.md). A comparison whose difference the fit has lost is refused, by two conditions that are read only when a direction was dropped. No registered draw and no ordinary fit meets it.
- 2026-12-30: the [closing read of rev 3](independent-plan-read-rev3.md): not closed, 1 blocker, nothing else. The [check](independent-plan-read-rev3-check.md) confirms it.
- 2026-12-30: the blocker that the closing read found: the refusal does not see where the noise is. With scores 1e-12 apart and noise a thousand times larger on some rows, 59 of 60 fits read `supported` and 52 miss.
- 2026-12-30: [plan rev 4](plan.md). The refusal also reads the error that the lost part can leave, in standard errors of the row. It refuses every wrong fit of the closing read and none of 6,442 practical comparisons. If the next read finds this rule wrong too, there is no further round on it: `compare=` is refused for every pair whose gap is so small that a direction was dropped, by a plain threshold on the gap, and the finer rule gets a row of its own.
- 2026-12-30: the [read of plan rev 4](independent-plan-read-rev4.md): the blocker is closed and the hold can be cleared, 0 blockers, 0 majors, 3 minors. The [check](independent-plan-read-rev4-check.md) reran its scripts and confirms the three. They are wording, and are in the plan. Hold lifted on that finding.
- 2026-12-30: built ([report](build-report.md)). The replay of 38,400 fits changes no verdict in 49 cells, and 32 mutations are caught. Two questions are open: 80 identical clusters now raise `ZeroDivisionError` where main answers, and a second pair outside the ordinary set goes from `supported` to `experimental`.
- 2026-12-30: main merged in ([report](build-report-merge.md)), PR 1380 opened. One clash that git did not show is repaired: a replicate covariance could be mapped back twice. 1,800 replayed fits change no verdict in 49 cells. 80 identical clusters still raise `ZeroDivisionError`.
- 2026-12-30: the [independent review](independent-review.md) of the finished change: 0 blockers, 1 major, 2 minors, all repaired in bd5f8c44. Identical clusters keep the answer of main. The hold stays until the repairs are read.
- 2026-12-30: the [reading of the repairs](repair-reading.md): 1 blocker, 1 major, 1 minor, all [confirmed](repair-reading-check.md). The shortcut of bd5f8c44 let a wrong comparison read `supported`. It is replaced in f00c0d6c: the rule of rev 4 is read wherever the row has a standard error, and without one the directions of the scores are counted.
