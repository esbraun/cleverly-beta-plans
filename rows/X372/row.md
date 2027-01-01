---
title: Default test of the hazard walk reads the coding of a working model
status: merged, cleverly-tmle PR 1403 (99dbbbdf)
owner: local builds (plan and build)
next: none
---

## Log

- 2026-12-28: X372 opened.
- 2027-01-01: [plan](plan.md) rev 1 written; waiting for independent review. Its Google check (runner-brief-projection.md, 0.6 CPU-hours) starts after that review.
- 2027-01-01: [independent plan review](independent-plan-review.md): 0 blockers, 0 majors, 5 minors. Cleared to build. The Google check goes out on one machine.
- 2027-01-01: Google check passed: all 12 projected gates hold with 240 pairs. working-model-few-events stands, and no study reruns.
- 2027-01-01: [built](build-report.md).
- 2027-01-01: [independent build review](independent-review.md): 0 blockers, 0 majors, 1 minor (warning text), repaired by the reviewer in 4dcbdcbc. Repair runs of the builder: 0. No study reruns.
- 2027-01-01: independent reading of 4dcbdcbc clear (one optional point: a bound just above `tol` can print as equal to it). Merged as 99dbbbdf, PR 1403, CI green.
