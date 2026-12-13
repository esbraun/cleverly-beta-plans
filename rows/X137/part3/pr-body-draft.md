## Summary
X137 part 3 (X165-F11): 1M-row memory for BlipProjection, SNMM and the learned regimen. History designs become row sources; blip keeps one node sub-panel alive and the result rebuilds sub-panels on read; SNMM builds H_t per cross-fit.

## Docs
Docstrings of StructuralNestedMean and BlipProjection gain cost notes.

Docs-waiver: docs/technical-reference/longitudinal-tmle.md: the outcome regression of a node without a policy block now reads its covariate history by row blocks, which lowers the fit's peak; the guard's prediction stays an upper bound and the page states no copy count the change alters.
Docs-waiver: docs/user-guide/longitudinal-estimators.md: no estimator option, default or result changes; the one memory figure on the page is the pooled hazard fit, which this change does not touch.
Docs-waiver: docs/user-guide/longitudinal-plans.md: plans and their routing are unchanged; only how the outcome design's rows are built changes, bit for bit.
Docs-waiver: docs/user-guide/longitudinal.md: the memory check and its options are unchanged.
Docs-waiver: docs/user-guide/methods-learners.md: the learner assessment reads the node fits' fold counts off the slim fits; what it reports is unchanged.
Docs-waiver: docs/user-guide/refutation.md: the blip history check reports the same statuses; only which fit object it reads changes.
Docs-waiver: covariate_rows: a row form of covariate_history for internal row sources, documented by its docstring; no page names covariate_history either.
