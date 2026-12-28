# Batch G, stage 1

Local source under `tmle/src/cleverly`. Reviewed at library commit `45645f68127`.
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
claims fail. **Review minor accepted.** Independently pin the default witness's
chosen penalties above, ATE 0.2352531921 within rounding tolerance, one unfinished
inner solve with its convergence warning and all four converged final fits. A
comparison with an uninstrumented fit alone misses a common regression. With
fixed appendix penalty 1.25 and pass limits 1 and 2 assert exactly 4 and 8
calls respectively (6 and 10 total). Cover repeats and regimen aggregation in
`test_riesz_longitudinal.py`. Explain attempts, skipped levels and passes in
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

### Levels and refusal order (both review majors accepted)

In `estimators/tmle.py`, pass `len(levels)` from the shared path in
`TMLE._plan_prepared` through `_plan_memory_note` to `_point_memory_prediction`,
matching `_prepare_shared` and `_check_point_memory`. Keep one for a single fit.
Count all retained levels, but size each band for one level. Test two levels
and three terms at the same preview and admission boundary (today 799,200
versus 6,458,400 bytes). Check the displayed phase, terms, levels and total.

Keep preflight and `EffectModificationSet.evaluate` in their current order,
including in prediction. Use the validated design's `n_terms`. Invalid pair,
modifier or rank still fails before budget comparison, which precedes learning.
Test collinearity plus a one-byte budget on low-level `TMLE.fit` and the study
route for DataError, and valid data for PointMemoryError. The forecast includes
validation workspace even though the guard cannot prevent that first allocation.

### Peak arithmetic (review major accepted)

In `estimators/_memory.py` extend PointCounts, vector_count, coefficient_vectors,
band_bytes and predict for projections only. Use byte counts below. Keep existing
nonprojection terms, fold/job logic and margin. For each phase sum distinct
simultaneously live backing arrays, then take the maximum and apply the margin
once. Exclude prepared arrays and learner internals. Never count a view twice.

- Let n be rows, p terms, S reported strata including pooled, L levels, R draws,
  J distinct clusters (n without clusters), T=p(p+1)/2. Keep the generic base
  `8n[16 + R(2 keys + 3 stem_count)]` with the existing strata and level factors
  in stem_count. Do not multiply those three generic vectors by p.
- Per draw retain `8np` per independent design (once across shared levels), plus
  per level and reported block `8[2np + m min(rp,T) + clustered × jT + p²]`
  for first-order and corrected curves, deciding record and coefficient directions.
  Here m and j are rows and clusters in that record, r is the sum of residual
  ranks plus one for a fixed correction (`_row_ranks`, normally two). No second
  record when by_unit aliases by_row. Use actual backing lengths for subset or
  padded curves. Sum over R draws and L levels, adding only distinct pooled
  outputs. For n=10,000 and p=466 the unclustered row factors cost 74,560,000
  bytes, not the 8,704,880,000-byte triangle.
- Add completed draws and levels to each active phase, counting the current
  output only as it is built. For basis evaluation compare `8n(2p+d)` for
  component/product columns, final stack and d additional live component columns
  in interactions (d=0 for plain Linear), with `8(2np+p²)` for design, weighted
  copy and Gram. Include distinct modifier copies. Compare targeting's live
  design and observed/counterfactual matrices (8np each) with the coefficient
  solve in `inference/influence.py::effect_modification_coefficients`. X159-F5
  uses one 8np result, 8p² LU and blocks of h=min(n,4096) rows. Add 8hp per
  live contribution, product, correction or solve buffer, excluding transposes.
- With H=S-1 baseline strata and A arms, each full observed and counterfactual
  bundle costs C=8np(A+1). During stratify, count C(1+3H) for the marginal
  model and H input, scaled and stacked bundles. The log ratio can keep a
  previous stack and stratum designs as well, giving C(1+4H)+8np. During
  coefficient inference keep C(1+H). Compare these phases separately.
- In `inference/_projection_leverage.py::correct` keep first-order, curve and
  free (8mp each), record, piece inputs and any fixed curve live. For each
  piece with a residuals and q columns use b=min(m,_block_rows(a,q,p)),
  enlarged for the largest whole cluster in _unit_blocks. Budget the tile
  `8b(5aq+6q²+ap+p²)` from _block_rows plus fold totals `8(2F+1)q²` for F
  folds. Check against _totals' simultaneous own, spread and indexed copy
  (at least `3 × 8bq²` when the block is one fold), and the clustered reduction
  and root matrices. Compare separately with the contiguous output copy
  while the corrected matrix still lives.
