## Summary

Adds `BlipProjection`, a TMLE of the weighted least-squares projection of each node's blip on
declared features of the history, for end-of-study outcomes with censoring at or after each
declared node (X99, part 1).

- `LongitudinalData.from_node(t)`: the sub-panel at node `t`, whose history becomes the baseline.
- `cell_terms`: reads the per-cell coefficients of an identity-link MSM; `StructuralNestedMean`
  feature parsing moves to `_blip_features.py`.
- `longitudinal/blip.py`: `BlipProjection` and `BlipProjectionResult`, with categorical nodes,
  references, a joint covariance over nodes, cross-fitting, observation weights, clusters,
  known mechanisms and `markov_order`. Every coefficient reads `experimental`.
- The `blip` assessment family, per-node plot redirection, and the refusals of the plan.
- Censoring before a declared node, survival, competing-risk and repeated outcomes,
  `horizons=` and `eliminate=` refuse as `implementation_gap` naming X99.

## Tests

Exact-law checks on discrete laws (`tests/discrete_law_blip.py`) with mutation controls, the
stack, the sub-panel, the refusals, the record and an end-to-end fit.

Docs-waiver: docs/api/plotting.md: the plot signatures are unchanged; the redirect is described in the plots guide
Docs-waiver: docs/technical-reference/longitudinal-tmle.md: from_node serves only BlipProjection, whose page describes it
Docs-waiver: docs/user-guide/data-design.md: the known-mechanism slice is internal to the sub-panel and changes no declaration
Docs-waiver: docs/user-guide/longitudinal-plans.md: no plan, regimen or LTMLE output changes
Docs-waiver: docs/user-guide/longitudinal.md: no LTMLE behaviour changes; the new estimator is in the estimators guide
Docs-waiver: docs/user-guide/results-assessment.md: the new result saves and loads like every other result
