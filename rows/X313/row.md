---
order: 298
priority: S3
title: [Soften the df hold at the arm count floor](scope.md)
status: S3, plan phase; found by X151-F18 step 7; owns the 0.2.12 exception and the held rerun of few_cluster_point_estimands
owner: thread "Plan narrower few-cluster intervals [X313]"
next: Derive a degrees-of-freedom rule that is continuous at the count floor.
---

## Log

- 2026-12-22: opened from X151-F18 step 7, with Eric's exception for 0.2.12.
- 2026-12-23: took over the held rerun of `few_cluster_point_estimands` from X151 (`rerun-fcpe/`). Its ledger owner in cleverly-tmle is `X313-few-cluster-width`.
- 2026-12-23: Claimed for the plan phase.
