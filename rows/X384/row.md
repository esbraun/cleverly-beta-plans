---
priority: S2
title: [The median over repeated splits leaves out the hidden variance of a policy contrast](scope.md)
status: built, X396 and X384 together; waiting for independent review; statistical
owner: local builds (build), cleverly-tmle branch codex/x396
next: independent review of the build and of the screen, then take in X352 and run the screen
---

## Log

- 2026-12-29: X384 opened.
- 2026-12-30: ranked S1. Two repeated fits read `supported` and cover too little: `paf` (.878), which X352 repairs, and two policies in `AdaptiveIPTW` (.862), which nothing repairs yet. For the latter one split has the fault too, so it has a row of its own, X396.
- 2026-12-31: X334 is on main (`83bee4ba`). Claimed for the plan, together with X396.
- 2026-12-31: goes on at ordinary priority, its plan included ([cautions](../../guide/cautions.md)): X413 marks the fit, and this row adds the missing variance.
- 2026-12-31: the build starts from the reviewed branch of X352 (`aa07f609`), whose library code is final.
- 2027-01-01: built on `codex/x396` at `b825d47a` ([report](../X396/build-report.md)). 15 of 15 planted faults are caught; 220 of 228 compared records are unchanged, and the other eight moved as explained. 16 registered cells move. The example in section 4E of the plan had a wrong number (.00493, not .00580).
