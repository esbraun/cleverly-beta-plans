---
priority: S2
title: [Withhold working-model and blip coefficients whose cumulative bound clips](scope.md)
status: built and reviewed (cleverly-tmle PR 1377), audit clear, pilot read, the declared run is left
owner: local builds (build)
next: the [declared run](run-brief.md) at cleverly-tmle ba043e62, 8 shards
hold: no merge until the study has passed
---

## Log

- 2026-12-25: X338 opened, found by the review of X54's S-l3 record.
- 2026-12-25: triage: real, S2 ([scope](scope.md)). Not in the early challenge trial, whose fifth row is X337.
- 2026-12-25: [plan](plan.md) rev 1: each coefficient reads the plan means' truncation rule over the plans that it uses. Weighing plans by use was tried and rejected, because it kept intervals that cover .88.
- 2026-12-25: [plan review](plan-review.md): amend, 2 blockers. Rev 2 counts only the rows that a coefficient reads, reads the retention before a blip's visit, and gates on a law with correct nuisances. X340 opened for plan means that miss under the 5% line.
- 2026-12-25: [repeat review](plan-review-2.md): the rule and the code path hold, the study does not. Rev 3 gives every control an unclipped reference on the same draws, adds a discrete law for the blip, and no longer gates on the 5% line.
- 2026-12-25: [third review](plan-review-3.md): no blocker, 2 majors. Rev 4 gives the inner coefficients of a blip's visit the same status as the blip's, and calls the kept-interval gate the identity check that it is.
- 2026-12-25: [fourth review](plan-review-4.md): implement. The plan phase is done.
- 2026-12-25: [X340](../../archive/closed/2026-12-28-X340.md) settled the rule: a coefficient is withheld by its own ratio, not by a share of clipped rows. The decision is in [progress.md](progress.md).
- 2026-12-25: [plan](plan.md) rev 5: each coefficient is withheld by its own ratio. A blip's ratio also reads the retention before its visit.
- 2026-12-25: [fifth review](plan-review-5.md): amend, 1 major. Rev 6 corrects the ratio of the coefficients that a visit's fit shows.
- 2026-12-25: [sixth review](plan-review-6.md): the six fixes hold, 1 new major on a pilot rule. Rev 7 adds a check before a study cell may move.
- 2026-12-25: [seventh review](plan-review-7.md): no blocker or major. Rev 8 answers its 3 minors and 1 nit. The plan phase is done.
- 2026-12-28: X340 is merged. An estimate is withheld when its ratio is under .95 **and** its omission reach is at least .65, so a coefficient needs a reach too or uses the ratio alone (`inf`). See `docs/technical-reference/longitudinal-tmle.md` in cleverly-tmle.
- 2026-12-30: claimed for the revision of the plan.
- 2026-12-30: [plan](plan.md) rev 9 applies only the joint rule. [Stored draws](probes/joint.md) cover 600 intervals on a single ordinary law. [Sizing](probes/sizing.md) and the [reader inventory](probes/readers.md) are ready for challenge.
- 2026-12-30: [independent challenge](independent-plan-review.md) of rev 9: amend, 1 blocker, 1 major, 6 minors, all found by the challenge. The joint rule alone stands. Blocker: a registered gate and a second design at the default bound lose 31% and 21% of a term's intervals, above the plan's own 1% stop. Major: the replay can be bounded by a mechanism-only screen.
- 2026-12-30: [Rev 10](plan.md) answers all eight [checked findings](independent-plan-review-check.md). The owner decision and amendment reading remain open.
- 2026-12-30: [reading of the amendment](independent-plan-review-repeat.md): implement once the owner accepts, 0 blockers, 0 majors, 2 minors. The reviewer added one sentence to section 5: a large loss in an ordinary design that the owner has not seen goes to the owner.
- 2026-12-30: Eric accepts the lost intervals at the default bound (decision card, 17:17Z). The hold is lifted. X380 is merged.
- 2026-12-30: built from rev 10 ([report](build-report.md)). All 472 compared points, curves and spreads equal main, and 60 mutations fail their checks. The build probes run next, C4 first. One question for the review: the order of the estimated-weight status, which no admitted coefficient reaches.
- 2026-12-30: [review of the finished change](independent-review.md): the change is right, 0 blockers, 1 major (six planted faults passed the tests), 2 minors, all repaired by the reviewer in tests and in the audit script. The open question is settled: a truncation refusal wins over the estimated-weight status, which shows its interval.
- 2026-12-30: C4's build probe: reference 1,917 of 2,000, all caught, the interval at the bound 1,679. C4 keeps its size ([review](independent-review.md#c4-from-the-build-probes)).
- 2026-12-30: [review of the study's design](design-review.md): queue after fixes, 2 blockers, 6 should-fix. The declared run would pass with .994, but its pilot would stop it in three of four cases, and no code judges a run.
- 2026-12-30: [independent reading of the audit script](audit-script-reading.md): 3 blockers, 4 majors, all in the checkpoints, the forecast and one request key. All [repaired](audit-script-answers.md). The running audit goes on, because no restore was made and the base side had not started.
- 2026-12-30: the study is repaired after its design review (cleverly-tmle 3b2ab9d2): larger quotas and pilot at the same nulls, a pilot module with rules that decide, a sharded run with a verdict, and tables by reach and by coefficient. [Plan](plan.md) rev 11 records it. A shared test that held the old status of a clipped silent coefficient now reads the new rule (e7f08e4c).
- 2026-12-30: [independent reading of the study](study-reading.md): 2 blockers, 4 majors, 4 minors, none in a gate, law or quota. All [answered](study-answers.md) in cleverly-tmle 05dc4009. The pilot waits for a short reading of that commit.
- 2026-12-31: [second reading of the study](study-reading-2.md): 2 blockers, 4 majors, 3 minors, none in a gate, law or quota. All [answered](study-answers.md) in cleverly-tmle d41222c4. Only that commit is checked before the pilot, without a third full reading.
- 2026-12-31: a [last check](study-last-check.md) cleared cleverly-tmle d41222c4, and the 8 pilot shards run there.
- 2026-12-31: one pilot draw of I8 [failed](pilot-failed-draw.md) in the study's second calculation. The library was right. The comparison is repaired in 477fd17a, and the reading of the pilot is fixed before its tables.
- 2026-12-31: the [audit](audit-result.md) of the registered studies is clear: 300,910 draws, no verdict turns, the ordinary stop reads .85% against 1%.
- 2026-12-31: the [pilot](pilot-result.md) passes every gate with a probability of .9993 for the whole study, but reads `stop` by a start rule that can't hold for a control. Plan rev 12 amends that rule. An independent reading decides.
- 2026-12-31: main is merged into the branch (cleverly-tmle 7d548cbf). Main now fits features in any unit, and there the rule's ratio moved with the unit of a blip's feature. Repaired with a test. The first 50 pilot pairs of each of the 20 streams are identical in every value before and after the merge.
- 2026-12-31: [independent reading of the pilot](pilot-reading.md): 1 blocker, 2 majors, 2 minors. The numbers, the amended rule, the audit and the repair in the merge hold. The run's limits differed from the plan, and the study's second calculation could still stop a valid draw. All [answered](pilot-answers.md) in cleverly-tmle 11bdbb20 and here. Only the repairs are read before the run.
- 2026-12-31: [reading of the repairs](repairs-reading.md): 2 blockers on the run script, 1 major, 1 minor. The five earlier findings are closed or partly closed. The rest is [answered](repairs-answers.md): the script survives an interruption, and the rounding shortcut of the library stays, with a bound in the plan. No library line changed, so the run starts on this row's own check, in cleverly-tmle ba043e62.
- 2026-12-31: the declared run started. Shards 2 and 6 stopped at a [failed draw of Rare](rare-failures.md), the stream without a gate. The cause is separation in the data, expected in .5% of its draws. The script now records these and goes on. Nothing else moves.
