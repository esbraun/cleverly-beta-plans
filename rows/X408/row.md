---
priority: S3
title: [Withhold the total incidence when every follower fails, tested with seeded learners](scope.md)
status: final test passed, pull request next; statistical
owner: local builds (plan)
next: the cleverly-tmle pull request from claude/project-thread-a6sggz (041d4896), green CI, merge, close the row
---

## Log

- 2026-12-30: X408 opened. It takes over from X350, which closed with a documented limit.
- 2026-12-31: claimed for the plan.
- 2026-12-30: Rev 1 ready for independent review against f692d5fe. Reserved test undrawn.
- 2026-12-31: independent plan review: 0 blockers, 4 majors (intercept and slope working model, static hazard total, chance misses in part A, one processor type for part B), 4 minors. Not yet checked by the plan's author.

- 2026-12-30: [All eight findings checked](independent-plan-review-check.md). Rev 2 ready for implementation on 65054849. Reserved stream untouched.
- 2026-12-31: second independent reading. The eight findings are closed. Two new majors (false total under log and logit links, a table limit that a correct build would miss) and one minor, all repaired in rev 3 by the reviewer.
- 2026-12-31: [built](build-report.md) as codex/x408 at d0b9d0d0 (the table fix is its own commit, 4ec8bde8). 917 comparisons with the base: 66 expected status changes, no other difference. The reserved seed is not drawn. Open: does "finite" in section 4 B1 cover an infinite Satterthwaite limit and a withheld interval? Main now conflicts in three files.
- 2026-12-31: [independent build review](independent-review.md): 0 blockers, 1 major, 1 minor, both in the harness, none in the library. A total with a spread of exactly 0 has no p-value on main, and the harness stopped there, so a correct build would have failed. Repaired, and rehearsed at full size on development seeds. Merged with main as 041d4896 (table commit 3992d44c). Repair runs of the builder: 0. The question on section 4 B1 is settled in plan rev 4.
- 2026-12-31: [independent reading](reading-of-review-changes.md) of the merge and the harness repair: the merge is clear. 1 blocker (a changed p-value passes when the point moves by a rounding step) and 1 major (an infinite effective df stops a correct result), both in the harness, both older than the repair and both missed by the build review. The reviewer agrees with both. The minor, a private reason lost when a withheld result is transformed later, stays as it is: main does the same for every withheld derived result, and nothing public changes. The library commit 041d4896 stands.
- 2026-12-31: [harness repair](harness-repair-report.md) by the builder in two runs, e999d218. The reviewer ruled on displayed numbers: at most 1e-9, and only when point or spread moved. Reviewed: 0/0/0. Full-size rehearsal on Linux with development seeds: 288,000 decisions and 460 triples agree, every gap 0. The controls reject all 121 defects. The plan names the three commits.
- 2026-12-31: [final test](final-result.md) passed, one run: 288,000 decisions and 460 samples in three runs each, no difference. The hold is lifted.
- 2026-12-31: closed. cleverly-tmle PR 1395 merged (dd57b243), every CI job green. What stays open is in the roadmap under F31: an interval for the missing survival chance, and calibration when one survivor or one early event keeps an interval.
