---
priority: S2
title: [Decide whether the learned rule's value needs a label for unsettled fold rules](scope.md)
status: merged
owner: thread "Build learned-rule interval repair [X332]"
next: none
---

## Log

- 2026-12-25: X332 opened.
- 2026-12-25: claimed for the plan and the plan review. The change is statistical: early challenge trial, row 4 of 5.
- 2026-12-25: triage: real, S2. The miss is variance, not bias: the reported variance leaves out the covariance between folds.
- 2026-12-25: [plan](plan.md) rev 1: estimate that covariance from fits without each pair of folds and add it. Coverage at laws with no or small effects goes from .83-.90 to .93-.94. The label is section 2b alone. X335 opened for learned regimens.
- 2026-12-25: [plan review](plan-review.md) of rev 1: 1 blocker, 8 majors, 7 smaller. The repair holds. Plan rev 2 answers all; new pilot of the shipped term with 40,000 to 64,000 draws at the three deciding laws.
- 2026-12-25: agreed with X331's threads that X332 merges first and X331's study waits for it.
- 2026-12-25: [repeat review](plan-review-rev2.md) of rev 2: no blocker, 3 majors, 5 smaller, all in how other parts of the package read the new SE (frozen rules without folds, the subset refutation, `contrast()` at SE 0). Plan rev 3 answers all.
- 2026-12-25: [read of rev 3's fixes](plan-review-rev3.md): 1 major, 3 minors, 1 nit. Plan rev 4 answers all; the plan has passed its own review.
- 2026-12-25: X331's code is ready on cleverly-tmle branch `claude/project-thread-bfil0o` and waits for this row to merge. Its field on `ParameterEstimate` is `regret`. Its inventory of construction sites is `test_every_construction_site_carries_the_allowance_or_says_why_not` in `tests/unit/test_optimal_rule_regret.py` (lists `WAIVED` and `CARRIED`): reuse it here. Tell X331's owner when X332 is on main, so that its study can start.
- 2026-12-25: [independent challenge](independent-plan-review.md) of rev 4 and its [check](independent-plan-review-check.md): 1 blocker (section 2b's claim about which learners still miss is false), 4 majors, the rest minor. The repair stands. No library code before these are closed.
- 2026-12-25: plan rev 5 answers the check. The first label card was withdrawn, because it rested on the false claim, and the owner is asked again. The recommendation is now `experimental` at every fit.
- 2026-12-25: [read of rev 5's fixes](plan-review-rev5.md): 1 major, 6 minors, 4 nits, all text. Plan rev 6 answers all. The plan phase is done.
- 2026-12-25: claimed for the implementation. Code of plan sections 3 and 4 without the label is on cleverly-tmle branch `claude/project-thread-pzqu72` at `094b7d7f`. No PR yet.
- 2026-12-25: [implementation review](implementation-review.md): 1 blocker (a clustered, weighted, stacked fit lost its variance on the clusters' weight), 1 major, 6 minor. [Re-read of the fixes](implementation-review-rev2.md): closed; 1 more major (the direct stacked contrast gave its interval the learned mean's variance without the term) and 2 minor. All are fixed at `78037984`, the last major with the fix that the re-read had tried, and each has a test that fails without it.
- 2026-12-25: waiting for independent review of `78037984` against merge base `9d282be4`.
- 2026-12-25: the study `learned-rule-fold-covariance` is written; a declared run is refused until it is sized. [Design review](study-design-review.md): no blocker, 3 should-fix, all answered. Its [sizing pilot](pilot-brief.md) needs four cloud runners.
- 2026-12-25: Independent review of the change (`9d282be4...78037984`) and its check landed ([check](independent-review-check.md)). One blocker to fix before the merge (B2 with M2): small fits that ran before stop when a pair of folds cannot be fitted. The covariance itself is right. No repeat is needed.
- 2026-12-25: [independent review](independent-review.md) and its [check](independent-review-check.md): 1 blocker (small fits that ran before stopped when a pair of folds could not teach a rule), the rest minor. All fixed at `dc097133`. The review asks for no repeat.
- 2026-12-25: the owner chose `experimental` at every learned-rule fit, in sample included (plan section 2b, option (a)).
- 2026-12-25: the [sizing pilot](pilot-brief.md) is in: 633,500 fits, none failed, and every gated coverage is between .930 and .957. The study is sized at 432,000 fits, which gives all gated cells together a chance of .90 or more. [Study brief](study-brief.md): `98b6dd88`, six runners, about 11 hours each. The library labels every learned-rule fit `experimental`.
- 2026-12-28: the study `learned-rule-fold-covariance` is in: 434,000 fits, none failed. The primary (coverage .936) and all 47 cells with a verdict pass, so the term ships. Where the rules do not settle the gated cells cover .930 to .947, against .832 to .902 without the term. Main-terms and BIC outcome models still miss (as low as .862 and .885), as reported cells. [Claims review and its repeat](study-claims-review.md): 0 blockers, 3 majors, all text, all fixed.
- 2026-12-28: [independent review of the support label](independent-label-review.md) at 5af1a8ba and its [check](independent-label-review-check.md): 0 blockers, 0 majors, 2 minors (text of the comparator's reason, and a docstring). The label holds on every fit tried. The merge can go once the two texts are corrected; no repeat.
- 2026-12-28: merged as cleverly-tmle PR 1340 (`58e878ae`), every job of the full CI profile green. The interval adds the covariance between folds; every fit of the learned rule's own value and its contrasts reads `experimental`. Left as reported: main-terms and BIC outcome models still cover as low as .862 and .885 where the rules do not settle. X331 and X335 can start from main.
