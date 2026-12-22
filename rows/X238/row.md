---
order: 221
priority: S1
title: [Protect population ATE inference when few sites respond](scope.md)
status: S1 EFA-055 plan rev 2 in review 2
owner: Claude thread "Fix ATE inference with few responding sites"
next: Second review of [plan rev 2](plan.md).
---

## Log

- 2026-12-22 Claimed after checking row files, branches and open PRs in both repos.
- 2026-12-22 Confirmed on cleverly-tmle 4940e26b: 88.5% coverage in 1,000 fresh draws, all supported. Equal sizes and T12 fail too. Plan rev 1 written.
- 2026-12-22 [Plan review 1](plan-review.md): 2 blockers, 9 majors, 5 minors. All adopted in rev 2. Whether large clusters should read experimental is an open question to Eric. Work assumes no, and the library PR waits for the answer.
