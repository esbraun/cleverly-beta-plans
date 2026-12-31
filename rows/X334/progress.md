# X334 progress

## Current state

- State: the flag is built, reviewed ([review](build-review-flag.md)) and repaired. The three study designs are [cleared](design-review-3.md). Hold set until the studies are read.
- Branches: `codex/x334` in cleverly-tmle, at `f01fc632`. The study commit `d1459992` is one commit on top of it, carried by `claude/project-thread-8cr0rq`. `codex/x334` moves forward to it before main is merged.
- Open PRs: cleverly-tmle 1361, in conflict with main in `recorded-before.md` and `test_longitudinal_mixed_node_sites.py`, so its CI does not run.
- Running jobs: the three studies, by the [brief](studies/runner-brief.md).
- Open decisions: none.
- Next step: join and read the shards, register the results, `recorded-before.md`, merge main, clear the hold, merge.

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

## Build log

Moved from the log of row.md, 2026-12-30.

- 2026-12-28: plan rev 11 to 13 answer questions of the build: the chance to be observed, separable effects and fold weights ([detail](progress.md#plan-revisions-during-the-build)).
- 2026-12-29: full CI at `e33d5e535` found 17 failing tests, seven tutorials with moved limits and a docs error. All repaired, PR 1361 at `5e7583586` with main merged in; the fold weights of rev 13 are in. Open: the rule for direct Riesz fits (RZ01, RZ02), which keep main's label and add nothing until it is settled ([report](build-report-ci-2.md)).
- 2026-12-29: plan rev 14 answers the last question of the build. Arm differences from a direct Riesz fit share no row, so they keep MOVER and their label. Above r of .3 the rule holds with the size of the representer. The build at `5e7583586` keeps no record for them, and needs one for that case.
- 2026-12-29: claimed for plan rev 16.
- 2026-12-27: claimed for the plan and the plan review.
- 2026-12-28: claimed for the build. The gates that read an SE or a length, and the groups with a low r, are listed before any library code (plan section 5).
