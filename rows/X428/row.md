---
priority: S1
title: [Allow for hidden outcomes in the clustered PAR and PAF](scope.md)
status: repaired and joined with X426, waiting for the last reading; statistical
owner: local builds (build)
next: last reading of branch codex/x428 at 5e7669c0, then the [study](runner-brief-x428.md) on Google
---

## Log

- 2027-01-01: X428 opened by the second reading of X424's plan.
- 2027-01-01: [Plan rev 1](plan.md) ([report](plan-report.md)): count the responding clusters, use the targeted predictions of X424 rev 3, and credit by cluster. Covers 97 to 100 of 100 in its screens (main 28 to 56). Withholding first was tried and dropped: it also hid ordinary fits.
- 2027-01-01: [independent plan review](independent-plan-review.md): 0 blockers, 1 major, 4 minors. The rule is right, but the PAF covers .920 in `extrap` with 5 folds, under the line of its own study. A tested change covers .995.
- 2027-01-01: [Plan rev 2](plan.md) ([report](amendment-report.md)) is cleared, 0 blockers, 0 majors, 2 minors. In the study, the cell with mixed responders gates only the fits that the rule changes, and reports the whole.
- 2027-01-02: [Built](build-report.md), branch codex/x428 at 325a6ae3. A tilt of zero had lost part of the PAR variance for clustered fits; the build repairs that too.
- 2027-01-02: [independent build review](independent-build-review.md): 1 major with a tested repair, 2 minors. When nobody in a group responds, the PAR needs the sampling noise on top of the move, as the PAF has: on one law it covers 268 of 300 as built and 288 repaired.
- 2027-01-02: [Repaired](repair-report.md) and [joined](join-report.md) with X426 at 5e7669c0. The PAR of an empty group pays the noise of its sample too; cells 15 and 16 are in.
