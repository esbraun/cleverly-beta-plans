---
priority: S2
title: [Say how far the optimal rule's value interval can be trusted as covariates grow](scope.md)
status: plan ready (rev 6), no open finding
owner: thread "Correct optimal-rule value support label [X331]"
next: implementation, on a main that holds X329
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
