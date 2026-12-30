# X334 progress

## Current state

- State: the flag is built and reviewed ([review](build-review-flag.md)): no blocker, 1 major (the label of `AdaptiveIPTW` policy contrasts) and 4 minors in repair. Hold set.
- Branches: `codex/x334` in cleverly-tmle, at `61b1a14a`, with main merged at `5207cf10`. The run and registration at `f850083a` on `claude/project-thread-8cr0rq` read a rule that no longer ships.
- Open PRs: cleverly-tmle 1361, red by the hold and by two doc waivers that its body now holds.
- Running jobs: none. The scan of the registered contrasts is complete.
- Open decisions: none. On 2026-12-29 Eric chose form A ([forms](registered-reading.md#what-the-simplest-safe-forms-would-cost)) and accepted the limit 1.3 although its test on fresh draws failed ([plan](plan.md#how-the-limit-of-the-flag-was-set-and-tested)).
- Next step: check the repair, review the design of the three declarations, then run them ([order](plan.md#8-order-of-work)).

## Plan review passes

Moved from the log of row.md, 2026-12-29.

- 2026-12-28: plan review: 0 blockers, 4 majors, 6 minors ([review](plan-review.md)). It found that two policies that differ on few rows can leave the new interval far too short. Plan rev 2 marks those contrasts `experimental`, computes the choice live, and adds three study cells.
- 2026-12-28: second pass: 1 blocker, 3 minors ([review](plan-review-2.md)). The label of rev 2 missed the samples where one side of the deciding rows has no event. Plan rev 3 withholds the interval there, as the library does for a whole arm. The shown intervals then cover .937 or more at all 4,074 laws searched.
- 2026-12-28: third pass: 2 blockers, 1 major, 3 minors ([review](plan-review-3.md)). Withholding missed an empty side and took away sound intervals. Plan rev 4 adds the hidden variance instead, with the bound of the library's boundary-node supplement. Over 4,019 laws the lowest coverage is .929, from .216 without it.
- 2026-12-28: fourth pass: 1 blocker, 4 majors, 4 minors, 1 nit ([review](plan-review-4.md)). A few light events could hide a heavy part without any. Plan rev 5 reads the size of the policies' gap, bounds the hidden error itself, and forms the groups at every node. Over 9,172 laws 53 are under .93, from 1,830 with today's interval. At 41 of them the library's static contrast of the same rows is under .93 too.
- 2026-12-28: fifth pass: 1 blocker, 1 major, 3 minors, 1 nit ([review](plan-review-5.md)). Two parts of the deciding rows with unlike treatment chances still hid the variance. Plan rev 6 orders the rows by weight. It also takes a finding of X352: two policies with a low correlation fail today too, so MOVER stays only for means that share no row. Over 9,749 laws 90 are under .93, from 2,156 with today's interval.
- 2026-12-28: sixth pass: 1 blocker, 3 minors, 1 nit ([review](plan-review-6.md)). Two parts of the deciding rows with one treatment chance and unlike risks still hid the variance when the treatment model is constant. Plan rev 7 also orders the rows by the predicted outcome. Over 9,749 laws 27 are under .93, from 2,156 with today's interval.
- 2026-12-28: seventh pass: no blocker, no major, 3 minors, 1 nit ([review](plan-review-7.md)). Plan rev 8 closes them by text and tests. The plan at commit `3edd4ebb96d7598aec95187cb7f1eb19503eb912` waits for independent review.

## Plan revisions during the build

Moved from the log of row.md, 2026-12-29.

- 2026-12-28: plan rev 11 answers three questions of the build: which chance to be observed orders the units and what to do where a fit has none at the other level, the one repeated-split route that records its two means (the mean over splits of a learned rule), and when the groups with a low r are decided. The first two define cases that rev 10 left open, so the review of the finished change reads them.
- 2026-12-28: plan rev 12 defines the groups for separable effects, which rev 11 left open: one group per cause's hazard, level and sign, and one trial per unit and visit. The labels stay. Lowest coverage .9395 on the rerun laws, against .442 with nothing added. The review of the finished change reads this definition too.
- 2026-12-28: plan rev 13 sets the fold weights in the record of a fold-average policy: the estimate's own. The build at `e33d5e535` differs, and its added variance is too small there. The repair is under way. The review reads rev 11 to 13.
