---
priority: S3
title: [Give a restricted mean difference the same interval in any time unit](scope.md)
status: merged, cleverly-tmle PR 1416; statistical
owner: local builds (build)
next: none
---

## Log

- 2026-12-30: X404 opened from the independent review of X394's build.
- 2027-01-01: claimed for the plan.
- 2027-01-01: [plan rev 1](plan.md) written ([report](plan-report.md)): the unit of time moves the limits in 60 of 60 ordinary comparisons; no study moves.
- 2027-01-01: [independent review](independent-plan-review.md) of rev 1: the rule is right; one major, the repair needs one factor on the difference and not a second record ([tested patch](review/one-factor.patch)).
- 2027-01-01: [plan rev 2](plan.md) uses one private factor on the difference, as the review asks. It builds on the repair of `interval_reference`, which merges first: without it shared rows add their variance twice.
- 2027-01-01: [second review](independent-plan-review-2.md) clears rev 2: 0 blockers, 0 majors. The unit variance is kept once and not rebuilt at each read ([tested patch](review/one-factor-2.patch)).
- 2027-01-01: [Built](build-report.md), joined with main 3fc04a60, branch codex/x404 at 7a7d062f.
- 2027-01-02: [review of the build](independent-review.md): 0 blockers, 0 majors, 0 minors. Merged as cleverly-tmle PR 1416 (8c0a110b), every CI job green. No study was needed.
