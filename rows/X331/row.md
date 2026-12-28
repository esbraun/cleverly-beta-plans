---
priority: S2
title: [Say how far the optimal rule's value interval can be trusted as covariates grow](scope.md)
status: merged
owner: thread "Build optimal-rule interval fix [X331]"
next: none
---

## Log

- 2026-12-24: X331 opened.
- 2026-12-25: claimed for triage, the plan and the plan review. The change is statistical: early challenge trial, row 3 of 5.
- 2026-12-25: triage: real, S2. A `supported` 95% interval covers .85 at n = 2,000 with 20 covariates ([evidence](evidence/regret.csv)). The learned rules' own value covers .94.
- 2026-12-25: [plan](plan.md) rev 1: extend the interval by its estimated regret, and limit the label by that estimate. X328's cap is not reused.
- 2026-12-25: [plan review](plan-review.md): 1 blocker, 6 majors, 8 smaller, all adopted in plan rev 2. The label now also reads the share of rows on which the fold rules are unsettled, because the extension alone leaves small effects at .90 to .92.
- 2026-12-25: [repeat plan review](plan-review-rev2.md): 4 majors, 7 smaller, no blocker, all adopted in plan rev 3. New law found: with a very small effect a fit that keeps the label covers .86. The stop rule changed again after numbers were seen, and says so.
- 2026-12-25: [check of rev 3](plan-review-rev3.md): 2 majors, 4 smaller; plan rev 4 answers them and a closing check found five text errors, corrected. Independent challenge of the plan asked for at 4793afe8d.
- 2026-12-25: Independent challenge of plan rev 4 and its check landed ([check](independent-plan-review-check.md)). No blocker. Two majors, both about the label, to close before any code: its conditions select intervals that miss (1), and no gate would show it (10). The extension stands. Owner's decision needed: keep the label with corrected limits, or `experimental` at every fit that gets the extension.
- 2026-12-25: plan rev 5 answers all eleven checked findings (plan section 10). It is written on the check's recommendation, `experimental` at every fit of the optimal value, in-sample included. Only section 2b changes under another answer. X334 opened for MOVER limits of nearly equal means.
- 2026-12-25: owner's decision: the optimal rule's value always reads `experimental`, in-sample fits included. This closes the challenge's two majors. Plan rev 6 records it.
- 2026-12-25: implementation started from plan rev 6 (sections 2b, 3, 4, 6).
- 2026-12-25: order agreed with X332: X332 merges first. It adds a variance term to this value too, so this row's study is not declared or launched before X332 is on main, and the study's pass chances (the .98 ceiling included) are computed again with the new standard error. The user text on small effects (plan section 7) and the printed reason are written from those numbers.
- 2026-12-25: code, tests and docs of sections 2b, 3, 4, 6 and 7 pushed to cleverly-tmle, branch `claude/project-thread-bfil0o`. Deviations from the plan are in [progress.md](progress.md).
- 2026-12-25: [implementation review](implementation-review.md): 0 blockers, 2 majors, 10 minors, all answered. The independent review of commit `2a11b1fc` is asked for.
- 2026-12-25: Independent review of the change `102bf605...9b09bc6b` and its check landed ([check](independent-review-check.md)). No blocker. One major to fix before the merge: a retarget to the optimal-rule contrast alone reads `supported`. No repeat is needed.
- 2026-12-25: independent review answered at cleverly-tmle `eb9eb8a0`. The checked fix for all nine findings was applied to the branch. Its eight new test cases fail on the older source and pass now, with 14,119 tests of the affected files. Two parts can wait, as the check allows: a shared regret that does not cancel, and the reading of the committed rows in the diagnostic.
- 2026-12-25: merged cleverly-tmle main `1cc77dba` (X313, X319, X326 and X330's registry split) into the branch, head `0fd0349e`. The registry dump is the same before and after the split. 19,332 tests of the affected files pass. Still waits for X332.
- 2026-12-28: X332 is on main and merged into the branch. No row of either rule is left in the support registry, and one source scan covers both additions to an estimate.
- 2026-12-28: study declared at cleverly-tmle 7245d8dd with X332's standard error ([plan](plan.md) section 5a). A pilot of 29,500 package fits: the six gated settings cover .958 to .970, the controls .885 and .889, and all pass together with a chance of .999. The primary moved to 2 covariates.
- 2026-12-28: [design review](design-review.md): 0 blockers, 4 should-fix, 7 nits, answered; the repeat review found one text nit, fixed. Next is the run.
- 2026-12-28: study run at 7245d8dd in three shards, 98,000 fits, none failed. The primary and all 8 cells with a verdict pass: coverage .957 to .971, .840 to .949 without the allowance, controls .889 and .893. Reported without a gate: .911 to .976 at small effects and .206 to .552 with a model whose terms BIC picks.
- 2026-12-28: study registered, and its claims [reviewed](claims-review.md): 0 blockers, 5 should-fix, 5 nits. cleverly-tmle PR 1358 opened.
- 2026-12-28: PR 1358 merged into cleverly-tmle main as `7c945f6e`, with X355, X362 and X344 checked against it first. Row done.
