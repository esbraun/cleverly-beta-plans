---
order: 220
priority: S1
title: [Protect in-sample ATE inference with many covariates](scope.md)
status: S1 EFA-054 fix confirmed; [plan](plan.md) rev 1 in review
owner: Claude project thread "X237"
next: Plan review 1, then remediation.
---

## Log

- 2026-12-22: claimed by the Claude project thread "X237"; plan phase.
- 2026-12-22: confirmed on cleverly-tmle 4940e26b, 1,000 fresh draws a cell ([pilot](pilot/pilot1.txt)). A binary outcome with 500 rows and 125 covariates covers .858 (SE/SD .745), all supported. The audited unbounded continuous fit is now experimental for its undeclared bounds (X185), but its reason does not name the width.
- 2026-12-22: plan rev 1 written after four pilots. The ratio of fitted columns to effective rows governs the loss.
