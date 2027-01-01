---
priority: S2
title: [Give AdaptiveIPTW contrasts of two policies the hidden variance](scope.md)
status: reviewed and screened, X396 and X384 together; in its pull request; statistical
owner: cleverly-tmle branch claude/project-thread-iozf8w (review and merge)
next: merge cleverly-tmle PR 1399 on green checks, then close both rows
---

## Log

- 2026-12-30: X396 opened from the new ranking of [X384](../X384/scope.md). S1: a `supported` interval covers .86 at one plausible law.
- 2026-12-30: split. X334 marks these contrasts `experimental` before its merge, and this row keeps the added variance. Lower the priority once X334 has merged.
- 2026-12-31: X334 is on main (`83bee4ba`). Claimed for the plan, together with X384.
- 2026-12-31: X334 is on main (`83bee4ba`), so these contrasts read `experimental`. Priority lowered to S2, because no `supported` interval is wrong here any more.
- 2026-12-31: goes on at ordinary priority, its plan included ([cautions](../../guide/cautions.md)): X413 marks the fit, and this row adds the missing variance.
- 2026-12-31: [plan](plan.md) rev 1 for this row and X384: each policy's own residuals give the hidden variance of a contrast, and the median over splits takes complete variances. In 100 fits a case, coverage goes from .68 to .85 up to .98 to 1.00. Intervals get wider, 263 times in the worst fit. No return of `supported`.
- 2026-12-31: [independent review](independent-plan-review.md) of rev 1: 0 blockers, 2 majors, 4 minors. The rule and its price are right: a repeated fit gets the length that one split has today. The screen cannot see the added variance, and repeated estimates of two static arms change though the plan says not.
- 2026-12-31: [plan](plan.md) rev 2 takes all six findings. The screen has three fault laws with main's interval as the control that must fail, and static arms are in scope. The rule and its price are unchanged.
- 2026-12-31: [reading of the amendment](independent-plan-review-repeat.md): cleared. All six findings are closed. One new minor finding, fixed in the plan by the reviewer: predictions that are 0 up to solver residue decided the added variance.
- 2026-12-31: [reading](line-reading.md) of the line on predictions below 1e-8: right with a change. It also merges real risks (1e-9 and 9e-9) and jumps at 1e-8. Proposed: tie neighbours within max(1e-10, 1e-9 times the larger). `TMLE` on main meets the same case, on the wide side.
- 2026-12-31: [ruling](independent-plan-review-repeat.md): the plan takes the tie within max(1e-10, 1e-9 times the larger). No row for `TMLE` on main.
- 2026-12-31: the build starts from the reviewed branch of X352 (`aa07f609`), whose library code is final.
- 2027-01-01: built on `codex/x396` at `b825d47a` ([report](../X396/build-report.md)). 15 of 15 planted faults are caught; 220 of 228 compared records are unchanged, and the other eight moved as explained. 16 registered cells move. The example in section 4E of the plan had a wrong number (.00493, not .00580).
- 2027-01-01: [independent review](independent-review.md) of the build: 0 blockers, 0 majors, 4 minors. The rule is built as planned. Two minors closed by the reviewer in `a78ef735` (a test for the weights in the credit, one type), two are sentences for the commit after the screen. The screen's design is cleared. Its thin laws wait for the cautions of X413 and do not hold the merge.
- 2027-01-01: the [reading](fix-reading.md) of the reviewer's fix `a78ef735`: clear.
- 2027-01-01: the [screen](independent-review.md#reading-of-the-screen) clears every gate that can be read: .995 to 1.000 at the fault laws, where the old interval covers .685 to .853, and .952 to .971 at the ordinary ones. X352 is taken in. In cleverly-tmle PR 1399.
- 2027-01-01: the [reading](merge-reading.md) of the merge with X395: 1 major, `summary()` fails when one result has both skew notes. The numbers are right. The repair is being built.
- 2027-01-01: the summary crash with both skew notes is [repaired](notes-repair.md) on codex/x396-notes (dd7a5cf3); it also exists on main, with a static RR beside ATE, PAR or PAF. Waiting for independent review.
- 2027-01-01: the summary repair dd7a5cf3 is reviewed: clear. X395 and X412 are taken in. Merged as cleverly-tmle PR 1399 (`f53face3`), all CI jobs green. Left for X413: the reading of silent fits at the screen's thin laws.
