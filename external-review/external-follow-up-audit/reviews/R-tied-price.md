# R-132 independent review of tied-time walk pricing

**Retain one S3 finding for inaccurate scale guidance.** The plan attributes quadratic growth to a grid that has already exhausted the available times in these examples. This could change a user's decision about increasing the sample or changing the target. The numerical plan accounts for the grid correctly. The receipts establish no failure of the estimator, warning threshold or numerical calibration.

## Direct evidence

At the [wave pin](../runs/wave-rmid-walk-a.txt), [the probe](../probes/R/res_mid_routes.py#L86) rounds positive follow-up times up to tenths. Both cases still use ContinuousSurvivalTMLE. Through the last target of 2 there are at most 20 possible times, including the targets 0.5, 1 and 2. Both cases already have events at all 20. The alternative TimeToEvent(grid=...) in the options describes a separate study route and target.

| Receipt, lines 7 and 10 | Units | Kept / full through target | Walk core seconds, point (low–high) |
|---|---:|---:|---:|
| [tied10](../runs/R-res-mid/tied10.jsonl#L10) | 10,000 | 20 / 20 | 0.52 (0.364–0.78) |
| [binned](../runs/R-res-mid/binned.jsonl#L10) | 100,000 | 20 / 20 | 5.2 (3.64–7.8) |

Both targeting walk entries in the price record give the same explanation in `serial[0].why`, “so it grows about as the square of the units”. Neither tied case emitted a cost warning. [The warning formatter](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/_cost.py#L934-L958) can reuse this reason. [tied10 line 16](../runs/R-res-mid/tied10.jsonl#L16) confirms a walked grid of 20 and ten passes through convergence. [binned line 14](../runs/R-res-mid/binned.jsonl#L14) stops deliberately before initial fitting. Treatment specifications also differ. The tenfold difference compares prices only. It supplies no paired wall-time estimate.

## Challenge and scope

[The engine](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/survival/engine.py#L1652-L1668) prices n × G × J before adding the unconditional growth explanation at lines 1665–68. [Grid selection](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/survival/engine.py#L2887-L2927) counts distinct event times and targets for the low grid and allows additional hazard jumps up to the full grid. [The rate](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/survival/_walk_cost.py#L161-L198) covers a typical whole walk. Multiplying the quote by the observed pass count would double count work.

The strongest defense is that the sentence describes typical exact times. With fixed cause count J and G roughly proportional to n, quadratic per-pass growth is reasonable. The exact-time prices show 3,790 and 37,913 low-grid times at [10k](../runs/R-res-mid/exact10.jsonl#L10) and [100k](../runs/R-res-mid/grid.jsonl#L10). Even tied data can add distinct times. A small current grid alone cannot predict future resolution or horizons. Here, however, fixed recording resolution and horizon cap G at 20, so the per-pass visit count grows linearly at fixed J. The number of passes, nuisance training, and total fit time can vary separately.

[Run time](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/continuous-time-survival.md#run-time) gives the correct product but assumes event-time growth in its Cox discussion. [The user guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/survival-exact-times.md#L55-L60) gives the typical exact-time example. Qualify the shared explanation once across these surfaces. Say that each pass scales with units times kept times times causes, approximately quadratically when kept times grow proportionally with units and linearly when kept times and causes stay fixed.

I found no equivalent entry in the consolidated findings or historical findings. [X170-F3](../../library-audit-2026-12-06/findings/X170-F3.md) concerned expensive exact-time work and advance notice. [X170-F4](../../library-audit-2026-12-06/findings/X170-F4.md) concerned block caching. Neither disposition addresses the growth claim in the new explanation. Keep those dispositions intact.
