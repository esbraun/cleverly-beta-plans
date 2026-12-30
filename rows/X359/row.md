---
priority: S2
title: [The alternation of a doubly robust projection is unstable](scope.md)
status: planning, checking the independent review of plan rev 3; branch `claude/project-thread-p3th42`
owner: thread "Rank and plan unconverged DR-TMLE intervals"
next: check each finding, then plan rev 4
hold: no code until the blocker of independent-plan-review.md (a shifted target with no finite solution) is checked and closed
---

## Log

- 2026-12-28: X359 opened.
- 2026-12-28: claimed for triage and plan.
- 2026-12-28: triage at cleverly-tmle `6c3037aeb`: real, S2, statistical. Intervals that read `supported` cover 0.92 to 0.97 on 2,600 fresh draws. Unsolved fits cover no worse than solved ones, so no withholding rule ships ahead of the repair.
- 2026-12-28: plan rev 1: projections leave the alternation. Build it before X356, whose second cause it removes. X361 opened for arm means.
- 2026-12-28: plan review of rev 1: no blocker, 3 majors, 9 minors. The majors: the study's own first-run check would stop the rerun; an in-sample `Q_r` that follows single rows undercovers and the condition was not stated; four readers would say that equation (10) was solved or refuse the record. All fixed in rev 2.
- 2026-12-28: repeat review of rev 2: no blocker, 1 major (the guard in force did not reach the support key, so every declared projection would have lost `supported`), 4 minors. All fixed in rev 3.
- 2026-12-29: from X313: `few_cluster_point_estimands` leaves `reruns-pending.md` with cleverly-tmle PR 1366 and gets a row in `recorded-before.md`. A change here that moves its `DRTMLE` projections adds its own change to that row, with a paired probe.
- 2026-12-30: independent challenge of plan rev 3 at cleverly-tmle `3447345d2`: 1 blocker, 14 majors, 1 minor, not checked yet. On hold.
