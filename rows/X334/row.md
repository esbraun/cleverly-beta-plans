---
priority: S1
title: [Repair the interval of a contrast between two strongly correlated means](scope.md)
status: plan rev 9 answers the checked challenge; its amendments wait for the repeat review
hold: no code, launch or merge until the repair of B3 is reviewed again (independent-plan-review-check.md)
owner: thread "Fix intervals of near-equal contrasts [X334]"
next: the repeat, which reads the amendments for B3, B1 and M4 only, then implementation
---

## Log

- 2026-12-25: X334 opened, found by the check of the X331 challenge.
- 2026-12-27: triage at cleverly-tmle `0c2e4d0b`: real, and worse than filed. S1: the interval can also be far too short on one side, and a `supported` 95% interval covers .86 ([scope.md](scope.md), Triage).
- 2026-12-27: claimed for the plan and the plan review.
- 2026-12-28: [plan](plan.md) rev 1: keep MOVER while the two means' correlation is at most .3, and above it read the skew-widened t of the contrast's own curve, a rule the library already has. Over 1,184 laws the lowest coverage goes from .823 to .945. The triage grid was corrected.
- 2026-12-28: plan review: 0 blockers, 4 majors, 6 minors ([review](plan-review.md)). It found that two policies that differ on few rows can leave the new interval far too short. Plan rev 2 marks those contrasts `experimental`, computes the choice live, and adds three study cells.
- 2026-12-28: second pass: 1 blocker, 3 minors ([review](plan-review-2.md)). The label of rev 2 missed the samples where one side of the deciding rows has no event. Plan rev 3 withholds the interval there, as the library does for a whole arm. The shown intervals then cover .937 or more at all 4,074 laws searched.
- 2026-12-28: third pass: 2 blockers, 1 major, 3 minors ([review](plan-review-3.md)). Withholding missed an empty side and took away sound intervals. Plan rev 4 adds the hidden variance instead, with the bound of the library's boundary-node supplement. Over 4,019 laws the lowest coverage is .929, from .216 without it.
- 2026-12-28: fourth pass: 1 blocker, 4 majors, 4 minors, 1 nit ([review](plan-review-4.md)). A few light events could hide a heavy part without any. Plan rev 5 reads the size of the policies' gap, bounds the hidden error itself, and forms the groups at every node. Over 9,172 laws 53 are under .93, from 1,830 with today's interval. At 41 of them the library's static contrast of the same rows is under .93 too.
- 2026-12-28: fifth pass: 1 blocker, 1 major, 3 minors, 1 nit ([review](plan-review-5.md)). Two parts of the deciding rows with unlike treatment chances still hid the variance. Plan rev 6 orders the rows by weight. It also takes a finding of X352: two policies with a low correlation fail today too, so MOVER stays only for means that share no row. Over 9,749 laws 90 are under .93, from 2,156 with today's interval.
- 2026-12-28: sixth pass: 1 blocker, 3 minors, 1 nit ([review](plan-review-6.md)). Two parts of the deciding rows with one treatment chance and unlike risks still hid the variance when the treatment model is constant. Plan rev 7 also orders the rows by the predicted outcome. Over 9,749 laws 27 are under .93, from 2,156 with today's interval.
- 2026-12-28: seventh pass: no blocker, no major, 3 minors, 1 nit ([review](plan-review-7.md)). Plan rev 8 closes them by text and tests. The plan at commit `3edd4ebb96d7598aec95187cb7f1eb19503eb912` waits for independent review.
- 2026-12-28: the [independent challenge](independent-plan-review.md) of plan rev 8 gave 3 blockers, 4 majors and 2 minors. Its [check](independent-plan-review-check.md) confirmed 1 blocker, 2 majors and 6 minors, all found by the challenge. Blocker: with several nodes a patient can sit in two groups whose weights cancel, and the added variance is then lost (coverage .733, against 1.000 today). A one-factor repair restored it. Majors: policies that coincide on the sample read `supported` with an interval near (0, 0), and the audit of registered studies can skip a cell whose interval changes. Hold set.
- 2026-12-28: plan rev 9 answers the check. A patient in two groups is credited only with what the curve holds, and the nodes add as standard errors: over 9,996 new laws with two stochastic policies one is under .93 (.929), and the new cell covers 1.000 against .682 without the repair. Policies that no row tells apart read `experimental`. 97 registered groups are listed for refits. The hold stays until the repeat is clean.
