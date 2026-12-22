---
order: 221
priority: S1
title: [Protect population ATE inference when few sites respond](scope.md)
status: S1 EFA-055 library change and tests pushed, study declared and docs written, reviews in round 2
owner: Claude thread "Implement few-responding-sites limit"
next: Round 2 of both reviews, then the study run ([progress](progress.md)). Library PR waits for the 0.2.12 release PR.
---

## Log

- 2026-12-22 Claimed after checking row files, branches and open PRs in both repos.
- 2026-12-22 Confirmed on cleverly-tmle 4940e26b: 88.5% coverage in 1,000 fresh draws, all supported. Equal sizes and T12 fail too. Plan rev 1 written.
- 2026-12-22 [Plan review 1](plan-review.md): 2 blockers, 9 majors, 5 minors. All adopted in rev 2. Whether large clusters should read experimental is an open question to Eric. Work assumes no, and the library PR waits for the answer.
- 2026-12-22 [Plan review 2](plan-review-2.md): no blocker, 4 majors, 5 minors. All adopted in rev 3.
- 2026-12-22 [Plan review 3](plan-review-3.md): implement, 3 minors folded into rev 4. The plan phase is done.
- 2026-12-22 Library change and tests pushed on `claude/project-thread-kjbr9u`.
- 2026-12-22 Eric on the label question: "Keep supported, state the limit". The plan already builds that.
