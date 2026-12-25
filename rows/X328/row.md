---
priority: S2
title: [Decide whether registry rows need a cap on covariates squared over n](scope.md)
status: implementation done and reviewed; cleverly-tmle PR 1326 open at `4e8f3363`
owner: thread "Build covariates squared cap [X328]"
next: merge once CI is green, then close the row
---

## Log

- 2026-12-24: X328 opened.
- 2026-12-24: claimed for triage, the plan and the plan review.
- 2026-12-24: triage: real, S2. Licensed optimal-rule limits and cross-fitted tilt intervals cover too little at ordinary sizes ([evidence](evidence/drift.csv)). The change is statistical: early challenge trial, row 1 of 5.
- 2026-12-24: [X331](../X331/scope.md) opened for the support label of the optimal rule's value.
- 2026-12-24: plan rev 1.
- 2026-12-25: [plan review](plan-review.md): 0 blockers, 2 majors, 9 smaller, all adopted in plan rev 2. Larger probes confirm the under-coverage.
- 2026-12-25: [repeat plan review](plan-review.md): accept, 0 majors, 5 wording fixes, all adopted in plan rev 3 (`a82262db1`). The plan waits for its independent challenge.
- 2026-12-25: early challenge done: [independent plan review](independent-plan-review.md), [checked](independent-plan-review-check.md): no blocker, one major. The stopping rule could not be read from the evidence; the missing probes now exist and no stop fires. Text and test changes follow in the plan; no cap or row moves.
- 2026-12-25: [independent plan review](independent-plan-review.md), [checked](independent-plan-review-check.md): 0 blockers, 1 major (the stopping rule could not be read from the evidence), 6 minor. Plan rev 4 takes all eight changes and adds fits at weak overlap. No cap, row or label moved, and no stop fires up to 100,000 rows.
- 2026-12-25: [repeat review](plan-review.md) of rev 4: accept, 0 majors, 9 wording fixes, all in plan rev 5. The major of the independent review is closed. Code waits for X326 Part B.
- 2026-12-25: claimed for the implementation phase; X326 Part B has merged.
- 2026-12-25: plan rev 6: the rows also cap the square of a model's columns over n, the axis that X326 Part B added. New fits at that cap up to 100,000 rows fire no stop. Awaits its repeat review.
- 2026-12-25: finished change pushed as `d17551ff`. Its implementation review and its independent review start together.
- 2026-12-25: [repeat plan review](plan-review.md) of rev 6: 0 blockers, 2 majors, 4 minors, all adopted in plan rev 7. No cap moved. [X344](../X344/scope.md) opened for a column count of hazard and dose models.
- 2026-12-25: [implementation review](implementation-review.md): 0 blockers, 2 majors, 6 minors, all fixed in `8978dd6f`. Major first found in the finished change: `fitted_columns` counted the intermediate variable in models that never read it. The other: three row sentences still covered any other learner.
- 2026-12-25: [repeat review of the fixes](implementation-review.md): accept, 4 minors, fixed in `39071355`, which has main with the split support registry merged in.
- 2026-12-25: Independent review of the change (`467d1647...8978dd6f`) and its check landed ([check](independent-review-check.md)). No blocker. One major, older than the change: the licence follows the learner object after the fit (2). Three sentences to correct before the merge (4, 6, 7). No repeat is needed.
- 2026-12-25: [independent review](independent-review.md) of the change, [checked](independent-review-check.md): 0 blockers, 1 confirmed major first found after the code (the license followed a learner changed after the fit; older than this change), 7 smaller. All fixed in `4e8f3363`. [X346](../X346/scope.md) opened for the other readers of the live learner.
- 2026-12-25: merged in cleverly-tmle PR 1326 (`7a92b8cf`), full CI green. The pull request also guards one more test against low runner memory. Row done.
