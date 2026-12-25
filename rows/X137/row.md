---
order: 118
title: Longitudinal history designs and pooled stacks at wide p (scaling review 2026-12-03)
status: priority (Eric 2026-12-03; rank in "Scaling at wide p"); plan `rows/X137/plan-remaining.md` rev 5, implementation in progress; not a statistical row; audit parts merged (#1026, #1097, #1130, #1140, #1143); handoff `rows/X137/progress.md`
owner: thread "Build faster wide longitudinal fits [X137]", claimed 2026-12-24
next: implementation in progress on cleverly-tmle branch `claude/project-thread-yxkfho` (plan section 7 order)
scaling: S4 | X137 Longitudinal history designs and pooled stacks | R+2 live history designs and per-(fold, regimen, node) rebuilds, sequential baselines, g-formula projections, pooled stacks, panel ingestion loop, Deep LTMLE padding | blocker on 16 GB for every longitudinal route
---

## Log

- 2026-12-24: X137 #1319 at 4951a706ff27 goes first on recorded-before.md. X314 at 26a892ca2a3 takes prior merges.
- 2026-12-24: 0.2.11 is tagged, so the pause of 12-10 is over. Claimed for the plan phase of the remaining parts.
- 2026-12-24: plan rev 1 of the remaining parts (`plan-remaining.md`). The row is not statistical (no estimator, variance, interval, label, decision rule or study changes), so it takes no early-challenge number. Measured on 0.2.12: histories and pooled stacks are done, the g-formula's memory was fixed by X166-F1; open are baseline time and guard, panel ingestion and hazard walk time.
- 2026-12-24: plan review 1 (`plan-remaining-review-1.md`): no blocker, 8 majors, all adopted in rev 2.
- 2026-12-24: plan review 2 (`plan-remaining-review-2.md`): no blocker, 4 majors, all adopted in rev 3.
- 2026-12-24: plan review 3 (`plan-remaining-review-3.md`): no blocker, 2 majors, all adopted in rev 4.
- 2026-12-24: plan review 4: no blocker or major; its 3 minors are fixed in rev 5. Plan phase done.
- 2026-12-24: implementation phase claimed; branch `claude/project-thread-yxkfho`.
- 2026-12-24: X137 #1319 4951a706ff27 precedes X316 (codex/x316-risks @ 42b6aabcc3b) on shared files. X316 takes the merge before its PR. No action for X137.
