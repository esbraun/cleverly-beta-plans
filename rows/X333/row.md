---
priority: S2
title: [Fold-targeted projection when a fold holds no row of a feature](scope.md)
status: merged, cleverly-tmle PRs 1344 and 1356
owner: thread "Build rare-feature fix for working models"
next: none
---

## Log

- 2026-12-25: X333 opened, found by the X319 reviews.
- 2026-12-27: triage at cleverly-tmle `0c2e4d0b`: real, S3. An unhelpful error, never a wrong number. Not statistical while the row only refuses ([scope.md](scope.md), Triage).
- 2026-12-27: claimed.
- 2026-12-28: the plan review found that `TMLE(msm=)` with a term carried only by rows of weight 0 reports arbitrary coefficients, a wrong number. The same check refuses it, so the row fixes both.
- 2026-12-28: direction changed from refusing to reporting the estimate without the singular fold's own values. The coordinator chose it on the thread's recommendation. Eric was asked, has not answered, and has not approved it; he can choose the refusal until the code merges. The row is now statistical (plan rev 3).
- 2026-12-28: the triage line "never a wrong number" is wrong. `TMLE(msm=)` with an arm-by-feature term depends on the coding of the feature under fold targeting when a fold holds it in one arm only, and at any targeting when only rows of weight 0 carry the feature.
- 2026-12-28: plan review of rev 3: 5 majors, all adopted in rev 4. The refusal of an unidentified update now also covers pooled and in-sample fits, which report coding-dependent numbers today. X351 opened for the one-step walk.
- 2026-12-28: independent challenge of plan rev 4 ([report](independent-plan-review.md)) and [its check](independent-plan-review-check.md): 0 blockers, 2 majors, 6 minors, by the check's severity. Majors found by the challenge: the bootstrap interval after R2 drops most replicates (M3), and C-TMLE and DR-TMLE left out although the default scheme reports coding-dependent numbers there (M4). No registered study draw is refused. The direction is still open.
- 2026-12-28: plan rev 5 answers the check. Eric was asked again for the direction and has not answered.
- 2026-12-28: [repeat](independent-plan-review-repeat.md) on rev 5 and its [check](independent-plan-review-repeat-check.md): 0 blockers, 2 majors, 3 minors, all found by the repeat. Both majors are in R5: resamples that lost the feature are not counted, and a derived estimate shows the withheld interval.
- 2026-12-28: plan rev 6 writes in the five points of [the check of the repeat](independent-plan-review-repeat-check.md). The plan phase is done.
- 2026-12-28: claimed for implementation. Rank raised from S3 to S2 by the audit's own scale: default-scheme fits report a wrong number (one `DRTMLE` fit gave 33.89 or -0.18 by the coding of the feature alone), and the label reads `experimental`, not `supported`. X351 has the same rank for the same reason. The S3 of the triage rested on "never a wrong number", which the plan reviews disproved.
- 2026-12-28: R2, R3, R5 and R6 built and pushed at `e10062d36b03`. The implementation review and the independent review are due; the second should read the bootstrap accounting (R5).
- 2026-12-28: [implementation review](implementation-review.md) at `e10062d36b03`: 1 blocker, 3 majors, 3 minors, all fixed at `f7f3e0afcec0`. The blocker: rank failures of a conditional contrast inside a stratum were not counted for R5, so a stratified fit showed an interval the rule withholds. A repeat review of the fixes is due.
- 2026-12-28: [independent review](independent-review.md) of the first part and its [check](independent-review-check.md) at `f7f3e0af`: 1 blocker, closed there, 1 major, 3 minors. The blocker is the one the implementation review found as well. The major was found by the independent review of the finished change and is open: under fold targeting the failure of a fold's own report counts as a lost working model, and withholds an interval that the plan's R5 does not cover. The hold stays for the repeat on that fix.
- 2026-12-28: the open major and two minors of [the check](independent-review-check.md) are fixed at `99c12bd271e9` with its tried patch. The repeat that reads finding 2 and clears the hold is due.
- 2026-12-28: [repeat of the independent review](independent-review-repeat.md) at `99c12bd2` and its [check](independent-review-repeat-check.md): 1 major. The fix of finding 2 also stopped counting a stratum that the model's own rank check refuses. A tested patch is in `evidence-review/stratum_count.patch`. The hold stays until it is on the branch.
- 2026-12-28: hold cleared. The commit `99c12bd2..56342e9b` was read against `evidence-review/stratum_count.patch` and is the same.
- 2026-12-28: Eric chose the direction on a card: "Report, leave out that fold's values". R1 and R4 of plan rev 6 can be built, and merged after their reviews.
- 2026-12-28: R1 and R4 built and tested on top of `56342e9b77fa` (a patch, since pushed). They are pushed after PR 1344 merges.
- 2026-12-28: implementation review of the second part ([report](implementation-review-part2.md), [repeat](implementation-review-part2-r2.md)): 1 blocker and 2 majors, all closed. It found a fault on main outside this row, opened as X366.
- 2026-12-28: cleverly-tmle 1343 merged; main taken into PR 1344 at `2b5d3a921751`. The second part is rebased on that commit.
- 2026-12-28: first part (R2, R3, R5, R6) merged as cleverly-tmle PR 1344, `df2ab600c6d9`. The second part is pushed at `390cb8f355e0` and waits for its independent review.
- 2026-12-28: main with X351 (PR 1349) taken in at `1c5290060b3f`. `Submodel.singular` now acts only in the default Newton solve; the other solvers whiten the columns. A fold without the feature gives the same estimate at four codings under 11 solver options and four scales (at most 4e-11 standard errors).
- 2026-12-28: [independent review of the second part](independent-part2.md) and its [check](independent-part2-check.md) at `1c5290060b3f`: 0 blockers, 2 majors, 4 minors. Both majors were found by the independent review of the finished change: with a fold whose modifier barely varies, the default solve and the log-ratio loop drop a direction the rows do identify, and the slope reads the coding. The author's patch closes both. The hold stays for its repeat.
- 2026-12-28: both majors of [the check](independent-part2-check.md) fixed at `41be5c578656` with the author's patch, their tests, the test of finding 4, one wording for the warning, and the texts. A repeat on that commit is due.
- 2026-12-28: [repeat](independent-part2-repeat.md) of the fix `41be5c57`, [checked](independent-part2-repeat-check.md): 0 blockers, 0 majors, 2 minors. One patch closes them. The row's session deletes the hold when the branch has it unchanged; no further repeat.
- 2026-12-28: [part2-repeat.patch](evidence-review/part2-repeat.patch) taken unchanged at `c1208ed3c0fa`. [The check of the repeat](independent-part2-repeat-check.md) asks for no further repeat, so the hold is cleared.
- 2026-12-28: second part (R1, R4) merged as cleverly-tmle PR 1356, `635c98ffc23b`. Two remainders have their own rows: X356 (`DRTMLE` reads the coding of a modifier) and X366 (a validation fold of weight 0 in a fit without a working model).
