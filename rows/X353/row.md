---
priority: S1
title: [Bound the error that a node with few followers and no event can hide](scope.md)
status: waiting for independent review of plan rev 6, commit `78f36550` (short repeat: B1, B3, M1, E1 only)
owner: thread "Plan fix for event-free thin nodes [X353]"
next: the short repeat of the challenge, then the implementation (after X337)
---

## Log

- 2026-12-28: X353 opened.
- 2026-12-28: claimed for the plan phase.
- 2026-12-28: Triage: S1. A `supported` fit of a policy reaches one to three followers in an event-free cell, and its interval covers .56 to .87 there. The form that the scope proposes repairs only a part.
- 2026-12-28: [Plan](plan.md) rev 1. It bounds the hidden error, not the variance. [X357](../X357/scope.md) opened for the label of a policy that rests on few followers.
- 2026-12-28: [Plan review](plan-review.md): 1 blocker, 4 majors, all found by the plan review. The bound failed when a few followers carry most of the weight. The study could not see that. A path with nobody left was not named. The primary's gate was undefined. Two study cells lost too many fits.
- 2026-12-28: Plan rev 2 answers them: cuts by the policy's share, as in X334, a cell for a path with nobody left, and seven piloted study cells.
- 2026-12-28: [Repeat of the plan review](plan-review-2.md): 1 blocker, 4 majors. The cuts by share fail when the risk sits with the smaller share. Static plans have the same fault. Empty paths were counted by rows and not by followers. A few-cluster study was classified wrongly. The study could not see the first fault.
- 2026-12-28: Plan rev 3 answers them: cuts by the weight at the plan, for static plans too, and a study cell with the shares swapped.
- 2026-12-28: [Second repeat](plan-review-3.md): 0 blockers, 1 major. The order of the cuts used the bounded treatment chance. Plan rev 4 answers it.
- 2026-12-28: [Third repeat](plan-review-4.md): 0 blockers, 1 major, a rounding that merged the cuts beside a fitted chance of 0. Closed in plan rev 5 by the corrected rule and a test. The plan review is done; rev 5 (`af877fed`) waits for the independent challenge.
- 2026-12-28: [Independent challenge](independent-plan-review.md) of rev 5 and its [check](independent-plan-review-check.md): 0 blockers, 5 majors, 4 minors. The challenge of the plan found four of the majors: the cuts count rows where clusters count (B1), empty paths newly refuse the covariance matrix and leave the band (B3), no gated cell shows what static plans gain (M1), and a wrong order of the cuts passes every check (M2). The check found the fifth: a valid fit with weight-0 rows crashes (E1). No hold. A short repeat is due.
- 2026-12-28: Plan rev 6 (`78f36550`) answers the challenge: cuts by cluster total, the covariance and band refusal stated and tested, a gated static cell `static_late` with its pilot, a test against the order by inverse chance, and shipped cells kept where only weight-0 rows take a level. Waits for the short repeat.
- 2026-12-29: X347 landed first (`354385f6`), not after this row as section 8 of the plan assumes. This row's build therefore sets the new `mass` field on the cells that `_limit_cells` in `longitudinal/hazard.py` makes.
