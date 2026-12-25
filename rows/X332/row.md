---
priority: S2
title: [Decide whether the learned rule's value needs a label for unsettled fold rules](scope.md)
status: plan rev 2, repeat review of the fixes
owner: thread "Correct learned rule's own interval [X332]"
next: the repeat review, then the independent challenge; the owner's answer on the label (plan section 2b)
---

## Log

- 2026-12-25: X332 opened.
- 2026-12-25: claimed for the plan and the plan review. The change is statistical: early challenge trial, row 4 of 5.
- 2026-12-25: triage: real, S2. The miss is variance, not bias: the reported variance leaves out the covariance between folds.
- 2026-12-25: [plan](plan.md) rev 1: estimate that covariance from fits without each pair of folds and add it. Coverage at laws with no or small effects goes from .83-.90 to .93-.94. The label is section 2b alone. X335 opened for learned regimens.
- 2026-12-25: [plan review](plan-review.md) of rev 1: 1 blocker, 8 majors, 7 smaller. The repair holds. Plan rev 2 answers all; new pilot of the shipped term with 40,000 to 64,000 draws at the three deciding laws.
- 2026-12-25: agreed with X331's threads that X332 merges first and X331's study waits for it.
