---
priority: S1
title: [Allow for hidden outcomes in ratios of two means with missing outcomes](scope.md)
status: pull request 1424 in CI; statistical
owner: local builds (build)
next: merge PR 1424 when its checks are green, then close
---

## Log

- 2027-01-01: X426 opened by the independent plan review of X424.
- 2027-01-01: [Plan rev 1](plan.md) ([report](plan-report-2.md)): with the targeted prediction of X424 rev 3 the screen passes, and means and differences are taken in. Priority stays S2, because the poor-overlap caution fires on all supported fits that miss.
- 2027-01-01: [independent plan review](independent-plan-review.md): 0 blockers, 3 majors, 4 minors. The slope floor makes ratios far too wide, ordinary fits with continuous covariates are widened, and the study needs cross-fitting and a line at .92. Priority stays S2.
- 2027-01-01: [Plan rev 2](plan.md) ([report](amendment-report.md)) has every finding in, and asks to decide the gate again. When the model for missing outcomes leaves out its interaction, the poor-overlap count fires in 0 of 100 thin fits: ate covers 10 with the gate and 85 without it. Widening everywhere costs ordinary fits about 8% at the median.
- 2027-01-01: Rev 2 is cleared. The gate goes: intervals widen wherever the formula applies, because the count stays silent when the model for missing outcomes is wrong (11 of 110 covered on main, 93 with the rule, count fired in 0 of 80). Ranked S1, from S2.
- 2027-01-02: [Built](build-report.md), branch codex/x426 at 6773ab0c, joined with cleverly-tmle PR 1414.
- 2027-01-02: [independent build review](independent-build-review.md): 1 blocker with a tested repair, 4 minors. When nobody in a group responded, means and differences need the sampling noise on top of the move: on one law `ate` covers 265 of 300 as built and 286 repaired. Opened X435 and a row on the t factor.
- 2027-01-02: [Repaired](build-report-2.md) at b97d6ed5 and joined with X399. An empty group now pays the noise of its sample on top of the move, and the study has cells 14 and 15.
- 2027-01-02: [reading of the repair](independent-repair-review.md): clear. Study handed over on b97d6ed5.
- 2027-01-02: The [study stopped](study-stop.md) on a check that was too strict, without a verdict. The check is repaired and every cell is drawn again.
- 2027-01-02: The repaired study driver (5c391905) is clear: a draw without an interval keeps its row and counts against the gate. 1,088 smoke draws give the old fields byte for byte. Everything is drawn again.
- 2027-01-02: [Study read](study-reading.md): every gate clears. The treated risk in `small12`, reported without a gate, covers 89.6%; the documentation says so, and [X441](../X441/scope.md) is opened for it.
- 2027-01-02: [Joined](join-report.md) with main, X385 and X399. No limit moved on 640 smoke draws of its laws, and X435 and the study rows are in.
- 2027-01-02: PR 1424 is open at 78013950 on main with X399 and X403, with the results pages corrected as the independent reading asked.
- 2027-01-02: Pull request 1424 is open. The [reading of its results pages](results-pages-reading.md) found two gaps in the scoring test and two wrong sentences; all are corrected.
