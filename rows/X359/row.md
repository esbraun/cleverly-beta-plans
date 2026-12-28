---
priority: S2
title: [The alternation of a doubly robust projection is unstable](scope.md)
status: plan rev 1 in review; branch `claude/project-thread-p3th42`
owner: thread "Rank and plan unconverged DR-TMLE intervals"
next: plan review, then the independent challenge, before any code
---

## Log

- 2026-12-28: X359 opened.
- 2026-12-28: claimed for triage and plan.
- 2026-12-28: triage at cleverly-tmle `6c3037aeb`: real, S2, statistical. Intervals that read `supported` cover 0.92 to 0.97 on 2,600 fresh draws. Unsolved fits cover no worse than solved ones, so no withholding rule ships ahead of the repair.
- 2026-12-28: plan rev 1: projections leave the alternation. Build it before X356, whose second cause it removes. X361 opened for arm means.
