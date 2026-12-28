---
priority: S1
title: [Keep targeting's outcome floor from biasing intervals under wide bounds or rare outcomes](scope.md)
status: study registered, 106 of 108 gates pass; merge with X351 reviewed and checked, 0 blockers and 1 major with a tested patch; change at cleverly-tmle `claude/project-thread-mf2t03` `a40e3fc1`
owner: thread "Build wide-bounds interval fix [X337]"
next: take the [patch](evidence-review/merge/fix.patch), a short independent repeat that reads only it, then the docs review, full CI and the merge
hold: no merge until the patch of [the merge check](independent-review-merge-check.md) is on the branch and its short repeat is read
---

## Log

- 2026-12-25: X337 opened, found by the check of the X133 plan challenge.
- 2026-12-25: X337 plan 37a5b945b808 and X314 at 26a892ca2a3 share iterative.py and targeting.py. First ready lands first. The later change takes the merged solver and rechecks outcome floors, coupled stopping, carries and affected evidence.
- 2026-12-25: claimed for triage, the plan and the plan review. The change is statistical: early challenge trial, row 5 of 5.
- 2026-12-25: triage: real, S1. It also biases a binary outcome with risks under .0005 ([scope](scope.md)).
- 2026-12-25: [plan](plan.md) rev 1: a floor of mean / (√E log E), with E the effective events, and a likelihood check in the hazard walk. Rare-event hazard fits had the same bias. Two simpler rules failed on stability ([pilots](evidence/results.md)).
- 2026-12-25: [plan review](plan-review.md): amend, 1 blocker and 8 major, all adopted. Rev 2 sets the floor by arm, resolves it in the caller, caps it at each route's floor today, and compares the hazard walk's loss with the initial fit's.
- 2026-12-25: repeat review: 1 blocker, 1 major, 4 minor, all adopted in rev 3. A rule, stratum or early horizon inside a common arm needs its own floor, so a group is now the set of rows behind one reported mean.
- 2026-12-25: second repeat: 0 blockers, 3 major, 2 minor, all adopted in rev 4 (three missing groups; cells D and F).
- 2026-12-25: third repeat: 0 blockers, 1 major, 2 minor, all adopted in rev 5. The major (weights of a stochastic policy on the backward walk) takes the review's own tested fix and a test, so the row's reviews stop here and the independent review reads the whole plan.
- 2026-12-25: [independent challenge](independent-plan-review.md) of rev 5 and its [check](independent-plan-review-check.md): no blocker, 5 majors. Keep the plan, add the residual size to the floor, pilot a clip of the start only. No library code before the majors are closed.
- 2026-12-25: [independent challenge](independent-plan-review.md), [checked](independent-plan-review-check.md): 0 blockers, 5 majors. Rev 6 adds a residual term to the floor, clips point and node fits at the start only, gives the hazard ceiling the same rule, and replaces the shift bound of 5.2 by an exact test. Pilots over nodes, one-step and hazard walks agree.
- 2026-12-25: own review of rev 6: 0 blockers, 5 majors, 5 minors, all adopted in rev 7 with the review's tested fixes. No further plan review: the finished change is reviewed twice, and each major has a test, a gate or corrected text.
- 2026-12-25: repeat review of rev 7: 0 blockers, 3 majors, 3 minors, all adopted in rev 8 (the root check, the label rule, the calls that continue). X137 and X319 are merged; implementation starts.
- 2026-12-25: [implementation review](implementation-review.md): 4 blockers, 5 majors, all fixed. An estimate whose score has no solution now loses its interval on every route.
- 2026-12-25: [repeat review](implementation-review-r2.md): 2 blockers, 1 major, all fixed. A fold-specific fit now withholds an arm that one fold cannot solve, and a mean that averages a stratum without events reads experimental.
- 2026-12-25: [third round](implementation-review-r3.md): 1 blocker, fixed. A cost arm that is all zero had let the effect among the treated read supported.
- 2026-12-25: Independent review of the change (`36006ebb...6d0e6ed6`) and its check landed ([check](independent-review-check.md)). No blocker. The check found one major: the likelihood check refuses good steps in survival C-TMLE; settle its slack before the merge and before the study is declared. No repeat is needed.
- 2026-12-25: [independent review](independent-review.md) and its [check](independent-review-check.md): 0 blockers, 1 major. The hazard walk refused good steps in survival C-TMLE. Fixed at `dea6004e` with the checker's patch, as are 1, 2, 4, 5, 6, 8 and 9. Point 3 is older than the change and has its own row, X347. Point 7 is documented behavior. No repeat needed.
- 2026-12-28: the declared study is registered: 106 of 108 gates pass and all 23 controls fail as declared. The two red gates are one cell, the untreated risk by visit 1 of `hazard_fitted` (SE ratio .949, coverage .9275 on about 13 effective events), and the floor does not cause it. The few-events limit stays at 10, and the docs state that intervals just above it can be too narrow.
- 2026-12-28: the few-events label is set per estimate in longitudinal fits (`f48f605a`). No estimate or interval changes, so the study and the screen stay valid.
- 2026-12-28: [independent review of the label change](independent-review-label.md) (`e2168c34`) and its [check](independent-review-label-check.md) at `c4a21b71`: 0 blockers, 1 major, fixed there. The change may merge from this side. An optional [patch](evidence-review/label/fix.patch) corrects one docstring and adds two tests. The few-rows label of copies inside a contrast is [X363](../X363/scope.md).
- 2026-12-28: the probe of registered studies found that the likelihood check refused right steps in fits with `node_bounds=` (28 of 300 `survival-node-bounds` draws). Fixed at `d6dc58b6`, reviewed twice: all 300 converge and equal the library before the change. Only fits with `node_bounds=` can move.
- 2026-12-28: [independent review of `d6dc58b6`](independent-review-bounds.md) (bounded hazard nodes) and its [check](independent-review-bounds-check.md) at `3c04a6b5`: 0 blockers, 1 major (tests), 2 minors. No estimate or converged flag needs to move. Take [the patch](evidence-review/bounds-fix.patch) (text and tests); the commit may merge from this side.
- 2026-12-28: [independent review of the merge with X351](independent-review-merge.md) (`3267dcb4`) and its [check](independent-review-merge-check.md) at `a40e3fc1`: 0 blockers, 1 major, 2 minors, by the check's severity. Major, found by the review of the finished change and widened by the check: a factor's level without an indicator has no group, so the floor can bias its mean by more than a standard error. A tested [patch](evidence-review/merge/fix.patch) closes all three. It moves no compared registered number. It changes estimates and labels elsewhere, so a short repeat on the patch is due.
