---
priority: S2
title: [Give sharded studies one tested runner](scope.md)
status: merged, PR 1415
owner: local builds (build)
next: merge PR 1415, then close the row
---

## Log

- 2026-12-31: X416 opened from an assessment of the workflow, which Eric adopted. Ranked S2 because it prevents wrong results in many rows, though none is wrong today. S1 and S2 repairs go first until the date in next.
- 2027-01-01: claimed for the plan.
- 2027-01-01: plan rev 1 and probes ready against tmle 30b94302. No plan commit requested. Waiting for independent challenge.
- 2027-01-01: [independent review](independent-plan-review.md) of plan rev 1: amend, then implement. 1 blocker (a lost fit can make an availability gate pass), 5 majors, 5 minors. No registered result on main found affected by the reader that counts a gap as a hit.
- 2027-01-01: [plan rev 2](plan.md) answers all findings of the review and reads withheld and lost draws as X405 does, by the same function.
- 2027-01-01: Second reading of the plan: rev 2 is clear and free to build, with three notes. It need not wait for X405.
- 2027-01-01: [Built](build-report.md) on main f53face3, branch codex/x416 at 69cd14d4. Its tests pass with the data of X395 and X353 present (125), so the row identities that the report leaves open hold. Its integer-pair helper doubles the one X405 adds: whichever merges second takes the other.
- 2027-01-01: [Independent review of the build](independent-review.md): 0 blockers, 4 majors, 5 minors. A loss after an interruption makes the run unreadable, only the machine type that ran the fits can merge, five wrong versions of the code pass the tests, and the guide text is missing.
- 2027-01-01: All nine findings of the review are repaired on codex/x416 at 2ec9914f. The text for guide/studies.md waits on plans branch codex/x416-repair-report (5959fc9c) and lands when the change merges.
- 2027-01-01: [Second reading](independent-review.md): the repair at 2ec9914f is clear. The pull request waits for X405 and the join of the two pair helpers.
- 2027-01-02: The join with X405 at 016fb3ab is clear. Opened cleverly-tmle PR 1415 with full-ci.
- 2027-01-02: cleverly-tmle PR 1415 merged as e42b1656 with its full CI run green on 016fb3ab in one pass. Findings, blocker/major/minor: plan 1/5/5, build 0/4/5, repair 0/0/0, join 0/0/0; one repair run. The text for guide/studies.md lands with this closing.
