---
priority: S1
title: [Allow for hidden outcomes in the clustered PAR and PAF](scope.md)
status: built on X426, waiting for independent review; statistical
owner: local builds (build)
next: independent review of branch codex/x428 at 325a6ae3, the join with the repaired X426, then its [study](runner-brief-x428.md) on Google
---

## Log

- 2027-01-01: X428 opened by the second reading of X424's plan.
- 2027-01-01: [Plan rev 1](plan.md) ([report](plan-report.md)): count the responding clusters, use the targeted predictions of X424 rev 3, and credit by cluster. Covers 97 to 100 of 100 in its screens (main 28 to 56). Withholding first was tried and dropped: it also hid ordinary fits.
- 2027-01-01: [independent plan review](independent-plan-review.md): 0 blockers, 1 major, 4 minors. The rule is right, but the PAF covers .920 in `extrap` with 5 folds, under the line of its own study. A tested change covers .995.
- 2027-01-01: [Plan rev 2](plan.md) ([report](amendment-report.md)) is cleared, 0 blockers, 0 majors, 2 minors. In the study, the cell with mixed responders gates only the fits that the rule changes, and reports the whole.
- 2027-01-02: [Built](build-report.md), branch codex/x428 at 325a6ae3. A tilt of zero had lost part of the PAR variance for clustered fits; the build repairs that too.
