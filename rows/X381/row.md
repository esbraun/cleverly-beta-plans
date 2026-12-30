---
priority: S1
title: [A score in extreme units gets a wrong calibration slope and interval](scope.md)
status: plan being written, second attempt
owner: local builds (plan)
next: the plan by the [decision](decision.md) on what the repair must deliver, then its independent review
---

## Log

- 2026-12-29: X381 opened, found by the thread of X343. The [scope](scope.md) has the reproduction. Severity not set yet.
- 2026-12-29: Severity S1 by the audit's rule: a wrong estimate and interval that read `supported`, with no warning. The slope at 1e-10 is .0002 (SE .0003) and should be .108, with status and label `supported` for all three estimates. The input is rare, so it goes behind the other S1 rows. Statistical.
- 2026-12-30: claimed for the plan.
- 2026-12-30: [Stopped before a plan](findings.md). The shared log fit moves calibration with the unit. A separate solve loses all seven supported intervals on an ordinary draw. S1 stands.
- 2026-12-30: [Decision](decision.md), by the session that runs the local builds and open to the owner: one shared fit stays, equal results are asked on the difference scale only, and the score is centred as well as scaled. [X388](../X388/scope.md) opened for the working models.
