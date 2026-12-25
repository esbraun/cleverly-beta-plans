---
priority: S2
title: [Decide whether the learned rule's value needs a label for unsettled fold rules](scope.md)
status: waiting for independent review
owner: thread "Correct learned rule's own interval [X332]"
next: the independent challenge of plan rev 4 (`plan.md` at the commit that set this status), its check, then the code; the owner's answer on the label (plan section 2b)
---

## Log

- 2026-12-25: X332 opened.
- 2026-12-25: claimed for the plan and the plan review. The change is statistical: early challenge trial, row 4 of 5.
- 2026-12-25: triage: real, S2. The miss is variance, not bias: the reported variance leaves out the covariance between folds.
- 2026-12-25: [plan](plan.md) rev 1: estimate that covariance from fits without each pair of folds and add it. Coverage at laws with no or small effects goes from .83-.90 to .93-.94. The label is section 2b alone. X335 opened for learned regimens.
- 2026-12-25: [plan review](plan-review.md) of rev 1: 1 blocker, 8 majors, 7 smaller. The repair holds. Plan rev 2 answers all; new pilot of the shipped term with 40,000 to 64,000 draws at the three deciding laws.
- 2026-12-25: agreed with X331's threads that X332 merges first and X331's study waits for it.
- 2026-12-25: [repeat review](plan-review-rev2.md) of rev 2: no blocker, 3 majors, 5 smaller, all in how other parts of the package read the new SE (frozen rules without folds, the subset refutation, `contrast()` at SE 0). Plan rev 3 answers all.
- 2026-12-25: [read of rev 3's fixes](plan-review-rev3.md): 1 major, 3 minors, 1 nit. Plan rev 4 answers all; the plan has passed its own review.
- 2026-12-25: X331's code is ready on cleverly-tmle branch `claude/project-thread-bfil0o` and waits for this row to merge. Its field on `ParameterEstimate` is `regret`. Its inventory of construction sites is `test_every_construction_site_carries_the_allowance_or_says_why_not` in `tests/unit/test_optimal_rule_regret.py` (lists `WAIVED` and `CARRIED`): reuse it here. Tell X331's owner when X332 is on main, so that its study can start.
