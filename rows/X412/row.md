---
priority: S1.1
title: [Check an interval on data simulated from the user's own fit](scope.md)
status: merged, cleverly-tmle PR 1398 (ab7b9df6)
owner: Plan interval check on own data (plan), local builds (build)
next: nothing
---

## Log

- 2026-12-31: X412 opened.
- 2026-12-31: claimed for its plan.
- 2026-12-31: [plan rev 1](plan.md) written, with a prototype that finds six known failing laws. Waiting for independent review.
- 2026-12-31: the [challenge](independent-plan-review.md) found 2 blockers, 7 majors and 3 minors, and the [check](independent-plan-review-check.md) confirmed all. Confirmed blockers: a refit loses declared treatment probabilities; populations that cannot exist for bounded outcomes. Confirmed majors, all found by the challenge: the screen could reward a wrong table; a stratum with one treated person stops the check; the group rule skipped sets of people; predictions that differ by fold act as a confounder; ratios without a true value; one arm at a time misses a bias in a comparison; the limits of a mean are no limits.
- 2026-12-31: plan rev 2. The first version covers yes/no outcomes without strata, with a simpler group rule. Waiting for round two.
- 2026-12-31: [round two](independent-plan-review-2.md) found no blocker, 4 majors and 2 minors, all confirmed by the [check](independent-plan-review-check.md). Confirmed majors, found by the challenge: the printed text claimed too much; ATT and ATC with zero weight were not refused; the screen could certify a wrong group; a difference outside the group stays hidden. Plan rev 3 takes the form the review says it would clear. The library's part of the zero weight is [X419](../X419/scope.md).
- 2026-12-31: the text comparison found three gaps in the screen of rev 3 and none in the rule or the call. Rev 4 closes them. The build of steps 1 and 2 may start from rev 3.
- 2026-12-31: plan rev 4 cleared by a last comparison of the texts. Steps 1 and 2 are [built](build-report.md) as `codex/x412` at 797dfede: 270 new tests, 23 mutations caught, no question about the rule.
- 2026-12-31: [review of steps 1 and 2](independent-review.md) at 797dfede: no blocker, 1 major (seven deliberate errors pass the tests; a patch of tests is attached), 3 minors. The rule agrees with a separate version on 871 estimates. The findings go to the builder with those of the screen and docs.
- 2026-12-31: the screen and the docs are [built](build-report.md) at 8d5cf77d. The code of steps 1 and 2 agrees with rev 4 as it was. The screen needs about 21 CPU-hours, by a rough smoke test.
- 2026-12-31: the [screen's design](design-review.md) is cleared to run at 8d5cf77d. The review of the docs adds 1 major (no results on the technical page yet) and 2 minors. The review found no blocker, so no hold is set.
- 2026-12-31: the seven findings are [repaired](build-report.md) at f1ec3921. Laws, seeds, thresholds and output of the check are unchanged, so the screen at 8d5cf77d stays valid.
- 2026-12-31: the repair at f1ec3921 is [read and clear](independent-review.md). The screen's result at 8d5cf77d will hold for it.
- 2026-12-31: run 1 of the screen at 8d5cf77d met every criterion: the three tables of part A agree with the separate program; low rows in 55 of 60 (0.4% of 6,000) and 60 of 60 (1% of 4,000) data sets; no alarm in 60 (200 rows) and 60 (ten folds).
- 2027-01-01: runs 2 and 3 of the screen met every criterion too, and the coverage table has all 22 laws (42,200 fits). Low rows in 415 of 420 data sets of the known failures, no alarm in 420 data sets of the ordinary laws.
- 2027-01-01: cleverly-tmle PR 1398 has the results on the technical page. CI found two gaps at 51d1253b, an undocumented set of parameters and a missing table row with its test; 393e084c and 711143f3 close them. Total for the row: no blocker, 2 majors, 5 minors, 1 repair run.
- 2027-01-01: the [reading](ci-reading.md) of three small commits for CI: clear.
- 2027-01-01: a third gap found by CI, a roadmap item passed by position, closed in eb4315d4. X352 and X395 taken in (930ce253). Fourteen data sets of the screen recomputed after that, three of the risk ratio among them, match the recorded ones in every count.
- 2027-01-01: [cleverly-tmle PR 1398](https://github.com/esbraun/cleverly-tmle/pull/1398) merged as `ab7b9df6`, CI green. Known limits, with numbers on the technical page: a sound interval can show a low row when almost nobody in a group was treated, and a difference that the outcome model misses outside the chosen group stays unseen.
