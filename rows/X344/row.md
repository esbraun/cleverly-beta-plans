---
priority: S3
title: [Count the columns of hazard and dose models, so the global calibration tests and the dose bound can cap them](scope.md)
status: planning
owner: thread "Plan calibration test fix for many columns [X344]", branch `claude/project-thread-w59490`
next: repeat review of the fixes in [plan.md](plan.md) rev 2, then the independent challenge
---

## Log

- 2026-12-25: X344 opened.
- 2026-12-27: claimed for triage, the plan and the plan review.
- 2026-12-28: plan rev 1 landed for review.
- 2026-12-28: plan review: 1 blocker, 3 majors, 5 minors, 1 nit, all adopted in rev 2. The blocker: the default library mostly fits the narrower model, so the size cells did not run the width they were cited for.
