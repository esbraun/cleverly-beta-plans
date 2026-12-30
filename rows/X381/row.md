---
priority: S1
title: [A score in extreme units gets a wrong calibration slope and interval](scope.md)
status: waiting for owner decision
owner: local builds (plan)
next: decide the log calibration contract before another trial
---

## Log

- 2026-12-29: X381 opened, found by the thread of X343. The [scope](scope.md) has the reproduction. Severity not set yet.
- 2026-12-29: Severity S1 by the audit's rule: a wrong estimate and interval that read `supported`, with no warning. The slope at 1e-10 is .0002 (SE .0003) and should be .108, with status and label `supported` for all three estimates. The input is rare, so it goes behind the other S1 rows. Statistical.
- 2026-12-30: claimed for the plan.
- 2026-12-30: [Stopped before a plan](findings.md). The shared log fit moves calibration with the unit. A separate solve loses all seven supported intervals on an ordinary draw. S1 stands.
