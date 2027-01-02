---
title: [Give a yes/no mean a wider interval when a treatment level shows one outcome value](scope.md)
status: merged in cleverly-tmle PR 1423; statistical
owner: local builds (build)
next: none
---

## Log

- 2026-12-30: X387 opened from question 1 of the X385 plan, by the coordinator's choice.
- 2027-01-01: claimed for the plan.
- 2027-01-01: [Plan rev 1](plan.md): a yes/no mean gets its interval back when one level at the last visit shows one outcome, widened by the larger of two bounds. In the four-follower law the covered mass goes from .622 to .984.
- 2027-01-01: [independent plan review](independent-plan-review.md): amend, 0 blockers, 3 majors, 4 minors. The allowance ignores the number of followers, so an interval of length .97 stays .97 at 10,000 people. A limit by the count covers as well at length .017. Two visits leave out the share of people (.869 covered, 1.000 with it), and the study cannot fail for either. Event curves get a row of their own, [X431](../X431/scope.md).
- 2027-01-01: [Plan rev 2](plan.md) ([report](amendment-report.md)) takes in all findings: the allowance follows the follower count and the plan's mass, at one and two visits.
- 2027-01-01: [second reading](independent-plan-review-rev2.md): clear, 0 blockers, 0 majors, 1 minor. Every study cell was tried on 200 to 500 spare draws and passes its gate with room. The study reads the finished change, so it runs after the build and its review.
- 2027-01-02: [Built](build-report.md) in two commits, branch codex/x387 at 76cb648d. X413 changes eight of the same functions, so the second to merge needs a join.
- 2027-01-02: [build](build-report.md) at 76cb648d.
- 2027-01-02: [independent review of the build](independent-review.md): 0 blockers, 1 major, 0 minors. A restored one-visit mean had lost the correction and the caution for a sparse arm; repaired in a4184d40, which waits for a reading. No registered cell moves.
- 2027-01-02: reading of a4184d40: clear for the study, 2 minors, repaired by the builder in 0c344834. The reviewer read that commit: clear, 71 tests pass and 480 estimates equal those of a4184d40.
- 2027-01-02: the study stopped at cell 1, index 1331, with 14,198 of 16,032 draws done and no gate read. All nine treated followers had no event and every untreated person above the cutoff had one, so the targeting step has no finite solution and the library rightly withholds the interval. That is .0007 of the samples ([count](independent-review/withheld.py)), so 2,000 draws meet it three times in four. The design review missed it. In 17a05105 such a sample counts as a miss at length 1. Laws, seeds, gates and counts stay.
- 2027-01-02: reading of 17a05105: 1 major, 1 minor. A miss is the right count, but the driver took every withheld interval for one. 5a5e1d21 takes only the separated sample of cell 1, allows at most six, and stops on any other. Joint power .979.
- 2027-01-02: the second study run passes every gate ([readings](evidence/study/read.log)). The interval covers .985 to 1.000 in the six laws, at 1.2 to 3.5 times the ordinary length. The reviewer's own merge gives the same numbers. Registered in 8bdcfb2e with the X385 branch merged in; the documentation builds.
- 2027-01-02: CI on PR 1423 found two faults that the targeted tests had missed. A result with the new `bytes` field had no exact key in the assessment cache, so its answers were not reused; f5c1ebb8 adds the key (read: clear). A test on main broke with scikit-learn 1.10; d8ead7d7 spells the test learners through the library's helper.
- 2027-01-02: main joined after PRs 1421, 1424 and 1422, each in the same functions. The same 59 of 480 estimates move after each join.
- 2027-01-02: merged as fb065b9a (cleverly-tmle PR 1423), every check green. Event curves follow in X431.
