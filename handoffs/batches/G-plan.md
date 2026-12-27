# Batch G, stage 1

Local source under `tmle/src/cleverly`. Git refused to identify HEAD (dubious ownership).
All four rows stay in scope. None changes statistical behavior on an admitted fit.

## X194 — Real, docs only

**Today.** On `make_binary_outcome(n=2000, seed=11)`, identify ATE of A on Y
adjusting for W1–W3. Use `method="riesz_tmle"`, logistic outcome regression
(`max_iter=1000`), seed 7 and default cross-fitting, one draw, no sampling weights
or clusters. The binary outcome and default direct settings match RZ01
(`_support_families/_riesz.py::_riesz_direct_rows`, studies `riesz-point`,
`riesz-direct`, `riesz-weak-overlap`). With X151-F5 active, no arm propensity means
no effective row count, no floor check or leverage correction. The row remains RZ01
but inference is `sparse_arm_plugin`, support is `experimental` (F44), CI present.
The supported control in `test_riesz_direct.py` disables leverage.

**Change and check.** In `docs/user-guide/capabilities.md` qualify the study match
and in `docs/getting-started/quickstart.md` replace the no-study claim. Give the
example conditions, final label and reason on both, linking to the Riesz reference
and inference guide. X188 already merged, leave its E-value text alone.
As a docs acceptance test, run the example beside
`test_arm_leverage.py::test_a_riesz_fit_takes_the_label_without_a_count` and
compare both passages to row, label and reason. Today capabilities promises
supported and quickstart gives the wrong reason. Leave code, tests and safeguards alone.

## X255 — Real

**Today.** On the narration probe's 1,040-row binary offer ATE (seed 72113031,
adjust u,v, reference 0, logistic outcome learner), `RieszTMLEMethod` accepts
`targeting=Targeting(max_iter=23)`. Both `planned_fits` and `estimate` raise
`AttributeError: 'Targeting' object has no attribute 'submodel'` at
`riesz/adapters.py::configuration_refusal`. Typed and flat controls each give
730 planned fits and ATE 0.09782014.

**Change and check.** In `methods.py::RieszTMLEMethod.__post_init__` check
`isinstance(self.targeting, RieszTargeting)` before group reads. Raise
`MethodConfigurationError` naming targeting, the received type and the required
group. In `tests/unit/test_riesz_refusals.py` assert that constructor error
(fails today), including construction inline at both entry points before learning.
Compare valid plan rows, totals and fitted estimates for
`RieszTMLEMethod(targeting=RieszTargeting(max_iter=23))` and
`method="riesz_tmle", max_iter=23`. Show both in `docs/user-guide/settings.md`,
correct the five-group claim and distinguish default DirectRiesz, AnalyticRepresenter
and ProvidedRepresenter with matching splits. Keep shortcut routing, defaults,
adapter checks and the separate appendix loading limit unchanged.

## X297 — Real for both tuning rules

**Today.** Riesz witness on binary ATE (n=300, data seed 1, W1–W3, two folds,
fit seed 0, logistic regression) forecasts exact 144 representer solves, 146 total
and minimum. Of 24 six-level paths, 22 ran through and two rejected level five
and skipped six. Thus 142 checks, 140 optimizer calls, 139 converged, one search
warning, four converged finals. Chosen penalties (0.75, 1.25, 0.75, 0.75), ATE
0.23525319. Linear ran 144/144, fixed 1.25 ran 4/4. Appendix forecast exact 96
but took 447 calls across 96 slots.

**Change.** Share a count helper between `riesz/engine.py::RieszTMLE._plan_extras`
and `riesz/longitudinal.py::RieszLTMLE._plan_draw`. For each member or regimen-node
and outer fold, CV has inner folds plus one training set, fixed has one. Per set,
bound theorem calls from one through grid length on successful fits (fixed exactly
one). Appendix retries each level independently, up to DirectRiesz.max_iter or
10 passes per slot, with at least min(2, limit) calls for a surviving penalty.
Use one slot for fixed. Pass bounds and reasons via PlanItem or PlanBuilder.add
with explicit min_fits, exact when equal. Label nominal slots separately in scope.
Keep candidate counts, `min_distance.py::_path`, `_appendix_paths`, `fit_members`
and warning behavior intact.

**Checks and docs.** In `tests/unit/test_riesz_direct.py` count boundedness checks
and coordinate_descent entries separately on the cases above. Assert upper rows,
reasons, frame, printed “at most”, minima and totals (theorem 24–144, total
26–146, fixed total 6 exact, appendix 48–960 plus two learners). Today's exact
claims fail. Check fixed appendix and a limited pass count, repeats and regimen
aggregation in `test_riesz_longitudinal.py`. Compare penalties, estimates and warnings
with uninstrumented fits. Explain attempts, skipped levels and passes in
`docs/user-guide/run-time-and-memory.md` and `docs/technical-reference/riesz-tmle.md`.

## X298 — Original wide miss gone, band omission still real

**Today.** Seed-0 uniform adjustment columns, binary A and Y, point ConditionalContrast,
logistic learners, outcome by arm, one job. At n=10,000, 100 columns, 30 modifiers
with pair interactions (466 terms), ten folds, preview reports 30 fits and
11,915,521,200 bytes. Both 37,735,199 and 37,735,200 now raise PointMemoryError
with zero learner calls. The predictor counts coefficient curves and a conservative
triangle per row, but still sees one estimate and disables the band. At n=1,000,
three columns, Linear on two modifiers, two folds, one/two draws admitted at
496,801/799,200 bytes produce three estimates, 6/12 fits and bands. Observed
`_fill_multipliers` alone uses a 256 × 1,000 double buffer (2,048,000 bytes).

**Change.** In `estimators/tmle.py::TMLE._point_memory_prediction` use resolved
`len(self.effect_modification.terms)` for reported width times strata and levels
in preview and admission, including potential bands per `_with_simultaneous`.
Avoid materializing a design just to size it. Retain basis validation in
`_plan_draw` and fit. In `estimators/_memory.py` reconcile `vector_count`,
`coefficient_vectors` and `predict` by peak live phase. Count prior draws plus
the current design, weighted rank check and Gram workspace, targeting arrays,
X159-F5's one influence matrix plus bounded solve blocks, and leverage factors
or packed triangles, corrected curves and scratch as they overlap. Count shared
column views once. Compare with retained draws plus one band workspace including
stacked curves and multiplier draws. Keep prepared data and learner internals
outside the estimate. Show projection width and peak phase in preview and refusal.

**Checks and docs.** Extend `tests/unit/test_point_memory_guard.py` with both
widths and one/two draws. Assert the observed buffer fits the prediction (fails
today), band-off control, disjoint backing bytes, both old wide refusals and
prediction minus one before learning. At prediction and ample budget compare
fit totals, coefficients, inference and bands. Use compact interaction fits for
boundary runs. Check notes against guard bytes. Update the memory sections of
`docs/user-guide/run-time-and-memory.md` and `docs/technical-reference/point-treatment-tmle.md`.
Keep actual allocations, band selection, inference and nonprojection paths unchanged.
No RSS guarantee.
