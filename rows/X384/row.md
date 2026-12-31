---
priority: S2
title: [The median over repeated splits leaves out the hidden variance of a policy contrast](scope.md)
status: being built from plan rev 2 on the branch of X352, X396 and X384 together; statistical
owner: local builds (build), cleverly-tmle branch codex/x396
next: the build report, then its independent review
---

## Log

- 2026-12-29: X384 opened.
- 2026-12-30: ranked S1. Two repeated fits read `supported` and cover too little: `paf` (.878), which X352 repairs, and two policies in `AdaptiveIPTW` (.862), which nothing repairs yet. For the latter one split has the fault too, so it has a row of its own, X396.
- 2026-12-31: X334 is on main (`83bee4ba`). Claimed for the plan, together with X396.
- 2026-12-31: goes on at ordinary priority, its plan included ([cautions](../../guide/cautions.md)): X413 marks the fit, and this row adds the missing variance.
- 2026-12-31: the build starts from the reviewed branch of X352 (`aa07f609`), whose library code is final.
