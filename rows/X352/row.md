---
priority: S1
title: [Repair the ratio of two policies that differ on few rows](scope.md)
status: claimed for the plan and its review; branch `claude/project-thread-4ydajo`
owner: thread "Plan fix for ratios of similar policies [X352]"
next: check of plan rev 2 by its reviewer, then the independent challenge
---

## Log

- 2026-12-28: X352 opened.
- 2026-12-28: ranked S2 and claimed for the plan. In a first pass of package fits the interval misses at .77 to .83 in the worst laws, but every ratio of two policies reads `experimental`, so no wrong interval is shown as `supported`. The ratios that do read `supported` compare two static arms, which this fault does not reach.
- 2026-12-28: ranked again, now S1. The first rank was wrong: the indirect effect of a mediation fit is a ratio of two means that share every treated row, and with a mediator-outcome confounder it reads `supported`. Its interval covers .753 at 2,000 rows with a risk near .01 (evidence/mediation.txt).
- 2026-12-28: plan rev 1 written, against X334's plan rev 6.
- 2026-12-28: [plan review](plan-review.md) of rev 1: 0 blockers, 4 majors, 6 minors. All adopted in rev 2, which adds `paf`, a second `supported` route.
