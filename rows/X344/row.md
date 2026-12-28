---
priority: S3
title: [Count the columns of hazard and dose models, so the global calibration tests and the dose bound can cap them](scope.md)
status: repeat of the independent review checked at cleverly-tmle `848d8ce6` (merge base `6c3037ae`, branch `claude/project-thread-57b0wa`); one tested patch to apply
owner: X344 implementation thread
next: apply [repeat-fix.patch](evidence-review/repeat-fix.patch) unchanged and push, have the hold deleted ([check](independent-review-repeat-check.md)), then pin the new commit in [study-brief.md](study-brief.md) and run it (three cloud shards, about 45 core-hours), then the final caps, the pages and the PR ([progress.md](progress.md))
hold: no launch and no merge until the patch of the [repeat check](independent-review-repeat-check.md) is pushed unchanged and the checking session has compared it
---

## Log

- 2026-12-25: X344 opened.
- 2026-12-27: claimed for triage, the plan and the plan review.
- 2026-12-28: plan rev 1 landed for review.
- 2026-12-28: plan review: 1 blocker, 3 majors, 5 minors, 1 nit, all adopted in rev 2. The blocker: the default library mostly fits the narrower model, so the size cells did not run the width they were cited for.
- 2026-12-28: repeat review of rev 2: implement, 5 minors, all adopted in rev 3. The plan waits for its independent challenge.
- 2026-12-28: [independent challenge](independent-plan-review.md) of rev 3 and its [check](independent-plan-review-check.md): 0 blockers, 1 major, 9 minors, all found by the challenge of the plan. The major: the plan counts the columns of a dose density, but the dose bound is only given for a classifier over the dose levels, so covered fits would lose their label. The caps, cells and gates stand. No hold.
- 2026-12-28: plan rev 4 adopts all 10 checked findings of the challenge and its extra one. A short repeat of the challenge is due.
- 2026-12-28: [repeat](independent-plan-review-repeat.md) on rev 4 and its [check](independent-plan-review-repeat-check.md): 0 blockers, 0 majors, 3 minors (the classifier-ratio route, the settings of test 3, two readings of a control).
- 2026-12-28: plan rev 5 is final. It writes in the three minors of the repeat. The plan phase is done and the row is free for its implementation.
- 2026-12-28: claimed for the implementation.
- 2026-12-28: steps 1 to 4 built and pushed (`e75d2025`); both reviews started.
- 2026-12-28: [implementation review](implementation-review.md) (0 blockers, 1 major, 2 minors, 2 nits) and [study design review](design-review.md) (0 blockers, 4 should-fix, 3 nits). All fixed at `78f40089`.
- 2026-12-28: [repeat](reviews-repeat.md) of both reviews: 1 blocker (lost fits of ungated readings were not accounted), 1 should-fix, 1 nit. Fixed, and clean at `fcc4c4cb`. The [study brief](study-brief.md) is written. Asked for the independent review of the finished change, with the hold.
- 2026-12-28: [independent review](independent-review.md) of the finished change and its [check](independent-review-check.md): 0 blockers, 1 major, 4 minors, all found by the review of the finished change. The major: products of a dose without main terms are counted too low, so a fit past the cap keeps its label (its limits still cover). The hold stays for a short repeat of that fix.
- 2026-12-28: findings of the [independent review check](independent-review-check.md) fixed at `848d8ce6`, with the answers in that file. Asked for the short repeat. The hold stays.
- 2026-12-28: [repeat](independent-review-repeat.md) of the independent review at `848d8ce6` and its [check](independent-review-repeat-check.md): 0 blockers, 1 major, 4 minors, all found by the repeat. The major: a nonlinear step after products or a spline makes the count too low. The special cases give way to one rule that refuses to count such models. No further repeat if the patch is taken unchanged.
- 2026-12-28: `repeat-fix.patch` applied unchanged as cleverly-tmle `009bf1f9` and pinned in the [study brief](study-brief.md).
