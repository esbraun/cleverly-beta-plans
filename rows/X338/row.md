---
priority: S2
title: [Withhold working-model and blip coefficients whose cumulative bound clips](scope.md)
status: built and reviewed (cleverly-tmle PR 1377), audit clear, the declared run passes, the registration is read and answered
owner: local builds (build)
next: full CI at cleverly-tmle 55f68a92, then the merge and X54's rerun
---

## Log

- 2026-12-25: X338 opened, found by the review of X54's S-l3 record.
- 2026-12-25 to 12-30: plan revisions 1 to 11 with their reviews, the build probes and the readings of the study and audit script: [progress.md](progress.md#log-until-2026-12-30).
- 2026-12-30: Eric accepts the lost intervals at the default bound (decision card, 17:17Z). The hold is lifted. X380 is merged.
- 2026-12-30: built from rev 10 ([report](build-report.md)). All 472 compared points, curves and spreads equal main, and 60 mutations fail their checks. The build probes run next, C4 first. One question for the review: the order of the estimated-weight status, which no admitted coefficient reaches.
- 2026-12-30: [review of the finished change](independent-review.md): the change is right, 0 blockers, 1 major (six planted faults passed the tests), 2 minors, all repaired by the reviewer in tests and in the audit script. The open question is settled: a truncation refusal wins over the estimated-weight status, which shows its interval.
- 2026-12-31: [second reading of the study](study-reading-2.md): 2 blockers, 4 majors, 3 minors, none in a gate, law or quota. All [answered](study-answers.md) in cleverly-tmle d41222c4. Only that commit is checked before the pilot, without a third full reading.
- 2026-12-31: a [last check](study-last-check.md) cleared cleverly-tmle d41222c4, and the 8 pilot shards run there.
- 2026-12-31: one pilot draw of I8 [failed](pilot-failed-draw.md) in the study's second calculation. The library was right. The comparison is repaired in 477fd17a, and the reading of the pilot is fixed before its tables.
- 2026-12-31: the [audit](audit-result.md) of the registered studies is clear: 300,910 draws, no verdict turns, the ordinary stop reads .85% against 1%.
- 2026-12-31: the [pilot](pilot-result.md) passes every gate with a probability of .9993 for the whole study, but reads `stop` by a start rule that can't hold for a control. Plan rev 12 amends that rule. An independent reading decides.
- 2026-12-31: main is merged into the branch (cleverly-tmle 7d548cbf). Main now fits features in any unit, and there the rule's ratio moved with the unit of a blip's feature. Repaired with a test. The first 50 pilot pairs of each of the 20 streams are identical in every value before and after the merge.
- 2026-12-31: [independent reading of the pilot](pilot-reading.md): 1 blocker, 2 majors, 2 minors. The numbers, the amended rule, the audit and the repair in the merge hold. The run's limits differed from the plan, and the study's second calculation could still stop a valid draw. All [answered](pilot-answers.md) in cleverly-tmle 11bdbb20 and here. Only the repairs are read before the run.
- 2026-12-31: [reading of the repairs](repairs-reading.md): 2 blockers on the run script, 1 major, 1 minor. The five earlier findings are closed or partly closed. The rest is [answered](repairs-answers.md): the script survives an interruption, and the rounding shortcut of the library stays, with a bound in the plan. No library line changed, so the run starts on this row's own check, in cleverly-tmle ba043e62.
- 2026-12-31: the declared run started. Shards 2 and 6 stopped at failed draws of Rare, the stream without a gate. An [amendment](rare-failures.md), written before any result was read, says which fits may fail and how each counts: 21 named draws of Rare, none in a stream with a gate. An [independent reading](rare-reading.md) clears it, with 2 minors, both answered there.
- 2026-12-31: [the declared run](run-result.md) is complete: 416,000 pairs, 133 CPU-hours, all 58 gates pass, 21 failed draws, all named in advance. The study is registered on today's main in cleverly-tmle a660306b. An independent reading of the registration comes before the full CI.
- 2026-12-31: [reading of the registration](registration-reading.md): 0 blockers, 5 majors, 4 minors, in texts and one test. All [answered](registration-answers.md) in cleverly-tmle 55f68a92. The hold is lifted for the full CI. A named warning for intervals that a small reach keeps goes to X413.
