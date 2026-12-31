---
priority: S3
title: [A declared node bound can make a jackknife or refitted replicate standard error too small](scope.md)
status: build and repair reviewed; pull request open
owner: local builds (build), cleverly-tmle branch codex/x393
next: merge the cleverly-tmle pull request on green CI, then close the row
---

## Log

- 2026-12-30: X393 opened from the challenge of X369's plan and ranked S3: a silent wrong share of a standard error, so far seen only with a small step bound and few iterations.
- 2026-12-30: claimed for the plan.
- 2026-12-30: stopped before plan. A whole-refit failure removes five other-arm intervals in 30 default rare-event fits. See [evidence](evidence.md).
- 2026-12-30: the rule "a refit whose score is within its own tolerance counts" failed: with `sample_size` and one short step all 16 refits pass and the standard error is 4.34% too small. A third rule is written down and not tested.
- 2026-12-30: claimed again for the plan, by a fresh planner.
- 2026-12-30: [plan](plan-rev1.md) rev 1, on a fourth rule: every refit solves its targeting with the default controls, and a replicate design centres at one more such refit. Limits declared first and all met: 648 default fits equal in every bit, limited fits get the standard error of the default fit (main −25% to +130%). A refit that stays open fails. It replaces item 3.5 of X369, whose 61 fixed-arm intervals all stay.
- 2026-12-30: the independent review of rev 1 says stop, 2 blockers, both [confirmed](independent-plan-review-check.md). The rule is dropped: the standard error must describe the reported estimate. A smaller rule, withhold on an open refit, takes mostly sound intervals (2,802 of 3,334), and the unsound ones all come from full fits that already warn. The row closes with a documented limit, cleverly-tmle PR #1375.
- 2026-12-30: the line above is wrong. The review of PR 1375 found a silent case that fails: a declared node bound that excludes the data of some refits. The standard error is a third too short, and coverage falls to .733, .613 and .424 in three cells with a converged full fit. The refits cause it, as the same bound does no harm where all refits converge. [Plan](plan-rev2.md) rev 2 counts such a refit as failed. It changes only fits with `node_bounds=` and a refit variance.
- 2026-12-30: X369's check adds two facts to rev 2, before its challenge: the joined fold solve hides an exclusion in a later fold (now item 0 of the build), and with fitted policies the rule takes 437 intervals that were sound as groups (stated in section 2).
- 2026-12-30: the [second independent review](independent-plan-review-2.md) stops rev 2: 1 blocker (averaged horizons), 5 majors, 3 minors, [confirmed](independent-plan-review-2-check.md) by running its scripts. The challenge of the plan found all of them. After two stops the plan is not amended. The limit goes into the docs with its measured coverage (cleverly-tmle PR 1375), and the row stays open at S3 for a fresh plan.
- 2026-12-30: the documented limit is on cleverly-tmle main (PR 1375, 9a4ef451).
- 2026-12-31: claimed for the plan.
- 2026-12-30 (local) · [Rev 3](plan.md) keeps all intervals and warns once about returned variance refits. Main f692d5fe reproduced both silent examples. The registry screen and timed smoke found no study to rerun.
- 2026-12-31: the [third independent review](independent-plan-review-3.md) clears rev 3: 0 blockers, 0 majors, 4 minors. In 510 fits on other settings the warning came in 79 fits that are silent today, and 76 of them had a shortened standard error. It gives the same alerts on X369's branch.
- 2026-12-31: [built](build-report.md) as codex/x393 at 2189f0ed. One `DataWarning` per variance calculation when refits with `node_bounds` return without converging. No number moved in 74 compared records, and no study needs a rerun. Its 17 failed tests fail on the base too. For the review: the warning lists every bound that applies, so a long walk gives a long message.
- 2026-12-31: [independent review](independent-review.md) of the build at 2189f0ed: 0 blockers, 0 majors, 4 minors, repaired in f3b98af6.
- 2026-12-31: the reading of f3b98af6 clears it: 0 blockers, 0 majors, 2 minors (wording at eleven bounds; tests that could not tell the horizon from the bound's time). Both closed in text and tests. Hold lifted.
