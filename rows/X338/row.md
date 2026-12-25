---
priority: S2
title: [Withhold working-model and blip coefficients whose cumulative bound clips](scope.md)
status: plan rev 1 in review, no library code
owner: thread "Fix unreliable working-model intervals [X338]"
next: the plan review of [plan.md](plan.md), then its fixes
---

## Log

- 2026-12-25: X338 opened, found by the review of X54's S-l3 record.
- 2026-12-25: triage: real, S2 ([scope](scope.md)). Not in the early challenge trial, whose fifth row is X337.
- 2026-12-25: [plan](plan.md) rev 1: each coefficient reads the plan means' truncation rule over the plans that it uses. Weighing plans by use was tried and rejected, because it kept intervals that cover .88.
