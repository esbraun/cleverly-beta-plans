---
priority: S2
title: [A direct retarget drops the sparse-arm correction and label](scope.md)
status: built, waiting for independent review; statistical
owner: local builds (build)
next: independent review of branch codex/x427 at 529c41f9
---

## Log

- 2027-01-01: X427 opened from the review of X374's build. Same on main `f53face3` and on X385's head `91b14ccb`.
- 2027-01-01: [independent review](independent-plan-review.md) of rev 1: amend, then implement; 0 blockers, 1 major, 4 minors. The rule stands and can ship before X413. Major: a derivative C-TMLE retargeted without its partner would read `supported`.
- 2027-01-01: [Plan rev 2](plan.md) ([report](amendment-report.md)) closes the major and two more ways in which a direct retarget could wrongly read `supported`.
- 2027-01-01: [Second reading](independent-plan-review-repeat.md) of rev 2: clear; 0 blockers, 0 majors, 2 minors for the build.
- 2027-01-01: [Built](build-report.md) on main 3fc04a60, branch codex/x427.
