---
priority: S4
title: [A bootstrap interval that is computed again loses the withheld status](scope.md)
status: free
owner: none
next: build it from [the scope](scope.md), which holds the plan
---

## Log

- 2026-12-28: X371 opened from the [check](https://github.com/esbraun/cleverly-beta-plans/blob/a5053a9bb8f22cd39f1a378d07d744b75e363d2b/rows/X355/independent-review-check.md) of X355's independent review and ranked S4. `result.bootstrap.interval(name)` on a withheld estimate returns the interval without the marks `diagnostic` and `withheld`. The estimate's own bootstrap summary has them.
