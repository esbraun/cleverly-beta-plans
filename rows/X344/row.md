---
priority: S3
title: [Count the columns of hazard and dose models, so the global calibration tests and the dose bound can cap them](scope.md)
status: independent challenge and its repeat checked, no blocker or major left; three sentences to write in, then ready to implement
owner: thread "Plan calibration test fix for many columns [X344]", branch `claude/project-thread-w59490`
next: the three changes of [the check of the repeat](independent-plan-review-repeat-check.md), then implement; no further plan review
---

## Log

- 2026-12-25: X344 opened.
- 2026-12-27: claimed for triage, the plan and the plan review.
- 2026-12-28: plan rev 1 landed for review.
- 2026-12-28: plan review: 1 blocker, 3 majors, 5 minors, 1 nit, all adopted in rev 2. The blocker: the default library mostly fits the narrower model, so the size cells did not run the width they were cited for.
- 2026-12-28: repeat review of rev 2: implement, 5 minors, all adopted in rev 3. The plan waits for its independent challenge.
- 2026-12-28: [independent challenge](independent-plan-review.md) of rev 3 and its [check](independent-plan-review-check.md): 0 blockers, 1 major, 9 minors, all found by the challenge of the plan. The major: the plan counts the columns of a dose density, but the dose bound is only given for a classifier over the dose levels, so covered fits would lose their label. The caps, cells and gates stand. No hold.
- 2026-12-28: plan rev 4 adopts all 10 checked findings of the challenge and its extra one. A short repeat of the challenge is due.
- 2026-12-28: [repeat](independent-plan-review-repeat.md) on rev 4 and its [check](independent-plan-review-repeat-check.md): 0 blockers, 0 majors, 3 minors (the classifier-ratio route, the settings of test 3, two readings of a control).
