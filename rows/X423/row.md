---
priority: S3
title: [Ignore rows of weight 0 in DR-TMLE's stop and the Riesz dictionary](scope.md)
status: built on X421, waiting for independent review; statistical
owner: local builds (build)
next: independent review of branch codex/x423 at 4776791c; merges after X421
---

## Log

- 2027-01-01: X423 opened from the amendment of X415's plan.
- 2027-01-01: [Plan rev 1](plan.md): one mask for the stop of DR-TMLE, the ranks of DirectRiesz and the penalty. 60 added rows of weight 0 then move nothing.
- 2027-01-01: [independent review](independent-plan-review.md): 0 blockers, 1 major, 2 minors. The rule stands. Ordinary TMLE under a declared stopping rule has the same fault, up to .017 SE, so the mask goes into the shared stopping context.
- 2027-01-02: [Built](build-report.md), branch codex/x423 at 4776791c on X421. Fits with positive weights only are equal in 37 digests.
