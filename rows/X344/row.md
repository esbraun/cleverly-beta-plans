---
priority: S3
title: [Count the columns of hazard and dose models, so the global calibration tests and the dose bound can cap them](scope.md)
status: waiting for independent review (short repeat of the challenge, plan rev 4)
owner: thread "Plan calibration test fix for many columns [X344]", branch `claude/project-thread-w59490`
next: the repeat reads only the dose count with test 3 and the rule for a failed control in [plan.md](plan.md) rev 4; then the row is ready to implement
---

## Log

- 2026-12-25: X344 opened.
- 2026-12-27: claimed for triage, the plan and the plan review.
- 2026-12-28: plan rev 1 landed for review.
- 2026-12-28: plan review: 1 blocker, 3 majors, 5 minors, 1 nit, all adopted in rev 2. The blocker: the default library mostly fits the narrower model, so the size cells did not run the width they were cited for.
- 2026-12-28: repeat review of rev 2: implement, 5 minors, all adopted in rev 3. The plan waits for its independent challenge.
- 2026-12-28: [independent challenge](independent-plan-review.md) of rev 3 and its [check](independent-plan-review-check.md): 0 blockers, 1 major, 9 minors, all found by the challenge of the plan. The major: the plan counts the columns of a dose density, but the dose bound is only given for a classifier over the dose levels, so covered fits would lose their label. The caps, cells and gates stand. No hold.
- 2026-12-28: plan rev 4 adopts all 10 checked findings of the challenge and its extra one. A short repeat of the challenge is due.
