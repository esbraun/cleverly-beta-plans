---
priority: S2
title: [Withhold plan contrasts that miss although the bound clips under 5%](scope.md)
status: the [run](evidence/run/README.md) passes all 84 gates and is registered; the reviews are clean; cleverly-tmle PR 1329 waits for CI at `dd90e3d4`
owner: thread "Build clipping rule for plan contrasts [X340]"
next: merge PR 1329 once every CI job is green, then close the row
---

## Log

- 2026-12-25: X340 opened, found by the plan review of X338.
- 2026-12-25: raised to S2: a kept contrast covers .76 at 16,000 rows on a second law.
- 2026-12-25: claimed for the plan phase.
- 2026-12-25: [plan](plan.md) rev 1: the count of clipped rows gives way to the ratio of the reported SE to the one at the raw weights. The gap is wider than reported: .39 at 16,000 rows with a wrong outcome model and 1.8% clipped.
- 2026-12-25: [plan review](plan-review.md): amend, 1 blocker and 4 majors, none against the rule itself. Rev 2 adds separable fits, gives derived contrasts their own ratio, computes hazard curves per horizon, and gates cells that sit on the cut.
- 2026-12-25: [repeat review](plan-review-2.md): amend, 2 majors and 6 minors. Rev 3 stores the deciding ratio on the estimate and gates the shown intervals near the cut against .925 as well.
- 2026-12-25: [third review](plan-review-3.md): no blocker or major. Rev 4 answers its 3 minors and 2 nits. The plan phase is done. X338 follows this rule and this row.
- 2026-12-25: claimed for the implementation phase. cleverly-tmle PRs 1318, 1320 and 1321 are in main (`467d1647`), so the census starts.
- 2026-12-25: the census reopened the plan: a probability estimated as exactly 0 withheld good intervals. [Review 4](plan-review-4.md) of rev 5: 1 blocker, 3 majors. Rev 6 [answers it](plan-remediation-4.md) and is measured on three registered cells.
- 2026-12-25: [review 5](plan-review-5.md): 1 blocker, 1 major. The number put in place of a raw 0 hides biased intervals with a tree. Rev 7 goes back to withholding at every raw 0 and [answers the rest](plan-remediation-5.md).
- 2026-12-25: [review 6](plan-review-6.md) of rev 7: no blocker, 1 major (a registered joint-band cell reads the shipped band). Rev 8 [answers it](plan-remediation-6.md).
- 2026-12-25: [review 7](plan-review-7.md) (1 major: the stop rule) and the [design review](design-review.md) of the study (3 blockers: thin cells, pilot rules, pilot files). Rev 9 [answers both](plan-remediation-7.md).
- 2026-12-25: [review 8](plan-review-8.md) of rev 9: no blocker, 1 major (wording of the stop rule), no further review needed. Rev 10 [answers it](plan-remediation-8.md). The pilot has its [runner brief](brief-pilot.md).
- 2026-12-26: CI repair on cleverly-tmle #1329 at `93253c53`. See [progress](progress.md).
- 2026-12-27: [implementation review](implementation-review.md): 1 blocker, 2 majors, 5 minors. In a registered study with 30 clusters the ratio withholds .12 to .24 of the contrasts, which cover .94 to .96, and the 5% line shows them. The stop condition of plan section 2a is met, so the plan reopens. X338 reads the same ratio and should wait for rev 11.
- 2026-12-27: [plan](plan.md) rev 11: an estimate is withheld when the ratio is under .95 and the clipped part of the population can hide an error of .329 standard errors. In the 30-cluster study the share newly withheld falls from .24 to 0, and the harmful laws stay withheld. The majors and minors of the review are fixed in cleverly-tmle `26816f20`.
- 2026-12-27: [review 9](plan-review-9.md) of rev 11: 2 blockers, 5 majors. The reach left out the errors of later visits, and one three-visit estimate still lost good intervals. Rev 12 [answers it](plan-remediation-9.md) with a corrected formula and a cut of .65. The census is finished and names no further study.
- 2026-12-27: [review 10](plan-review-10.md) of rev 12: the formula and the cut hold; 1 blocker, 2 majors. Rev 13 [answers it](plan-remediation-10.md): the mean under a random plan on two designs with three visits and three arms loses .05 to .21 of its intervals at 39 clusters, and this is accepted by name.
- 2026-12-28: [independent challenge](independent-plan-review.md) of rev 13 and its [check](independent-plan-review-check.md): 2 blockers, 5 majors, all found by the challenge of the plan. The reach underrates the hidden group when the policy mass is small (.480 against .964), and reads 0 where only the upper bound clips. Both have a small fix. The rule is worth keeping if the owner accepts coverage near .90.
- 2026-12-28: [plan](plan.md) rev 14 [answers the challenge](plan-remediation-11.md). The retention is predicted at each arm of a random plan, a hazard fit counts an error of 1, and the ratio decides alone where the upper bound clips, on separable effects, continuous doses, trims and declared retentions. [Scope](scope.md) is amended, pending the owner.
- 2026-12-28: [repeat of the challenge](independent-plan-review-repeat.md) on rev 14 and its [check](independent-plan-review-repeat-check.md): 1 blocker, 1 major, 2 minors, all in the plan, found by the repeat; the check found the wider form of the blocker. With folds, one follower with a raw 0 hides the error of the other clipped followers, and the shown intervals cover as little as .68. The repair is one definition and was measured. The ratio alone is not the better end unless the owner refuses .90 or another blocker is found in the reach.
- 2026-12-28: [plan](plan.md) rev 15 [answers the repeat](plan-remediation-12.md). The error size is the largest of four root mean squares, so that no single follower hides the others. One more confirmed blocker in the reach ends it, and the ratio then ships alone.
- 2026-12-28: [second repeat](independent-plan-review-repeat-2.md) on rev 15 and its [check](independent-plan-review-repeat-2-check.md): 0 blockers, 1 major, 1 minor. The new definition closes the blocker, and a new seed repeats the numbers. The major is text: the variance bound of section 2 is false (1.25 against 1.20) and goes. The ban on code is lifted.
- 2026-12-28: [independent review](independent-review.md) of the finished change (`6952f661`) and its [check](independent-review-check.md): 0 blockers, 1 major, 5 minors, all found by the review of the finished change. The major: no test fails when the reading of the followers with a raw 0 is removed from the reach. The end condition of the reach is not met. The fixes change study gates and the plug-in error of withheld estimates, so a short repeat is due before the pilot.
- 2026-12-28: the reach is in the library and passed the repeat of the implementation review. Its replays ([results](evidence/final/README.md)) raise three cluster floors to 40 and move no gate. `f1fe16cf` fixes the six findings of the independent review.
- 2026-12-28: Eric accepted a coverage of about .90 for the intervals that the reach shows, with the limit stated on the method page. The reach stays, and the [scope](scope.md) stands as amended.
- 2026-12-28: [repeat](independent-review-repeat.md) of the independent review on `f1fe16cf` and its [check](independent-review-repeat-check.md): 0 blockers, 0 majors, 5 minors, all found by the repeat. The three raised floors stand: they fail at 3,000 draws by the study's own rule. No further repeat is due if the patch is taken unchanged.
- 2026-12-28: the patch is on the branch at `a3c27f4b`, the brief pins it, and the 1% list is confirmed ([list](evidence/final/README.md)).
- 2026-12-28: `a3c27f4b` compared with the patch: identical. The hold is deleted.
- 2026-12-28: the [pilot](evidence/pilot/README.md) passes every gate. The run is declared at `1af7b0df`, and its review found no blocker.
- 2026-12-28: the [run](evidence/run/README.md) passes every gate, and the study is registered. Main is merged with X355. The review of the registration: 1 major (a jackknife fit with restricted means could stop), fixed at `dd90e3d4`, and its repeat is clean.
