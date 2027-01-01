---
priority: S2
title: [The median over repeated splits leaves out the hidden variance of a policy contrast](scope.md)
status: reviewed and screened, X396 and X384 together; in its pull request; statistical
owner: cleverly-tmle branch claude/project-thread-iozf8w (review and merge)
next: merge cleverly-tmle PR 1399 on green checks, then close both rows
---

## Log

- 2026-12-29: X384 opened.
- 2026-12-30: ranked S1. Two repeated fits read `supported` and cover too little: `paf` (.878), which X352 repairs, and two policies in `AdaptiveIPTW` (.862), which nothing repairs yet. For the latter one split has the fault too, so it has a row of its own, X396.
- 2026-12-31: X334 is on main (`83bee4ba`). Claimed for the plan, together with X396.
- 2026-12-31: goes on at ordinary priority, its plan included ([cautions](../../guide/cautions.md)): X413 marks the fit, and this row adds the missing variance.
- 2026-12-31: the build starts from the reviewed branch of X352 (`aa07f609`), whose library code is final.
- 2027-01-01: built on `codex/x396` at `b825d47a` ([report](../X396/build-report.md)). 15 of 15 planted faults are caught; 220 of 228 compared records are unchanged, and the other eight moved as explained. 16 registered cells move. The example in section 4E of the plan had a wrong number (.00493, not .00580).
- 2027-01-01: the [screen](../X396/independent-review.md#reading-of-the-screen) clears every gate that can be read: .995 to 1.000 at the fault laws, where the old interval covers .685 to .853, and .952 to .971 at the ordinary ones. X352 is taken in. In cleverly-tmle PR 1399.
- 2027-01-01: the summary repair dd7a5cf3 is reviewed: clear. X395 and X412 are taken in. Merged as cleverly-tmle PR 1399 (`f53face3`), all CI jobs green. Left for X413: the reading of silent fits at the screen's thin laws.
