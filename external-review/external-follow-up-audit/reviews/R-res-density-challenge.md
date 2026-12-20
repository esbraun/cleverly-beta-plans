# R-119 · Challenge of the dose-response density refusal

**Retain as new, S3 confirmed, seam.** The public curve preview directs a user to drop requested estimates or reduce quadrature resolution even when the treatment density alone exceeds the fixed budget. Neither edit can clear that refusal with the same data, folds, learner and resource settings. This is a misleading error on a likely input under §9. The evidence establishes no false refusal, unsafe admission, or wrong estimate.

## Decisive case

The [study route](https://github.com/esbraun/cleverly-beta-plans/blob/e1bc7d417b8c/rows/X142/X158-scale/dose_routes.py#L28-L57) declares five doses and two bandwidths independently of the model settings. In [curvememgate](../runs/R-res-early/curvememgate.jsonl), effect.planned_fits(method) reports 40.41 GiB for density at 93 core bins, above an explicit 13,000,000,000 bytes (12.11 GiB), then advises “declare fewer pairs or fewer nodes_per_piece”. The [automatic case](../runs/R-res-early/curveautogate.jsonl) gives the same advice against 30.10 GiB. At [17 core bins](../runs/R-res-early/curve17memgate.jsonl) the explicit-budget preview counts 20 fits and execution stops by design at learner entry. This checks one actionable alternative only. No pair or node reruns were needed or performed. The invariant follows directly from the code.

## Attempts to refute

- [Engine construction](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/dose_response.py#L1502-L1515) takes the learner, model and split settings separately. [Preparation, planning and fitting](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/dose_response.py#L1608-L1717) validate the curve on prepared rows. They resolve the treatment classifier and folds independently of quadrature. The core count comes from density_bins or default_density_bins(data.n). Bin edges supply quadrature breaks. Changing the quadrature cannot feed back into the bin count.
- [Density accounting](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/density.py#L1883-L1919) builds its own grid from observed treatment and core bins. Tail refinement, learner-specific table layout, sparse or table-free routes, training rows and design width can affect the forecast. None reads the declared pairs or rule nodes.
- [The guard](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/dose_response.py#L1847-L1893) computes density from concurrent fold work and knot reading plus retained storage. Pairs and rule sizes enter only the separate node phase. Even if both exceed budget, reducing the node term to zero still leaves the density branch active. A new unseeded split or a change in available RAM after allocating smaller rules could affect a retry. Fixed folds and the explicit budget remove both explanations. The recorded one-job setting already runs folds serially.

## Scope and correction

[X158-F9](../../library-audit-2026-12-06/findings/X158-F9.md) covers scale costs, the old node cap and historical budget handling. [X156-F7](../../library-audit-2026-12-06/findings/X156-F7.md) concerns denial that a guard exists. EFA-010 concerns mediation treatment validation. None addresses the phase-specific advice here.

Branch the remedies on the failing phase. For density, suggest reviewing density_bins and available resources, explain the modeling tradeoff, and reserve pair and quadrature reductions for node pressure. Keep the learner-workspace caveat. Test density-only, both-over and node-only cases against fixed budgets. A larger configured budget supplies no physical memory.
