---
priority: S3
title: [Count the columns of hazard and dose models, so the global calibration tests and the dose bound can cap them](scope.md)
status: waiting for independent review (plan rev 3)
owner: thread "Plan calibration test fix for many columns [X344]", branch `claude/project-thread-w59490`
next: independent challenge of [plan.md](plan.md) rev 3, before any library code
---

## Log

- 2026-12-25: X344 opened.
- 2026-12-27: claimed for triage, the plan and the plan review.
- 2026-12-28: plan rev 1 landed for review.
- 2026-12-28: plan review: 1 blocker, 3 majors, 5 minors, 1 nit, all adopted in rev 2. The blocker: the default library mostly fits the narrower model, so the size cells did not run the width they were cited for.
- 2026-12-28: repeat review of rev 2: implement, 5 minors, all adopted in rev 3. The plan waits for its independent challenge.
