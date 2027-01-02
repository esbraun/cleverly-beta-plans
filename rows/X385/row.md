---
priority: S1
title: [Withhold the interval of a longitudinal mean when one of its treatment levels shows one outcome value](scope.md)
status: done, cleverly-tmle PR 1392 merged (902f7b9c); statistical
owner: local builds (build)
next: none; X387, X413, X417 and X420 follow, and X438 mirrors the survival difference
---

## Log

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
- 2027-01-01: [independent review](ratios-pairs-repair-report.md) of the pair rule: sound. A narrowing that the review proposed was withdrawn, because a counterexample shows that the larger of the two bounds can fall short. The amounts stay; one commit with a test for mixed medians and a docs sentence follows. The narrower union is X430 (row X430, closed).
- 2027-01-01: the last registered draws are [read](evidence-review/pairs/README.md) on `36abfc21`: 1,953 differences and 22,935 ratios. Every gate of both studies holds. Of 7,025 ratios with a constant level 26 stay withheld. The cap of the first replay goes from 160 to 180 CPU-hours for the price of its last study ([scripts](replay-room/README.md)).
- 2027-01-01: the [last commit](ratios-pairs-note-report.md) is built (ce2f794c): a median with one restored split passes its limit on, and the page names where the interval is wider than needed. No amount moved in 1,956 pairs.
- 2027-01-01: the third replay is complete and [read](evidence-review/third-run/README.md): all 16 exact gates of `learned-rule-fold-covariance` hold over shown intervals, six turn with hidden ones as misses. An independent reading of the merged head found that a moved end point of a restored ratio lost its skew (major, in `interval_reference`). The repair a7106c68 is reviewed and in.
- 2027-01-02: [unequal groups](evidence-review/unequal-groups/README.md), a question from X430: the allowance can fall short for one assignment in which few people follow a plan for many. In 10,800 fresh samples the regained intervals cover .992, and .967 or more in each setting. The amount stays, one docs paragraph is added.
- 2027-01-02: the first replay is [read](evidence-review/first-run/README.md) and the reviewer lifts the hold. One verdict turns: `learned-regimen-fold-covariance` loses 2.2% of its intervals at 500 rows, over its limit of 2%. 37 open gates close, 22 of the 28 open gates of that study are counted in full, and six stay open without a sign of a turn. Two independent readings of the ledger rows and study readers are answered.
- 2027-01-02: The last readings: the [counts](last-reading/reading-counts.md) are right and four notes need words; the [merge with X404](last-reading/reading-merge-x404.md) has one major: a stored pair asked for at a second time spacing can lose or withhold its interval.
- 2027-01-02: the three repairs of stored pairs are built, read twice by independent readers and clear; each pair is now compared with the current risks.
- 2027-01-02: cleverly-tmle PR 1392 is merged (902f7b9c) after a green full CI run.
