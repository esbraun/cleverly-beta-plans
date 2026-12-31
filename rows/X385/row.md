---
priority: S1
title: [Withhold the interval of a longitudinal mean when one of its treatment levels shows one outcome value](scope.md)
status: built with its floors, waits for its independent review and for the replay; statistical
owner: local builds (build), cleverly-tmle branch codex/x385
hold: waits for the independent review of the build and for the replay
next: review of [the build](build-report.md) at 79bcda53; the [replay](replay/runner-brief.md) runs, and its reduction gets the [reading of sampled gates](evidence-review/sampled-gates/README.md) before any result is read; then main is merged and the hold cleared
---

## Log

- 2026-12-29: X385 opened, split from X345 after the independent challenge of its plan rev 6.
- 2026-12-30: claimed for the plan phase.
- 2026-12-30: [plan rev 1](plan.md). Any constant level withholds the interval, for every outcome. A refined share gives back none of 306 registered estimates. Three findings widen the scope: hazard fits have the same gap, so does a treatment rule at one visit in `TMLE` (a cost covered in 0 of 95 draws), and a level at an earlier visit must be read too (0 of 91). [X386](../X386/scope.md) opened for event curves.
- 2026-12-30: the coordinator, not Eric, chose question 1 of the plan: this fix first, then [X387](../X387/scope.md) for a wider yes/no interval. Eric can change it until the build merges. The rule under review is unchanged.
- 2026-12-30: the [independent challenge](independent-plan-review.md) of rev 1 found 3 blockers, 6 majors and 2 minors, and the [check](independent-plan-review-check.md) confirms all. Blockers: a natural visit inside a plan was not read, the stacked regression has other coefficients than the clever covariate, and the floor replay could turn decisions around. Hold set.
- 2026-12-30: [plan rev 2](plan.md) answers each finding. The price for yes/no outcomes is higher than rev 1 said: most intervals that are lost there cover.
- 2026-12-30: the [second and last round](independent-plan-review-repeat.md) closed blockers 1 and 3 of the first and found 2 blockers, 2 majors and 5 minors. The [check](independent-plan-review-repeat-check.md) confirms all. Blockers: the correction of the floor sums can turn a decision around, and a working-model coefficient can read only some people of a regimen.
- 2026-12-30: [plan rev 3](plan.md) takes the simplest safe form for both. An entry of the floor table with a flagged draw goes to 40 unless a full new run gives less, and a coefficient is judged on its own rows.
- 2026-12-30: the [closing check](independent-plan-review-close.md) finds both blockers still open, and the [check of it](independent-plan-review-close-check.md) confirms that. The floor fixes hold. The working-model fix misses a group with a line of its own, and a test by blocks finds it.
- 2026-12-30: [plan rev 4](plan.md) tests working models by separate groups and puts all 281 reachable entries of the floor table at 40 ([answers](rev4-answers.md)).
- 2026-12-30: the [independent review](independent-plan-review-rev4.md) of rev 4 finds 1 blocker, 1 major and 4 minors. The blocker: with a centred or scaled group code the exact arithmetic misses 21 of 21 intervals that all fail. A floating-point form catches them. The major: the floor steps do not fit with X353, which lands first.
- 2026-12-30: the old few-cluster draws come out equal, and X337 changed the fits ([check](draws-check.md)). The replay of section 5 must compare two fits on one library. X337 left no record for `few-cluster-longitudinal-designs`.
- 2026-12-30: [plan rev 5](plan.md) answers the review of rev 4 ([answers](rev5-answers.md)). The [independent review](independent-plan-review-rev5.md) closes both findings and the minors. It finds 2 majors in section 5: nine floors of one-visit fits are missing, and the replay is far too wide. With the fix the replay costs at most 160 CPU-hours.
- 2026-12-30: section 5 has both fixes of the review of rev 5, the reviewer compared the text and lifted the review's hold. Only the merges of X345 and X353 hold the build.
- 2026-12-30: the [gate list](replay-gates.md) of the replay is made and [checked](evidence-review/gates/README.md). 76 of 245 studies have reachable gates, 1,388 cells are closed, none could turn so far, 1,259 wait for fits after the merges (4 to 44 CPU-hours). The floor runs may be split into shards of whole keys. A cap of 800 CPU-hours is proposed, and 384 stays in force until the owner agrees.
- 2026-12-30: Eric chose "Measure the main designs": after X380, X353 and X385 have merged, one campaign measures the few-cluster minimums again on that main, about 430 CPU-hours and 900 at most. For X385 this raises the floor cap from 384 to 800 CPU-hours, with 342 expected for the frozen queue. No run starts before the merges, and none holds one up. The twelve other designs of X54 stay unmeasured, and their 64 working-model minimums go to 40.
- 2026-12-31: X353 is merged. The reviewer [checked the frozen lists against that main](evidence-review/after-x353/README.md): all 187 shared entries fit, and 62 of the 281 still have to rise. Four places of the floor steps need new text. The hold is lifted.
- 2026-12-31: the build asked two questions. The reviewer [answers both](evidence-review/build-questions/README.md): the amended floor steps are cleared, and a band that lacks a withheld member counts as a miss, if the gate also holds without such draws.
- 2026-12-31: the reviewer fixed [how a sampled gate is read](evidence-review/sampled-gates/README.md) before the replay ends: the worst k draws in sorted form, then a full screen of the few gates that this leaves open.
- 2026-12-31: the replay stopped on a draw whose interval the rule withholds and whose study reader refuses that. The reviewer [rules](evidence-review/withheld-draws/README.md) that it is a flagged draw, read as a miss and as left out. The driver changes and the run starts again.
- 2026-12-31: [built](build-report.md) as codex/x385 at 79bcda53, floors included. All points stay, 158 of 603 compared intervals are withheld, 281 longitudinal and nine one-visit entries read 40 as not verified, all 628 final floors match main's record.
