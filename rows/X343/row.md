---
priority: S2
title: [Withhold working-model coefficients that a group of equal outcomes sets under a linear link](scope.md)
status: plan rev 1, in plan review
owner: thread "Plan working-model fix for all-zero rows [X343]"
next: the plan review of [plan.md](plan.md), then the independent challenge
---

## Log

- 2026-12-25: X343 opened, found by the thread of X327 and confirmed by X336. The [scope](scope.md) has the reproduction. Severity not set yet.
- 2026-12-27: Claimed for the plan phase. Severity S2: the interval misses by a wide margin (.57), and its label reads `experimental` (`sparse_arm_plugin`), not `supported`.
- 2026-12-27: [Plan](plan.md) rev 1: X327's two rules for every working-model and projection coefficient. The defect also reaches point, SDR, survival, hazard and blip fits, and yes/no outcomes. [X349](../X349/row.md) opened for averages that the older rule withholds although they cover.
