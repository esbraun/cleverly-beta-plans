---
priority: S1
title: [Withhold the interval of an estimate that reads a treatment arm whose cost never varies](scope.md)
status: waiting for independent review of plan rev 7, second round
owner: plan thread (claude/project-thread-fbx5yy)
next: the second and last round reads the amendment ([answers](independent-plan-review-check.md)). Then the build
hold: no library code until the second round of the challenge is settled
---

## Log

- 2026-12-25: X345 opened, found by the X337 review and repeated on main. Claimed for the plan phase.
- 2026-12-25: Plan rev 1 landed. The gap also reaches longitudinal, mediation, external-control and score-check fits, and direct effects of a yes/no outcome.
- 2026-12-25: The [plan review](plan-review.md) found 1 blocker and 8 majors. Plan rev 2 answers them and adds the targeting curve and mixed regimens.
- 2026-12-25: The [second plan review](plan-review-2.md) found no blocker and 4 majors. Plan rev 3 answers them.
- 2026-12-25: The [third plan review](plan-review-3.md) found 1 major: the floor on the supplement must not reach static regimens. Plan rev 4 answers it.
- 2026-12-25: The [fourth plan review](plan-review-4.md) found no blocker or major. Plan rev 5 takes its edits and is final. The plan phase is closed and the row is free.
- 2026-12-29: claimed for the build. X336 and X337 are on cleverly-tmle main (`15be3f69`).
- 2026-12-29: the first step of the build stopped the row, as plan section 5 provides ([report](build-report.md), [studies](studies.md)). In the gated study `longitudinal-repeated-sdr` the rule withholds the visit-3 estimates in 16 of 1,000 draws of the control `correction_necessity`. That control reads the standard error, so the run would end with an error, and as failures the 16 draws exceed the 10 allowed. Second question: section 3, line 12 widens `constant_nodes`, which `_separated` also reads, so a constant level could hide a failed solve at another level. Also found: 6 primary draws of three studies get wider intervals, 4 change their label, and 2 draws of the reporting study `longitudinal-sdr` lose their intervals. The count of the other studies is not finished. No library code was written.
- 2026-12-29: claimed for plan rev 6. Eric chose today to start this plan and X334's now.
- 2026-12-29: plan rev 6. A constant level of a yes/no outcome costs the interval only when it may hide more than a tenth of the variance. A cost always loses it. The gated study keeps its verdicts, and one of its readers changes. The [count of studies](studies.md) is finished: no gated verdict moves, and about 20 few-cluster floors may rise. It waits for its independent challenge.
- 2026-12-29: the [independent challenge](independent-plan-review.md) of plan rev 6 says amend: 3 blockers, 9 majors and 3 minors, not checked yet. The blockers concern the mixed-level rule of section 2.2a. It finds that the rule for a whole arm can go ahead on its own.
- 2026-12-29: the challenge's scripts were run again and all 15 findings hold ([answers](independent-plan-review-check.md)). Plan rev 7 keeps the rule for whole arms and whole regimens. The part for regimens that mix treatment levels, with the 3 blockers and 6 of the 9 majors, is [X385](../X385/scope.md). One major changes section 2.4. One is Fix-22 and one X382.
