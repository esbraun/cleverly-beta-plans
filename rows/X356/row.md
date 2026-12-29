---
priority: S2
title: [A doubly robust projection depends on the coding of its basis](scope.md)
status: plan rev 3, on hold: waits for the final plan of X359; branch `claude/project-thread-ajdwu6`
owner: thread "Fix coding-dependent doubly robust projections"
next: when X359's plan is final, cut this plan down to the basis of the reduced regressions, then the independent challenge, before any code
---

## Log

- 2026-12-28: X356 opened.
- 2026-12-28: claimed. Triage at cleverly-tmle `581e1a3a`: real, S2, statistical. Recoding the basis alone moves the slope by a median of up to 2 standard errors and at most 5, also with a declared mechanism, where the interval is shown.
- 2026-12-28: plan rev 1. X359 opened for the unstable alternation, which the trial runs found.
- 2026-12-28: plan review of rev 1: 2 blockers, 4 majors. All fixed in rev 2. X359 gained a coverage finding on a shown interval.
- 2026-12-28: repeat review: no blocker, 2 majors, 5 minors. All taken as written in rev 3.
- 2026-12-28: on hold. X359 plan rev 1 takes projections out of the alternation, which removes cause D2 and most of the record mapping of section 3.4. Cause D1 (the basis given to the reduced regressions) stays here. A challenge report on rev 3, if one arrives, is kept for the shorter plan.
- 2026-12-29: from X313: `few_cluster_point_estimands` leaves `reruns-pending.md` with cleverly-tmle PR 1366 and gets a row in `recorded-before.md`. A change here that moves its `DRTMLE` projections adds its own change to that row, with a paired probe.
