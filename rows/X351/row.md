---
priority: S2
title: [One-step targeting of a projection depends on the units of its basis](scope.md)
status: both reviews closed at `27df5d369244`; branch `claude/project-thread-w2yxc7`
owner: thread "Build coding-free one-step estimates fix"
next: the PR, after cleverly-tmle 1344
---

## Log

- 2026-12-28: X351 opened.
- 2026-12-28: claimed.
- 2026-12-28: triage at cleverly-tmle `581e1a3a`: real, S2 (a wrong number that reads `experimental`). An age-like modifier under the default scheme gives an interval that covers 0 of 160 times, with a convergence warning. Statistical. It also reaches `step_bound=`, the declared stopping rules and `LTMLE(msm=)` ([plan.md](plan.md)).
- 2026-12-28: plan rev 1. X356 opened for `DRTMLE`.
- 2026-12-28: plan review: 7 majors, no blocker ([plan-review.md](plan-review.md)). All adopted in rev 2. The fault also reaches `CTMLE` projections.
- 2026-12-28: repeat review of rev 2: 1 blocker, 3 minors, 2 nits ([plan-review-r2.md](plan-review-r2.md)). All adopted in rev 3. The log-ratio stopping rule moves to X333 as its R6.
- 2026-12-28: check of rev 3: the blocker is closed, 3 minors adopted. The plan's own review is closed.
- 2026-12-28: independent challenge of plan rev 3 ([report](independent-plan-review.md)) and [its check](independent-plan-review-check.md): 0 blockers, 3 majors, 6 minors, by the check's severity. Majors, all found by the challenge: the default test still reads the coding at a loose `tol` (B1), `target_weights=True` left out of the theory (B2), the hazard rule reads another curve than the reported one (M1). A repeat on their fixes is due.
- 2026-12-28: plan rev 4 answers the challenge: 3 majors and 6 minors adopted. New here: a floor in the default test, because the tried test cannot be met when a row of tiny weight carries a feature alone.
- 2026-12-28: [repeat of the independent plan review](independent-plan-review-repeat.md) on rev 4, [checked](independent-plan-review-repeat-check.md): 0 blockers, 1 major, 2 minors, no hold. Two changes, both run in the check: sum the score in the whitened basis and drop the floor; a ridge that a recoding carries along. No further plan review if both are taken as written.
- 2026-12-28: repeat of the challenge checked: 1 major, 2 minors. Rev 5 takes both of its changes as written, and `evidence/ridge_real.py` confirms the second with the design's own matrix. The plan is final.
- 2026-12-28: claimed for implementation. It is built on X333's branch (cleverly-tmle PR 1344), whose R6 and rank helper it uses.
- 2026-12-28: built and pushed at `52d55c52100a`, on top of X333's `56342e9b77fa`. The review diff is between those two commits. The implementation review and the independent review are due.
- 2026-12-28: [independent review](independent-review.md) of the finished change, [checked](independent-review-check.md): 0 blockers, 1 major, 5 minors, by the check's severity. Major, found by the review of the finished change: under a declared rule, a shifted feature can hide an unsolved hazard equation. A tested patch closes it and two minors. The hold stays until the patch is taken.
- 2026-12-28: the patch is on the branch unchanged. The [implementation review and its repeat](implementation-review.md) found 3 majors, 2 in tests and 1 in a diagnostic that the patch recorded wrongly. All are fixed at `d8f23eef187a`, which changes `iterative.py` after the patch, so the hold stays for a short repeat.
- 2026-12-28: short repeat of what differs from the patch (`git diff 09eeead5 27df5d36 -- src`): clean, and the hold is deleted. In the weighted form each row loads at most one column, so the new weights divide each score equation by a constant and leave its root as it is. The recorded errors come from the columns of the user. Read by hand, with no new fit.
