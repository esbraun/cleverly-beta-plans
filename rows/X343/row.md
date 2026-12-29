---
priority: S1
title: [Withhold working-model coefficients that a group of equal outcomes sets under a linear link](scope.md)
status: merged in cleverly-tmle PR 1363 (`9cb06a45`)
owner: X343 implementation thread
next: none
---

## Log

- 2026-12-25: X343 opened, found by the thread of X327 and confirmed by X336. The [scope](scope.md) has the reproduction. Severity not set yet.
- 2026-12-27: Claimed for the plan phase. Severity S2: the interval misses by a wide margin (.57), and its label reads `experimental` (`sparse_arm_plugin`), not `supported`.
- 2026-12-27: [Plan](plan.md) rev 1: X327's two rules for every working-model and projection coefficient. The defect also reaches point, SDR, survival, hazard and blip fits, and yes/no outcomes. [X349](../X349/row.md) opened for averages that the older rule withholds although they cover.
- 2026-12-27: The [plan review](plan-review.md) found 2 blockers and 4 majors: the event count withheld good intervals on confounded data and missed larger dose groups. Plan rev 2 replaces it with a rule on the rows with the largest loadings.
- 2026-12-27: The [second plan review](plan-review-2.md) found 2 blockers and 3 majors: good intervals lost in models with many terms and in fits with many nodes. Plan rev 3 counts only the silent part of a loading and nets the nodes.
- 2026-12-28: The [third plan review](plan-review-3.md) found 1 blocker and 3 majors: a high early risk in the thin group hid a silent late node. Plan rev 4 caps what one node can offset, and takes near-equal loadings into the leading set.
- 2026-12-28: The [fourth plan review](plan-review-4.md) says implement: no blocker, no major, 5 minors. Plan rev 5 has the corrections. The hold is cleared.
- 2026-12-28: [independent challenge](independent-plan-review.md) of rev 5 and its [check](independent-plan-review-check.md): 0 blockers, 3 majors, 7 minors. The challenge of the plan found two majors: a contrast between two causes of a hazard fit is never withheld, and a continuous dose has no usable record. The check found the third (E1): a score's calibration slope is shown as `supported` and covers 0 to .30, so the row is S1 now. The slip in the competing-risk probe changes no decision, so nothing measured has to be redone. No hold. A repeat on the changes is due.
- 2026-12-28: Plan rev 6 closes the confirmed findings of the [challenge](independent-plan-review-check.md): contrasts over causes, continuous doses and the slope of a score, each probed and with a study cell. The shared helpers (code rows 1 and 13) can start.
- 2026-12-28: [repeat of the independent plan review](independent-plan-review-2.md) [checked](independent-plan-review-2-check.md): 0 blockers, 1 major, 3 minors, no hold. A silent top group spread below a gap keeps its interval; the check has a clause that closes it. If the plan takes the clause, one short review reads only that.
- 2026-12-28: The [repeat](independent-plan-review-2-check.md) found 0 blockers and 1 major: a silent top group among spread values kept its interval. Plan rev 7 adds a separated top group to the rule, with two study cells.
- 2026-12-28: [review of the separated top group](independent-plan-review-3.md), rev 7, [checked](independent-plan-review-3-check.md): 0 blockers, 1 major, 1 minor, no hold. Two small changes, both run in the check. No further plan review if both are taken as written.
- 2026-12-28: The [review of the top group](independent-plan-review-3-check.md) found 0 blockers and 1 major: one or two rows above the group hid it. Plan rev 8 takes both changes as written, so no further plan review is due. The plan is final.
- 2026-12-28: Claimed for the implementation phase.
- 2026-12-28: [independent review 4](independent-plan-review-4.md) and its [check](independent-plan-review-4-check.md): keep the rule, the red route is fair. Two minors: two numbers for the study page and a table of the five noise bounds. No further plan review is due.
- 2026-12-28: [independent review of plan rev 9](independent-plan-review-4.md), [checked](independent-plan-review-4-check.md) against rev 10: 0 blockers, 0 majors, 2 minors. The rule stays. The finished change waits for its reviews.
- 2026-12-28: [implementation review](implementation-review.md): 1 blocker (a crash in small arms), 6 majors, 4 minors, all fixed at `440a2eeb`, which the independent review reads.
- 2026-12-28: [design review](design-review.md): 1 blocker and 7 should-fix, handled at `d2ae27d3`. The library code under the independent review did not change.
- 2026-12-28: the independent review of `440a2eeb` found a silent cell that hides itself, and two errors in the study's gates. Repaired at `6ad822cd`, [plan](plan.md) rev 11. The repair waits for its check.
- 2026-12-28: [independent review of the finished change](independent-review.md) of `440a2eeb`, [checked](independent-review-check.md): 0 blockers, 1 major, 7 minors. The review found the major: a silent cell beside cells with little noise cancels its own evidence, so its interval shows, as on main. The repair at `6ad822cd` closes it and moves 21 of 63,281 intervals in the cells of the studies. A repeat on the netting alone is due.
- 2026-12-28: [independent repeat on the netting](independent-repeat.md) of `6ad822cd`, [checked](independent-repeat-check.md): 0 blockers, 1 major, 2 minors. The repeat found the major: more noise in one other cell still hides a silent cell, as on main. A patch closes it and withholds 66 more of 63,281 intervals. No further repeat is due if the patch is taken unchanged.
- 2026-12-28: `net_parts.patch` is taken unchanged at `57b29341`, with the texts of both checks, and the hold ends ([repeat check](independent-repeat-check.md), section 4). The [design review](design-review-2.md) was repeated until it had no finding, at `363cc3d8`. The study is declared there.
- 2026-12-29: both runs are joined and registered: the new study passes all gates, and the rerun is red in the six coefficients declared in advance. cleverly-tmle PR 1363 is open.
- 2026-12-29: PR 1363 merged as `9cb06a45` after four full rounds of checks, all green on the head. A coefficient or contrast of a working model loses its interval when rows of one outcome value carry more than a tenth of its variance. Follow-ups: X349, X380 and X381.
