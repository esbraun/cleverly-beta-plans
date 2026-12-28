---
priority: S3
title: [Stop point working-model floors from covering unequal weights and site-level terms](scope.md)
status: done; cleverly-tmle PR #1343 merged as `d0610cb4`
owner: thread "Correct few-cluster warnings on working models [X339]"
next: none
---

## Log

- 2026-12-25: X339 opened, found by the review of X54's S-l3 record. X319 closes most of it.
- 2026-12-27: claimed for the plan phase; X319 and X54's S-l3 PR are in cleverly-tmle main.
- 2026-12-27: [plan](plan.md) rev 1: the floor holds only for two arms, equal projection weights, terms that vary within clusters, and coefficients that enough clusters decide. Unequal weights cover .916 to .95 without a label; site terms cover about .95 since X319. Three arms and a dose also read the two-arm floor ([pilots](evidence/results.md)).
- 2026-12-27: [plan review](plan-review.md): 0 blockers, 5 majors, 9 smaller, all adopted in rev 2. A one-term model with three strata also read a four-term entry. Skewed covariates cover .81 to .92 without a label when few clusters decide them, so the share check takes `LTMLE`'s bound of .75.
- 2026-12-27: [repeat review](plan-review-2.md) of rev 2: no blocker or major, 4 minors and 2 nits, all in rev 3. Waiting for the independent challenge.
- 2026-12-28: the independent challenge found 2 majors and no blocker after its check. [Answers](independent-plan-review-answers.md): plan rev 4. The site-level check now reads both arms together and by singular values, since a site part that differs by arm, or is nearly collinear, passed it. These coefficients already read experimental, so the row moves the floor, status and reason, not the label. The challenge also found the missed recursive call for strata. The plan is final.
- 2026-12-28: claimed for the implementation phase.
- 2026-12-28: the [independent challenge](independent-plan-review.md) of rev 3 and its written [check](independent-plan-review-check.md) are in: 0 blockers, 2 majors, 9 minors. M3 was found by the challenge, and the check found E1, which rev 4 does not answer yet: the new status replaces the "few rows decide this coefficient" warning in the summary. It closes with three lines and a test in the implementation.
- 2026-12-28: implemented at `555522f0`, with E1 of the [check](independent-plan-review-check.md): the summary keeps the few-rows and the sparse-arm sentences beside the new status. Both reviews of the finished change started.
- 2026-12-28: [implementation review](implementation-review.md): no blocker or major, 4 minors and 2 nits, all fixed.
- 2026-12-28: the [independent review](independent-review.md) of the finished change and its [check](independent-review-check.md) are in: 0 blockers, 0 majors, 6 minors after the check, one of them already fixed on the branch by the row's own review. The review rated 2 blockers and 3 majors. Its site parts near 1e-10 move no estimate by more than 1.1e-11. Two repairs with tests are tried in `evidence-review/X339-finished-fix.patch`. No repeat is due. The hold is lifted.
- 2026-12-28: both repairs of the check (M1, the shifted copy, and m1, the .75 bound) taken as tried, with their tests, which fail without them, and the wording for B1 and B2 added to `inference.md`. M3 needs no change.
- 2026-12-28: cleverly-tmle PR #1343 merged as `d0610cb4`, every CI job green on its head. No study run. The next run of `few-cluster-point-estimands` records the new `package_kind` (`reruns-pending.md`). X338 can start on the same function.
