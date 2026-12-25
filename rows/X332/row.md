---
priority: S2
title: [Decide whether the learned rule's value needs a label for unsettled fold rules](scope.md)
status: plan rev 1, in its own review
owner: thread "Correct learned rule's own interval [X332]"
next: the plan review, then the independent challenge
---

## Log

- 2026-12-25: X332 opened.
- 2026-12-25: claimed for the plan and the plan review. The change is statistical: early challenge trial, row 4 of 5.
- 2026-12-25: triage: real, S2. The miss is variance, not bias: the reported variance leaves out the covariance between folds.
- 2026-12-25: [plan](plan.md) rev 1: estimate that covariance from fits without each pair of folds and add it. Coverage at laws with no or small effects goes from .83-.90 to .93-.94. The label is section 2b alone. X335 opened for learned regimens.
