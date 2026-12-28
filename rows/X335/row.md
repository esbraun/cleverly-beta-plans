---
priority: S1
title: Check the learned regimen's variance for the covariance between folds
status: claimed, plan in progress
owner: thread "Plan learned regimen interval fix [X335]"
next: plan review of rev 1, then the independent challenge. The code waits for [X332](../X332/row.md) on main
---

## Log

- 2026-12-25: X335 opened.
- 2026-12-27: triage at cleverly-tmle `0c2e4d0b`: real, S1. With no effects a `supported` 95% interval covers .87 ([scope.md](scope.md), Triage). Statistical. It follows X332.
- 2026-12-28: claimed for the plan and the plan review. The plan builds on X332's rule while its study runs.
- 2026-12-28: [plan](plan.md) rev 1. X332's term carries over, exactly, at any number of nodes. Pilots: no effect .878 to .947 at two nodes and .877 to .948 at three; a rule with one coefficient per arm .888 to .915. The label is `experimental` at every fit: the coordinator's choice, not the owner's, open to change until the code merges.
