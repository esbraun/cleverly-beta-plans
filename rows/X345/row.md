---
priority: S1
title: [Withhold the interval of an estimate that reads a treatment arm whose cost never varies](scope.md)
status: plan rev 6 in progress
owner: plan thread (claude/project-thread-fbx5yy)
next: plan rev 6 answers the two questions of the [build report](build-report.md) and finishes [studies.md](studies.md)
hold: no library code until plan rev 6 settles the study that the rule would stop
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
