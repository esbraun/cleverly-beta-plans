---
priority: S1
title: [Withhold the interval of a longitudinal mean when one of its treatment levels shows one outcome value](scope.md)
status: built with its floors, cleverly-tmle PR 1392 (draft); its contrast rule is built and reviewed; waits for the replays; statistical
owner: local builds (build), cleverly-tmle branch codex/x385
hold: waits for the exceptions for ratios and event curves (plan revision, build, independent review), and for the three replays and their reading
next: repair of the pair rule (36abfc21 pays twice across visits), its review, then the last registered draws and the replays; PR 1392
---

## Log

- 2026-12-29: X385 opened, split from X345 after the independent challenge of its plan rev 6.
- 2026-12-30: claimed for the plan phase.
- 2026-12-30: plan revs 1 to 4 and their challenges are in [progress.md](progress.md#moved-from-the-log).
- 2026-12-30: the coordinator, not Eric, chose question 1 of the plan: this fix first, then [X387](../X387/scope.md) for a wider yes/no interval. Eric can change it until the build merges. The rule under review is unchanged.
- 2026-12-30: section 5 has both fixes of the review of rev 5, the reviewer compared the text and lifted the review's hold. Only the merges of X345 and X353 hold the build.
- 2026-12-30: the [gate list](replay-gates.md) of the replay is made and [checked](evidence-review/gates/README.md). 76 of 245 studies have reachable gates, 1,388 cells are closed, none could turn so far, 1,259 wait for fits after the merges (4 to 44 CPU-hours). The floor runs may be split into shards of whole keys. A cap of 800 CPU-hours is proposed, and 384 stays in force until the owner agrees.
- 2026-12-30: Eric chose "Measure the main designs": after X380, X353 and X385 have merged, one campaign measures the few-cluster minimums again on that main, about 430 CPU-hours and 900 at most. For X385 this raises the floor cap from 384 to 800 CPU-hours, with 342 expected for the frozen queue. No run starts before the merges, and none holds one up. The twelve other designs of X54 stay unmeasured, and their 64 working-model minimums go to 40.
- 2026-12-31: the campaign that measures the few-cluster minimums again is dropped (up to 800 CPU-hours): it could only lower floors, and [X413](../X413/scope.md) replaces them. The build stays as it is, with its entries at 40. The [replay](replay/runner-brief.md) goes on, because it checks intervals and study verdicts.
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
- 2027-01-01: the first replay run stopped `thin-node-supplement`. The rule hides most event-curve intervals that X353 widened, and they cover .95 or more ([finding](evidence-review/x353-overlap/README.md)).
- 2027-01-01: the independent [reading of the second and third run](second-run-reading.md): third run clear; second run not clear (2 majors): the build hides 11 of 989 shown intervals at 10 clusters, ten of them covering, so the sentence that no user loses one is wrong, and the amended extra sample is a sensitivity reading, not a pass.
- 2027-01-01: the independent [reading of the merge with X352](merge-352-reading.md): 1 major. A difference that the rule gives back, transformed afterwards, shows an interval that should be withheld, also before the merge. The fix is being built on codex/x385-transform-loss.
- 2027-01-01: the January revision for [ratios and event curves](plan.md#revision-of-2027-01-01-pairs-and-event-curves) has its [independent review](evidence-review/ratios-events/README.md): two majors, it withholds too much. With the two changes all fresh screens pass. **Do not build the revision as it stands.**
- 2027-01-01: the repair of the nine [study readers](study-readers-report.md), and of a tenth, is built on codex/x385-study-readers (ceb8d399) and waits for its review. The check of the [two rules for ratios and event curves](evidence-review/ratios-events/README.md) stops the one for pairs: after the policies diverge, a constant last level can get no group, so the bound reads 0. The rule for event curves is being built.
- 2027-01-01: a later transform no longer brings a withheld interval back: [built](transform-loss-report.md) on codex/x385-transform-loss (68cb3354), with a second place for strata, waiting for review.
- 2027-01-01: the rule for event curves is [built](ratios-events-build-report.md) on codex/x385-ratios-events (c8889471) and waits for its review. The pair rule is stopped a second time; a third ruling is being checked.
- 2027-01-01: event curves cleared at 91b14ccb. The [merge with X395, X412 and X396](merge-396-reading.md) is right. The third ruling for pairs holds, also for the AdaptiveIPTW difference, and is being built.
- 2027-01-01: the pair rule is [built](ratios-pairs-build-report.md), with the AdaptiveIPTW difference, and waits for its review. Thin draws pay 1.6 times the standard error on event risks and 1.3 times at the last visit.
- 2027-01-01: all 26,800 registered event draws of the nine gated cells are read on `91b14ccb` ([reading](evidence-review/event-draws/README.md)): no estimate or width moved. Shown intervals hold every coverage gate; with newly hidden ones as misses four turn, all from levels where everyone had the event.
- 2027-01-01: the pair rule at `36abfc21` is reviewed: sound, one major from the ruling itself. When plans part at the first visit it pays for the same followers twice, so the standard error is 1.45 times too large at the median of event pairs. The repair is with the build.
