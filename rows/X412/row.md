---
priority: S1.1
title: [Check an interval on data simulated from the user's own fit](scope.md)
status: built whole, waits for review; the screen is written and not run; statistical, first of the three rows for cautions
owner: Plan interval check on own data (plan), local builds (build)
next: independent review of cleverly-tmle `codex/x412` at 8d5cf77d ([report](build-report.md)), the design of the screen first; then its run ([brief](runner-brief.md)), its reading and the pull request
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
- 2026-12-31: the screen and the docs are [built](build-report.md) at 8d5cf77d. The code of steps 1 and 2 agrees with rev 4 as it was. The screen needs about 21 CPU-hours, by a rough smoke test.
