---
priority: S1
title: [Allow for hidden outcomes in the clustered PAR and PAF](scope.md)
status: join read and clear, results pages in correction; statistical
owner: local builds (build)
next: correct the [results pages](results-pages-reading.md), then the pull request after PR 1424
---

## Log

- 2027-01-01: X428 opened by the second reading of X424's plan.
- 2027-01-01: [Plan rev 1](plan.md) ([report](plan-report.md)): count the responding clusters, use the targeted predictions of X424 rev 3, and credit by cluster. Covers 97 to 100 of 100 in its screens (main 28 to 56). Withholding first was tried and dropped: it also hid ordinary fits.
- 2027-01-01: [independent plan review](independent-plan-review.md): 0 blockers, 1 major, 4 minors. The rule is right, but the PAF covers .920 in `extrap` with 5 folds, under the line of its own study. A tested change covers .995.
- 2027-01-01: [Plan rev 2](plan.md) ([report](amendment-report.md)) is cleared, 0 blockers, 0 majors, 2 minors. In the study, the cell with mixed responders gates only the fits that the rule changes, and reports the whole.
- 2027-01-02: [Built](build-report.md), branch codex/x428 at 325a6ae3. A tilt of zero had lost part of the PAR variance for clustered fits; the build repairs that too.
- 2027-01-02: [independent build review](independent-build-review.md): 1 major with a tested repair, 2 minors. When nobody in a group responds, the PAR needs the sampling noise on top of the move, as the PAF has: on one law it covers 268 of 300 as built and 288 repaired.
- 2027-01-02: [Repaired](repair-report.md) and [joined](join-report.md) with X426 at 5e7669c0. The PAR of an empty group pays the noise of its sample too; cells 15 and 16 are in.
- 2027-01-02: [Reading of the repair and the join](independent-join-review.md): clear. Before the study, cell 15 goes to 12,000 fits and the control in cell 13 reads only fits without a responder.
- 2027-01-02: Design and driver are read and clear at 38ab556d: 35 verdict rows, and a draw without an interval counts against its gate. The brief has the final counts.
- 2027-01-02: [Study read](study-reading.md): all 31 deciding checks clear, no interval missing. Coverage stays low (68%) when a small group shows both outcomes and its rows share treatment and response; the documentation must say so.
- 2027-01-02: [Joined](join-main-report.md) with X426 and main: 18,080 smoke limits equal before and after over 33 cells, and all 35 verdicts come out again.
- 2027-01-02: The join at d820b84b is read and clear. Every published number agrees with the 152,000 rows. The [reading](results-pages-reading.md) asks for a stronger scoring test and fuller wording.
