# X371 A bootstrap interval that is computed again loses the withheld status

Opened on 2026-12-28 from the [check](https://github.com/esbraun/cleverly-beta-plans/blob/a5053a9bb8f22cd39f1a378d07d744b75e363d2b/rows/X355/independent-review-check.md) of X355's independent review, finding M2. This page is the short plan.

## Finding

A fit with `n_bootstrap=` gives each estimate a bootstrap summary. Where the estimate is withheld, that summary has `diagnostic=True` and `withheld=True`, and its printed columns say so. `result.bootstrap.interval(name)` (`src/cleverly/inference/bootstrap.py`) forms the summary again from the draws and does not know the status. Both marks are `False`, and the limits print as an ordinary interval.

It is the same for every withheld status and older than X355. On `f51e492a`, with `truncated_cumulative_plugin` and a static plan, both calls give (.2449, .3200), marked in the first and unmarked in the second.

Rank S4: the fit, its summary and the estimate are right. The gap needs a second call on the raw draws.

## Reproduction

[m2_base.py](probes/m2_base.py), a few seconds.

## Fix

Store the marks per estimand on the `BootstrapResult` of a fitted result, where `estimates` are given their summaries (`inference/results.py`, near `with_bootstrap`), and apply them in `interval()`. The continuous-time survival result (`survival/result.py`) calls the same method and needs the same marks. A `BootstrapResult` without a fit keeps its behaviour.

## Acceptance

- The two calls agree in `diagnostic`, `withheld`, `boundary_node` and `below_floor`, for a withheld and a shown estimate, percentile and BCa, also after saving and loading.
- The test fails when the marks are not stored.
- No limit and no standard error changes.
