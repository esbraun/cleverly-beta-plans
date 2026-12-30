---
priority: S1
title: [Bound the error that a node with few followers and no event can hide](scope.md)
status: waiting for independent review of the repaired tool for the six floors; the change and the study are cleared (cleverly-tmle `71d6b412`)
owner: build thread (claude/project-thread-qe7h19)
next: the run of the study by its [brief](study-brief.md); the reading of the tool, then the run of the six floors ([progress](progress.md))
hold: no launch and no merge until the repeat of the independent review clears the repairs
---

## Log

- 2026-12-28: X353 opened.
- 2026-12-28: claimed for the plan phase.
- 2026-12-28: Triage: S1. A `supported` fit of a policy reaches one to three followers in an event-free cell, and its interval covers .56 to .87 there. The form that the scope proposes repairs only a part.
- 2026-12-28: [Plan](plan.md) rev 1. It bounds the hidden error, not the variance. [X357](../X357/scope.md) opened for the label of a policy that rests on few followers.
- 2026-12-28: [Plan review](plan-review.md): 1 blocker, 4 majors, all found by the plan review. The bound failed when a few followers carry most of the weight. The study could not see that. A path with nobody left was not named. The primary's gate was undefined. Two study cells lost too many fits.
- 2026-12-28: Plan rev 2 answers them: cuts by the policy's share, as in X334, a cell for a path with nobody left, and seven piloted study cells.
- 2026-12-28: [Repeat of the plan review](plan-review-2.md): 1 blocker, 4 majors. The cuts by share fail when the risk sits with the smaller share. Static plans have the same fault. Empty paths were counted by rows and not by followers. A few-cluster study was classified wrongly. The study could not see the first fault.
- 2026-12-28: Plan rev 3 answers them: cuts by the weight at the plan, for static plans too, and a study cell with the shares swapped.
- 2026-12-28: [Second repeat](plan-review-3.md): 0 blockers, 1 major. The order of the cuts used the bounded treatment chance. Plan rev 4 answers it.
- 2026-12-28: [Third repeat](plan-review-4.md): 0 blockers, 1 major, a rounding that merged the cuts beside a fitted chance of 0. Closed in plan rev 5 by the corrected rule and a test. The plan review is done; rev 5 (`af877fed`) waits for the independent challenge.
- 2026-12-28: [Independent challenge](independent-plan-review.md) of rev 5 and its [check](independent-plan-review-check.md): 0 blockers, 5 majors, 4 minors. The challenge of the plan found four of the majors: the cuts count rows where clusters count (B1), empty paths newly refuse the covariance matrix and leave the band (B3), no gated cell shows what static plans gain (M1), and a wrong order of the cuts passes every check (M2). The check found the fifth: a valid fit with weight-0 rows crashes (E1). No hold. A short repeat is due.
- 2026-12-28: Plan rev 6 (`78f36550`) answers the challenge: cuts by cluster total, the covariance and band refusal stated and tested, a gated static cell `static_late` with its pilot, a test against the order by inverse chance, and shipped cells kept where only weight-0 rows take a level. Waits for the short repeat.
- 2026-12-29: X347 landed first (`354385f6`), not after this row as section 8 of the plan assumes. This row's build therefore sets the new `mass` field on the cells that `_limit_cells` in `longitudinal/hazard.py` makes.
- 2026-12-30: [Second round](independent-plan-review-repeat.md) of the challenge on rev 6 and its [check](independent-plan-review-repeat-check.md): 1 blocker, 3 majors, 2 minors, all confirmed, found by the challenge of the plan. The blocker: the wider standard error lifted a withheld status of the unseen-history rule. The majors: the cells of X347 lack the new fields, the argument for clusters claimed too much, and no gate saw an interval that is far too wide.
- 2026-12-30: Plan rev 7 (`5d2f32c7`), final. The unseen-history rule keeps today's variance, the cell without a follower is gone because X355 covers it, and the study has a ceiling on width. A fresh check that wrote neither side finds the blocker and the majors closed; its 9 minors are in the text. This replaces the entry of 2026-12-29: `_limit_cells` does not change.
- 2026-12-30: claimed for the build.
- 2026-12-30: Library change and tests pushed. No flagged fit in the studies not yet replayed, and `boundary-node-ltmle` stands after a refit of its primary at both versions ([progress](progress.md)).
- 2026-12-30: [Implementation review](implementation-review.md): 1 blocker, 1 major, 7 minors. The blocker is in the plan: `few-cluster-longitudinal-designs` has a gate on the upper end of the SE ratio, so its floors can turn. The stop rule of section 2a.4 is met. Plan rev 8 adds section 5a: replay every entry that the change can reach and raise those that turn.
- 2026-12-30: [Independent review](independent-review-5a.md) of section 5a: 2 blockers and 7 smaller findings, all confirmed ([check](independent-review-5a-check.md)). A screen of 100 draws cannot stand for the rule, and X337 changed the fits since the run.
- 2026-12-30: Plan rev 10 narrows section 5a. An end-of-study interval cannot move, and no survival or competing-risk estimate reads `supported` below 40 clusters. So the 200 curve entries read 40, marked as not measured, no supported label is lost, and the measurement follows after the merge.
- 2026-12-30: [Second review](independent-review-5a-2.md) of section 5a: 4 blockers, 4 majors, all confirmed ([check](independent-review-5a-2-check.md)). An end-of-study interval can move, and the measuring tool could not certify a floor. Plan rev 11: 358 floors read 40, not verified for this version, and the six with a supported label are measured in full before the merge. One that is not cleared reads 40 as well.
- 2026-12-30: `outcome-floor-targeting` refitted where its intervals move: no gate turns.
- 2026-12-30: the finished change asks for its independent review, with the design of the study and the tool for the six floors. Held until the review is checked.
- 2026-12-30: [Independent review](independent-review.md) of the finished change: 7 blockers, 5 majors, 3 minors, all but one confirmed ([check](independent-review-check.md)). The change, the study and the tool for the six floors are repaired (cleverly-tmle `ad1c3101`, plan rev 12). Two rules changed: cells without a weight at the plan are cut by the row's own clever weight, and an estimate that reads an event-free cell is `experimental` under `G45`, `G62` and `G63`. Held until the repeat clears the repairs.
- 2026-12-30: [Second independent review](independent-review-2.md), unfinished: the study may start (1 minor), the tool has 2 majors, repaired ([check](independent-review-2-check.md)). The verdict on the change is still due.
- 2026-12-30: The [second independent review](independent-review-2.md) is complete: the study may start, and the change may merge once the tool is settled (0 blockers, 0 majors, 2 minors, both in the text and answered in cleverly-tmle `71d6b412`). The repaired tool reproduces the committed run ([check](independent-review-2-check.md)). The hold stands until the reviewer or a fresh session changes it.
