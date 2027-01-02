---
priority: S1
title: [Withhold the interval of a longitudinal mean when one of its treatment levels shows one outcome value](scope.md)
status: built with its floors, cleverly-tmle PR 1392 (draft); its contrast rule is built and reviewed; waits for the replays; statistical
owner: local builds (build), cleverly-tmle branch codex/x385
hold: waits for the last study of the first replay and its reading
next: the end of the first replay, its reading, then one full CI run of PR 1392 and the merge
---

## Log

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
- 2027-01-01: [independent review](ratios-pairs-repair-report.md) of the pair rule: sound. A narrowing that the review proposed was withdrawn, because a counterexample shows that the larger of the two bounds can fall short. The amounts stay; one commit with a test for mixed medians and a docs sentence follows. The narrower union is [X430](../X430/scope.md).
- 2027-01-01: the last registered draws are [read](evidence-review/pairs/README.md) on `36abfc21`: 1,953 differences and 22,935 ratios. Every gate of both studies holds. Of 7,025 ratios with a constant level 26 stay withheld. The cap of the first replay goes from 160 to 180 CPU-hours for the price of its last study ([scripts](replay-room/README.md)).
- 2027-01-01: the [last commit](ratios-pairs-note-report.md) is built (ce2f794c): a median with one restored split passes its limit on, and the page names where the interval is wider than needed. No amount moved in 1,956 pairs.
- 2027-01-01: the third replay is complete and [read](evidence-review/third-run/README.md): all 16 exact gates of `learned-rule-fold-covariance` hold over shown intervals, six turn with hidden ones as misses. An independent reading of the merged head found that a moved end point of a restored ratio lost its skew (major, in `interval_reference`). The repair a7106c68 is reviewed and in.
- 2027-01-02: [unequal groups](evidence-review/unequal-groups/README.md), a question from X430: the allowance can fall short for one assignment in which few people follow a plan for many. In 10,800 fresh samples the regained intervals cover .992, and .967 or more in each setting. The amount stays, one docs paragraph is added.
