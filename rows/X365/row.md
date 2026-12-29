---
priority: S3
title: [A jackknife fit with restricted means stops when one risk is withheld](scope.md)
status: claimed in [batch N](../../handoffs/batches/N.md)
owner: local builds
next: the build, from [the plan of batch N](../X363/batch-n-plan.md)
---

## Log

- 2026-12-28: X365 opened from X355's implementation review and ranked S3. With `cluster_variance="jackknife"`, a risk that is withheld for a parameter status such as `truncated_cumulative_plugin` gets no jackknife record. `restricted_horizons=` then stops the whole fit, and `contrast()` stops too. The message says that two variances were mixed, which is not what happened. No number is wrong.
- 2026-12-29: claimed in batch N.
