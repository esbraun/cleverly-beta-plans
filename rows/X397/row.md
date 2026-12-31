---
priority: S3
title: [A fold-targeted working model loses its interval when a fold has no weight](scope.md)
status: docs; the rule is parked, no interval changes
owner: X402 plan thread (one docs PR for both)
next: write the four texts in [scope.md](scope.md#what-is-left), then a docs review
---

## Log

- 2026-12-30: X397 opened. X366's plan rev 2 held a repair, and its second review found that repair unsafe.
- 2026-12-30: claimed for the plan phase.
- 2026-12-30: plan rev 1. `main` has the fault without a weightless fold too: 164 of 200 at one row per arm in 20 folds. The plan repairs the scale of the lost share first, then gives the weightless fold's interval back. Opened X402 for the average effect.
- 2026-12-30: [independent review](independent-plan-review.md) of rev 1: stop, 1 blocker and 7 majors, all found by the challenge and all [confirmed](independent-plan-review-check.md). The rule is parked: it withholds sound intervals, and the weightless fold's interval covers .83 in one small skewed case. The row is documentation only now.
- 2026-12-30: the four texts go into X402's docs PR.
- 2026-12-31: the four texts merged with cleverly-tmle PR 1378 (bb8265cc). No interval changes.
