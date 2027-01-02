# X385 progress

## Current state

- State: plan rev 3 answers the second and last round. The hold stands until a session that did not write the plan has read the answers.
- Branches: none.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none. The coordinator chose the fix now and X387 after it; Eric can change that until the build merges.
- Next step: that reading. It needs [the check](independent-plan-review-repeat-check.md), plan sections 2.2 and 5, and [probes/rev3](probes/rev3/results.md).

## Log

One dated entry per step, newest last.

- 2026-12-29: row opened.
- 2026-12-30: plan rev 1 with its probes in [probes/rev1](probes/rev1/results.md).
- 2026-12-30: first round checked ([answers](independent-plan-review-check.md)), all findings confirmed. Plan rev 2 with its probes in [probes/rev2](probes/rev2/results.md).
- 2026-12-30: second round checked, all findings confirmed. Plan rev 3 with its probes in [probes/rev3](probes/rev3/results.md).
- 2026-12-30: [count of the few-cluster floors](floor-count.md) that rule 2 of section 5 raises: 214 of 628 entries. The plan is unchanged and waits for the closing check. Two of its figures are to be corrected after it.
- 2026-12-30: closing check of rev 3 [checked](independent-plan-review-close-check.md), both blockers stay open. Two figures in section 5 corrected, costs of a new floor run in [floor-count.md](floor-count.md). Rev 4 is next, by another session.

## Moved from the log