- Pack the actual codes with _unit_blocks. The projection piece uses whole
  clusters, so even with fold targeting the full batch can enter the solve.
  Also check stratum subsets and, for the pooled difference, cluster parts
  by stratum. Fold targeting excludes baseline strata. For U units in a
  packed block and V in its largest solve group, keep 8b(p²+4p) for row
  pull, score, root, design and factors plus 8p²(2U+18V). The two reductions
  are spread_g and pull_g. Alongside prior matrices and maps, count variance,
  pull, cross, fitted, vectors, half, inverse, inner, inner_vectors and root.
  Dropped directions can keep basis, out, kept, shown and two product buffers.
  Use the maximum across batches and compare with the row tile.
- For a possible multiplier band use k=pS potential members per level,
  B multiplier draws, u=_block_size(J,B). Follow `_with_simultaneous` and
  `inference/multiplier.py`. Disabled or known ineligible bands cost zero.
  Otherwise add one workspace across sequential levels and repeated draws to
  retained storage. Stack and centre for `8(n+J)k` plus any separate centring
  masses and cluster reduction scratch. Normal adds `8(3k²+3Bk+B)` for
  covariance, eigenvectors, factor, draws and standardization with statistics,
  no multiplier block. Two-point adds `8(uJ+B)` plus the larger of fill and
  scoring scratch. Fill costs `5uJ` for Mammen or `u(ceil(J/8)+J)` for
  Rademacher. Allow `8 × 3uk` for scoring and account for live prior-block
  draws and standardized values during refill. Include quantile copy at its
  own peak. Linearized replicate weights supply reference degrees of freedom
  and exclude the band even at the default setting. Charge zero.
- Compare nuisance, validation, targeting, correction, band and resampling
  peaks. Bootstrap adds `min(jobs,n_bootstrap) × (resampled data + max(fold
  work, projection work))` plus worker startup and retained bootstrap results
  to the parent's retained bytes. Each worker processes one level, keeps prior
  repeat estimates and runs one active draw at a time, without a public band
  (`_bootstrap_point_estimates`). Projection jackknife and replicate refits
  are already refused. Do not multiply the parent by worker count.
- Bound a cluster worker by m=J times the largest cluster size. A draw gives
  each occurrence a fresh code. IID keeps m=n. No generation or replay.
  Use m for the sample, vectors, basis, training gather, held design, earlier
  draws, retained level and correction. Bound whole units by the block row
  limit divided by the smallest size (at least one, at most J). Stratum
  parts and IID units can have one row. Strata together have m rows and at
  most min(m,JH) cluster memberships. Unequal sizes can give a forecast over
  twice the observed peak.

**New refusals.** Only budgets (explicit or available) in [old, new) when
the forecast rises. This includes previously missed single/repeated multi-term
bands, normal draws and genuine band-off workspace. Stratified targeting,
singleton clusters and unequal cluster bootstraps can also raise the
forecast. Linearized weights and packed multi-row clusters can lower it. No blanket increase for wide fits.

### Acceptance (review minor accepted)

In `tests/unit/test_point_memory_guard.py` require zero learner calls and refusal
at fixed 496,801 and 799,200 bytes on the Linear examples above. The default
buffer alone exceeds both. Verify Mammen's extra 1,280,000 bytes, normal's
720,000-byte three-column draw workspace at B=10,000, and the ten-term,
1,000-row band-off case at 1,285,200 bytes (own plus spread alone 1,600,000).
Trace shapes and disjoint spans independently of the predictor. Replace the
triangle-only assertion with factor, packed, clustered and repeated cases.
Check no band charge when disabled, one workspace across draws, no inflated
wide triangle or duplicate views, and concurrent bootstrap scaling.

Keep both old wide refusals and prediction minus one as controls. Compare
at-boundary and ample-budget estimates, intervals, bands, totals and notes on
Linear and interaction bases, one and two draws and the two-level case.
Update the memory sections of `docs/user-guide/run-time-and-memory.md` and
`docs/technical-reference/point-treatment-tmle.md`. Keep allocations, band
selection, inference and nonprojection paths unchanged. No RSS guarantee.

### Whole-batch review checks

Trace real fits above prepared data with one job. Require preview to match
admission and the forecast to cover the peak within 2 times for JK1 (one
and two draws, no band), clusters of six, singleton clusters at two widths,
binary and four-arm strata and a stratified log ratio. For the six-draw
bootstrap with one cluster of 20 and 49 of 10, allow 2.5 times. Check the
extreme 510-row cluster separately against the sample and training gather.
These test limits apply only to the listed designs. Keep the 1.35 margin,
largest-phase rule, refusal order and fitted results.
