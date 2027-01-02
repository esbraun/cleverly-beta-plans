---
priority: S1
title: [Cover the exact change of the PAF when few responders share one outcome](scope.md)
status: built and reviewed, study assigned to Google; statistical
owner: local builds (build)
next: run the [study](runner-brief-paf.md) on 4a5594c1, then the pull request
---

## Log

- 2027-01-01: X424 opened by the independent plan review of X399.
- 2027-01-01: [plan rev 1](plan.md) written. Both means move together for each group of responders, and the PAF is recomputed. It asks for S2 by guide/cautions.md section 4, because the observed coverage is above .90. The reviewer decides, and S1 stays until then.
- 2027-01-01: [independent plan review](independent-plan-review.md): 1 blocker, 1 major, 4 minors. Skipping a direction where the denominator reaches 0 leaves supported intervals that cover .884. One formula repairs it. Priority stays S1. Main covers .600 at that law. No label change first. X426 opened.
- 2027-01-01: [challenge checked](independent-plan-review-check.md). Confirmed B1 skipped direction and M1 missing extrap study cell. [Rev 2](plan.md) changes the rule and awaits a second reading. Google estimate .637 CPU-hours.
- 2027-01-01: [second reading](independent-plan-review-rev2.md): plan rev 2 and its study design cleared, 0 blockers, 0 majors, 2 minors. It ships without the clustered fits, which are now X428.
- 2027-01-01: the clearance of rev 2 is [withdrawn](independent-plan-review-rev2-withdrawn.md): the formula removes the initial prediction where the reported mean holds the targeted one. With 5 folds it covers .840 at `extrap`. A tested repair covers .962. The build was stopped.
- 2027-01-01: [Plan rev 3](plan.md) ([report](amendment-report-3.md)) takes the fitted part from the two targeted solves. With five folds extrap covers 481 of 500 (main 298). Eric chose to amend once more instead of withholding the interval. Weak places it names: no responder with unequal weights 39 of 46, and one responder of each outcome under a wrong outcome model 0 of 6.
- 2027-01-01: [fourth reading](independent-plan-review-rev3.md): plan rev 3 and its study design cleared, 0 blockers, 0 majors, 4 minors. B2 is closed. Ordinary fits with continuous covariates keep their intervals.
- 2027-01-01: [Built](build-report.md) on main 3fc04a60, branch codex/x424 at 12affa5e. X426, X399 and X428 build on it. The review so far: right numbers, but slow with many rows; a faster form of the two helpers follows.
- 2027-01-02: [independent review](independent-review.md) of the build: no blocker, 1 major (slow with rare events), 2 minors. The repair needed a second one (2 majors, 1 minor: a sum over folds, memory, a missing source), now clear. The limits never changed.
