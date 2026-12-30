---
priority: S2
title: [Refuse duplicate parameter names in mediation, blip, exact-time and point fits](scope.md)
status: built (cleverly-tmle b7018c7a, branch codex/x400, PR 1381), waits for the review of the change
owner: local builds (build)
next: independent review of the change, from the [build report](build-report.md) and the [plan](plan.md)
hold: no merge until the finished change is reviewed
---

## Log

- 2026-12-30: X400 opened, split from X394 by its independent plan review.
- 2026-12-30: X394 merged. Its plan rev 1, review and probes moved here; X400 no longer waits for anything.
- 2026-12-30: built ([plan](plan.md), [report](build-report.md)), PR 1381 opened. 38 fits and 37 replays match main bit for bit, no clustered interval moves, and no mutation survives.
