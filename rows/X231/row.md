---
order: 214
priority: S1
title: [Qualify SNMM intervals near the information floor](scope.md)
status: S1 EFA-048 fix, implemented and reviewed, study snmm-near-floor declared and running
owner: thread "Prepare sparse-data SNMM interval study [X231]"
next: Read the declared run when the runner reports (progress.md).
---

## Log

- 2026-12-19: Added independently verified sparse SNMM evidence with correctly specified nuisance means to X231. No change in priority or row count.
- 2026-12-22: Claimed; planning at cleverly-tmle main 4940e26b.
- 2026-12-22: Finding reproduced on main. Cause: the variance ignores leverage, so it is low by about (K-1)/K with K rare rows. Plan rev 1 corrects the influence curve and names the thin cell.
- 2026-12-22: Review 1 (2 blockers, 5 majors) adopted in plan rev 2: clustered variance, weighted limits, study size.
- 2026-12-22: Review 2 (0 blockers, 3 majors) adopted in plan rev 3.
- 2026-12-22: Review 3 (1 major, a test witness) adopted in plan rev 4. Plan phase done; handoff in progress.md.
- 2026-12-22: Implementation phase done on cleverly-tmle `claude/project-thread-6hjp2d`; two reviews resolved. Next is the second excluded pilot (pilot2/brief.md), then the study declaration.
- 2026-12-22: Study `snmm-near-floor` declared at cleverly-tmle `2ab5edb8`; design reviews 1 and 2 resolved. Next is the declared run (study/brief.md).