- 2026-12-30: the [independent challenge](independent-plan-review.md) of rev 1 found 3 blockers, 6 majors and 2 minors, and the [check](independent-plan-review-check.md) confirms all. Blockers: a natural visit inside a plan was not read, the stacked regression has other coefficients than the clever covariate, and the floor replay could turn decisions around. Hold set.
- 2026-12-30: [plan rev 2](plan.md) answers each finding. The price for yes/no outcomes is higher than rev 1 said: most intervals that are lost there cover.
- 2026-12-30: the [second and last round](independent-plan-review-repeat.md) closed blockers 1 and 3 of the first and found 2 blockers, 2 majors and 5 minors. The [check](independent-plan-review-repeat-check.md) confirms all. Blockers: the correction of the floor sums can turn a decision around, and a working-model coefficient can read only some people of a regimen.
- 2026-12-30: [plan rev 3](plan.md) takes the simplest safe form for both. An entry of the floor table with a flagged draw goes to 40 unless a full new run gives less, and a coefficient is judged on its own rows.
- 2026-12-30: the [closing check](independent-plan-review-close.md) finds both blockers still open, and the [check of it](independent-plan-review-close-check.md) confirms that. The floor fixes hold. The working-model fix misses a group with a line of its own, and a test by blocks finds it.
- 2026-12-30: [plan rev 4](plan.md) tests working models by separate groups and puts all 281 reachable entries of the floor table at 40 ([answers](rev4-answers.md)).
- 2026-12-30: the [independent review](independent-plan-review-rev4.md) of rev 4 finds 1 blocker, 1 major and 4 minors. The blocker: with a centred or scaled group code the exact arithmetic misses 21 of 21 intervals that all fail. A floating-point form catches them. The major: the floor steps do not fit with X353, which lands first.
- 2026-12-30: the old few-cluster draws come out equal, and X337 changed the fits ([check](draws-check.md)). The replay of section 5 must compare two fits on one library. X337 left no record for `few-cluster-longitudinal-designs`.
- 2026-12-30: [plan rev 5](plan.md) answers the review of rev 4 ([answers](rev5-answers.md)). The [independent review](independent-plan-review-rev5.md) closes both findings and the minors. It finds 2 majors in section 5: nine floors of one-visit fits are missing, and the replay is far too wide. With the fix the replay costs at most 160 CPU-hours.
- 2026-12-30: [plan rev 1](plan.md). Any constant level withholds the interval, for every outcome. A refined share gives back none of 306 registered estimates. Three findings widen the scope: hazard fits have the same gap, so does a treatment rule at one visit in `TMLE` (a cost covered in 0 of 95 draws), and a level at an earlier visit must be read too (0 of 91). [X386](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X386/scope.md) opened for event curves.
- 2026-12-31: X353 is merged. The reviewer [checked the frozen lists against that main](evidence-review/after-x353/README.md): all 187 shared entries fit, and 62 of the 281 still have to rise. Four places of the floor steps need new text. The hold is lifted.
- 2026-12-31: the build asked two questions. The reviewer [answers both](evidence-review/build-questions/README.md): the amended floor steps are cleared, and a band that lacks a withheld member counts as a miss, if the gate also holds without such draws.
- 2026-12-31: the reviewer fixed [how a sampled gate is read](evidence-review/sampled-gates/README.md) before the replay ends: the worst k draws in sorted form, then a full screen of the few gates that this leaves open.
- 2026-12-31: the replay stopped on a draw whose interval the rule withholds and whose study reader refuses that. The reviewer [rules](evidence-review/withheld-draws/README.md) that it is a flagged draw, read as a miss and as left out. The driver changes and the run starts again.
- 2026-12-31: [built](build-report.md) as codex/x385 at 79bcda53, floors included. All points stay, 158 of 603 compared intervals are withheld, 281 longitudinal and nine one-visit entries read 40 as not verified, all 628 final floors match main's record.
- 2026-12-31: the [independent review of the build](evidence-review/build/README.md) finds the rule built as planned: no disagreement in 58,000 estimates and 46,000 model designs. One blocker, a crash with a fitted policy on a visit with a dose, is repaired, and so are gaps in the tests. The hold stays for the replay, the repair list and a reading of the repair. Gates with a fixed sample size get [their own rule](evidence-review/withheld-draws/README.md) for draws left out.
- 2026-12-31: the [repaired study readers](readers-report.md#part-ii-final-reader-report-after-review) are [reviewed](evidence-review/readers/README.md#second-part-reviewed-on-2026-12-31): no findings, in PR 1392 at `830b94d61c45`.
- 2026-12-31: the [second reading of the basis rows](evidence-review/basis-rows-2/report.md) found 2 majors in the review's repair. [Decision](evidence-review/basis-rows-2/decision.md): the rule of the build ships, with less memory, and [X417](../X417/scope.md) takes the finer rule.
- 2026-12-31: the [final basis-rows fix](basis-build-report.md) at `38f358859c16` is reviewed with no findings. The rule is that of the build and only the workspace is smaller. On the merge with today's main (cleverly-tmle PR 1392 at `2c39f4a019a3`) its tests and the memory guard pass on Python 3.11 with SciPy 1.17.1 and on 3.13 with SciPy 1.18.1, and so does the static tier.
- 2026-12-30: claimed for the plan phase.
- 2026-12-30: plan revs 1 to 4 and their challenges are in [progress.md](progress.md#moved-from-the-log).
- 2026-12-30: the coordinator, not Eric, chose question 1 of the plan: this fix first, then [X387](../X387/scope.md) for a wider yes/no interval. Eric can change it until the build merges. The rule under review is unchanged.
- 2026-12-30: section 5 has both fixes of the review of rev 5, the reviewer compared the text and lifted the review's hold. Only the merges of X345 and X353 hold the build.
- 2026-12-30: the [gate list](replay-gates.md) of the replay is made and [checked](evidence-review/gates/README.md). 76 of 245 studies have reachable gates, 1,388 cells are closed, none could turn so far, 1,259 wait for fits after the merges (4 to 44 CPU-hours). The floor runs may be split into shards of whole keys. A cap of 800 CPU-hours is proposed, and 384 stays in force until the owner agrees.
- 2026-12-30: Eric chose "Measure the main designs": after X380, X353 and X385 have merged, one campaign measures the few-cluster minimums again on that main, about 430 CPU-hours and 900 at most. For X385 this raises the floor cap from 384 to 800 CPU-hours, with 342 expected for the frozen queue. No run starts before the merges, and none holds one up. The twelve other designs of X54 stay unmeasured, and their 64 working-model minimums go to 40.
- 2026-12-31: the campaign that measures the few-cluster minimums again is dropped (up to 800 CPU-hours): it could only lower floors, and [X413](../X413/scope.md) replaces them. The build stays as it is, with its entries at 40. The [replay](replay/runner-brief.md) goes on, because it checks intervals and study verdicts.
- 2026-12-29: X385 opened, split from X345 after the independent challenge of its plan rev 6.
- 2026-12-31: [review of the overlap with X334](evidence-review/x334-overlap/README.md): 1 major in the plan. With the bound of X334, now on main, differences of a yes/no outcome cover .96 to .99 where the means cover .36 to .71, so they should keep their interval. The plan needs a revision for contrasts. The replays run on.
- 2026-12-31: the [plan revision for contrasts](plan.md#revision-of-2027-01-01-pairs-and-event-curves) is [approved](evidence-review/x334-overlap/revision-review.md), 3 minors for the build. A yes/no difference keeps its interval when the bound of X334 is fully in it.
- 2026-12-31: the contrast rule is [built](contrasts-build-report.md) at 88afc139: 1,952 of 1,953 candidate draws equal the earlier interval, the last stays withheld, and 16 mutations are caught.
- 2026-12-31: the [contrast build](contrasts-build-report.md) is [reviewed](evidence-review/contrasts-build/README.md): 0 blockers, 0 majors, 1 minor, repaired. PR 1392 at `949bff4d269c` holds everything but the reading of the replays.
- 2026-12-31: the first replay stopped `learned-rule-fold-covariance` at draw 350, which an [older check hides on both sides](evidence-review/withheld-draws/README.md). A [third run](replay/runner-brief.md#the-third-run) takes it, after the first run's queue ends.
- 2026-12-31: the driver of the third run was read independently (1 major, 2 minors) and [repaired](evidence-review/withheld-draws/README.md). The reading also found a rounding fault in the package, fixed at `ea5f5ec6bfba`.
- 2027-01-01: the third run stopped both studies in the pair stage. Their [reading](evidence-review/third-run/README.md): every gate of `learned-rule-optimal-regret` holds, and `learned-rule-fold-covariance` waits for its remaining draws.
- 2027-01-01: [first reading of the first run](evidence-review/first-run/README.md): all 110 gates of 14 studies hold. Nine study readers still need the repair.
- 2026-12-31: the [reading](scale-reading.md) of `ea5f5ec6`, which gives a constant arm main's rounding scale back: clear.
- 2027-01-01: main with X352 is merged at `ed1d27b30308`. The rule would hide ratio intervals that X352 corrects and that cover .984 ([finding](evidence-review/x352-overlap/README.md)).
- 2027-01-01: the second replay run is read ([reading](evidence-review/second-run/README.md)). One gate of `few-cluster-floor-cross-fitted-ltmle` turns when hidden intervals count as misses (923 of 1,000); those shown cover .933. All others hold.
