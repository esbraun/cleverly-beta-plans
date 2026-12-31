---
priority: S2
title: [Refuse duplicate parameter names in mediation, blip, exact-time and point fits](scope.md)
status: built (cleverly-tmle b7018c7a, branch codex/x400, PR 1381), [reviewed](independent-review.md) with no finding, waits for green CI
owner: independent review (merge)
next: merge PR 1381 on green CI, then close the row
---

## Log

- 2026-12-30: X400 opened, split from X394 by its independent plan review.
- 2026-12-30: X394 merged. Its plan rev 1, review and probes moved here; X400 no longer waits for anything.
- 2026-12-30: built ([plan](plan.md), [report](build-report.md)), PR 1381 opened. 38 fits and 37 replays match main bit for bit, no clustered interval moves, and no mutation survives.
- 2026-12-30: [independent review](independent-review.md) of the change: no finding, about 35,000 declarations agree with a separate list of names. Main merged into the branch (d9ee7904). Hold lifted.
