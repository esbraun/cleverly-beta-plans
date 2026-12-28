---
priority: S2
title: [The alternation of a doubly robust projection is unstable](scope.md)
status: plan rev 3 in check of its fixes; branch `claude/project-thread-p3th42`
owner: thread "Rank and plan unconverged DR-TMLE intervals"
next: the repeat review of the fixes, then the independent challenge, before any code
---

## Log

- 2026-12-28: X359 opened.
- 2026-12-28: claimed for triage and plan.
- 2026-12-28: triage at cleverly-tmle `6c3037aeb`: real, S2, statistical. Intervals that read `supported` cover 0.92 to 0.97 on 2,600 fresh draws. Unsolved fits cover no worse than solved ones, so no withholding rule ships ahead of the repair.
- 2026-12-28: plan rev 1: projections leave the alternation. Build it before X356, whose second cause it removes. X361 opened for arm means.
- 2026-12-28: plan review of rev 1: no blocker, 3 majors, 9 minors. The majors: the study's own first-run check would stop the rerun; an in-sample `Q_r` that follows single rows undercovers and the condition was not stated; four readers would say that equation (10) was solved or refuse the record. All fixed in rev 2.
- 2026-12-28: repeat review of rev 2: no blocker, 1 major (the guard in force did not reach the support key, so every declared projection would have lost `supported`), 4 minors. All fixed in rev 3.
