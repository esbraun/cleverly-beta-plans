# X338 progress

## Current state

- State: [plan.md](plan.md) rev 8 is final. The [last review](plan-review-7.md) found no blocker or major. No library code exists.
- Branches: none in cleverly-tmle. The plan cites code at `36e56a91` (main, after PR 1316).
- Open PRs: none in cleverly-tmle.
- Running jobs: none.
- Open decisions: none.
- X340's code is in main (PR 1329). It has a second condition, the omission reach, which plan rev 8 predates, so the plan needs a revision first. Read `_omission.py` and `with_omission_errors`. Main also has X355, whose status comes before the truncation status.
- Waits for: X54's S-l3 pull request in cleverly-tmle main. The S-l3 pull request is not PR 1318, which is S-l2 and comes first.
- Next step: in a fresh thread, take [plan.md](plan.md), section 8, step 2: check X340's interfaces, correct the anchors, repeat the first table of [results.md](evidence/results.md) on main, then the census. Then code and tests 1 to 16, the implementation review, and one independent review of the finished change before the pilot.

What a new reader could miss:

- $n$ belongs in the mean term of the ratio when it is written with standard deviations: $R=s(D)/\sqrt{s(D+O)^2+n\bar O^2}$.
- The ratio reads the first-order curve. A coefficient's `influence_curve` is the leverage-corrected one of X319.
- A blip's ratio must read the retention before its visit. From the visit's cells alone it is 1.00 where the interval covers .75.

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened, gap reproduced, plan written and reviewed four times. Row X340 came out of the second revision.
- 2026-12-25: X340 replaced the 5% line by a ratio of standard errors. This row follows it, so rev 4 needs a revision.
- 2026-12-25: rev 5: the ratio measured on coefficients and blips, with the retention in a blip's omitted curve.
- 2026-12-25: fifth review and rev 6.
- 2026-12-25: sixth review and rev 7.
- 2026-12-25: seventh review and rev 8. The plan phase is done.

## Log until 2026-12-30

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
- 2026-12-30: C4's build probe: reference 1,917 of 2,000, all caught, the interval at the bound 1,679. C4 keeps its size ([review](independent-review.md#c4-from-the-build-probes)).
- 2026-12-30: [review of the study's design](design-review.md): queue after fixes, 2 blockers, 6 should-fix. The declared run would pass with .994, but its pilot would stop it in three of four cases, and no code judges a run.
- 2026-12-30: [independent reading of the audit script](audit-script-reading.md): 3 blockers, 4 majors, all in the checkpoints, the forecast and one request key. All [repaired](audit-script-answers.md). The running audit goes on, because no restore was made and the base side had not started.
- 2026-12-30: the study is repaired after its design review (cleverly-tmle 3b2ab9d2): larger quotas and pilot at the same nulls, a pilot module with rules that decide, a sharded run with a verdict, and tables by reach and by coefficient. [Plan](plan.md) rev 11 records it. A shared test that held the old status of a clipped silent coefficient now reads the new rule (e7f08e4c).
- 2026-12-30: [independent reading of the study](study-reading.md): 2 blockers, 4 majors, 4 minors, none in a gate, law or quota. All [answered](study-answers.md) in cleverly-tmle 05dc4009. The pilot waits for a short reading of that commit.
