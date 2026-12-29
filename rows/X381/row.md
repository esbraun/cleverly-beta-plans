---
priority: S1
title: [A score in extreme units gets a wrong calibration slope and interval](scope.md)
status: free
owner: none
next: plan. The S1 rows with likely inputs go first
---

## Log

- 2026-12-29: X381 opened, found by the thread of X343. The [scope](scope.md) has the reproduction. Severity not set yet.
- 2026-12-29: Severity S1 by the audit's rule: a wrong estimate and interval that read `supported`, with no warning. The slope at 1e-10 is .0002 (SE .0003) and should be .108, with status and label `supported` for all three estimates. The input is rare, so it goes behind the other S1 rows. Statistical.
