# X323 Refuse derived inference with missing cluster codes
Rev 2, 2026-12-23

## 0. Sources read

- [Scope](scope.md) gives the failing direct calls, their sample-specific variance ratios and
  the acceptance rule. The evidence concerns omitted arguments to helpers. Fit methods have
  the codes.
- [Direct reproduction](probe.md) and [fixture](probe.py) at the base below show silent
  centered variance errors in both directions. The three fold contrasts kept the right
  variance but reported 384 clusters instead of 48. A transformed fold median misreported
  the missing argument as a log-domain error. Both BCa helpers changed acceleration even
  where the displayed limits coincided.
- Library anchors below use `8eb4dc1501c8` under `src/cleverly/` unless specified.
  `inference/cluster.py:393-411` gives the row and cluster formulas.
  `inference/influence.py:1889-90,4159-66,4201-03,4248-60,4271-4309,4684` shows what a fit
  records, including alternate variances and medians. Section 3 traces the consumers.
  Also read the X318 delta in #1300 at `0c2d8b794b66`, `inference/results.py:863-885,
  984-1005,1260-1268,1314-1327` for derived references and indexed callbacks.
- `docs/roadmap.md:225-236,364-378`, `docs/architecture-invariants.md:33-43,322-327,546-550`,
  `CLAUDE.md` (Scientific changes, Tests and tooling), `docs/development/contributing.md:151-160`,
  `testing-strategy.md:116-126`, `method-benchmarking.md:673-683`, plans
  `guide/science.md` (Natural extensions, The linear-remainder check) and `guide/studies.md`
  (Sizing) give the single algebra, witness and study rules. This is an argument check
  against the library's existing variance definition. It needs no new literature claim.

## 1. Scope

In `cleverly.inference.results`, when `cluster is None` and any selected input records
`n_clusters < n`, raise plain `ValueError` with the following text, substituting the estimate's
name and counts.

> {name} records {n_clusters} clusters for {n} rows. Pass cluster=result.data.cluster.

This is a missing argument to a supported operation. The user can supply the codes.
No capability reason, support change, warning, new refusal allow-list entry or inference
status applies (see `tests/unit/test_refusal_codes.py:300-315,428-439`). Preserve existing
more specific validation of malformed inputs and the transform's existing cluster-terms
error. No inference from the point estimate, the covariance rule, sampled arm counts,
reference degrees of freedom or the variance source. Never reconstruct codes from a
partition. Leave supplied codes, independent rows and singleton counts alone. Verification
of supplied labels, new metadata and APIs outside this module are out of scope.

## 2. Statistical reason

The target, identification, gradient, influence curve and remainder are unchanged. No new
interval or linear nuisance remainder arises. For equal shares, with G clusters and row
curve D, the variance is G times the sample variance of the G cluster totals divided by
n squared. Omitting the codes substitutes the sample variance of D divided by n. The
count cannot recover within-cluster products. Different masses and fold centring also
need the right independent unit.

Require codes even for jackknife, linearized and refitted replicate estimates. A matrix
contraction can give the same primary variance without them (`results.py:760-794`), yet
`make_estimate` still records the curve variance and resets the cluster count to n without
codes. Even a stored scalar variance, percentile interval or available fold partition gets
the same argument check. This keeps the contract independent of which shortcut ran.
BCa requires particular care because a cluster bootstrap uses cluster totals in its
acceleration (`results.py:2040-2052`).

## 3. Code and callers

Use one private validator in `inference/results.py`, taking an iterable of estimates and
the codes. Return immediately when codes are present. Check each estimate against its own
n. Keep valid arithmetic, callback ordering and public signatures intact.

- `covariance_rule:157-182` checks selected names after existing switched, mixed-rule
  and second-moment checks. This covers `estimate_covariance:691-710,733-812` before
  alternate covariance returns, `smooth_contrast:925-935` before user functions,
  `ratio_contrast:1771-1785` and `linear_functional:2213-2234` through smooth. Check
  direct `shared_partition:185-218` too, including its non-fold return. Retain missing
  and different partition errors for supplied codes. Keep X318's `reference_of` unchanged.
- `transform_estimate:1150-1156` keeps the existing `cluster_terms` check even when
  counts tie. Validate the singleton after it and before computing a slope.
- `median_covariance:1364-1385` checks selected names in every draw before the single-name
  return. Keep stamping and both median algorithms. In `median_derived:1294-1323`
  (X318 lines 1314 onward), retain exactly-one-callback validation. Each mapping is the
  input to a callback with no name selector. Check its values before invoking either
  callback, then check the returned estimate even without a transform. Put both checks
  inside the draw's existing `_named_draw` handler, outside the transform-domain handler.
  Preserve zero-based indexed callbacks and one-based `draw r of R:` messages.
- `derived_bootstrap:1956-1967,2021-2052` checks selected estimates present and any
  supplied `derived`. On each no-summary exit apply the guard just before returning,
  skipping absent keys. On the complete path check interval consistency first. If the
  guard detects missing codes, give a BCa interval missing its required `derived` the
  existing BCa error first, otherwise raise the cluster error. Both precede the callback.
  For example, let the shared check identify the offending input and defer raising until
  this precedence is resolved. For independent inputs and supplied codes keep the existing
  order, including the BCa requirement after callback evaluation. Keep valid no-op identity
  and resampling rules. `with_derived_bootstrap:2106-2130` forwards the derived estimate.
- Point and longitudinal wrappers already forward codes (e.g. `estimators/base.py:1096,
  1269-1297,1451-1479`, `longitudinal/estimator.py:2810-11,2877-2909,3065,3081,3491,3504`,
  `longitudinal/structural.py:4487-88,4542-4554`). Keep deliberate independent calls in
  `estimators/atmle_result.py:520-525` (counts at 1170,1322), `estimators/mediation.py:537,
  568,628,1385,1389,1435` (construction at 1367,1416) and `survival/result.py:1449,1552`
  (views at 1086,1310-18). Recheck callers after X318 merges.

## 4. Fast tests

Add focused tests under `tests/unit/test_results_cluster.py`. Reuse compact deterministic
fixtures. A centered curve (-1,-1,1,1) in clusters (0,0,1,1) gives variance 1 versus
1/3 by rows. Check the independent formulas and use positive interior means and a
nonproportional second curve so the difference and ratio have nonzero gradients and
variance. Exercise real in-sample, stacked and fold-evaluated fits following
`test_cluster_population.py:463-469`. Fit once per mode.

- Parameterize direct calls to all eleven helpers in section 3 with omitted and explicit
  None. Assert exact plain ValueError and actionable text, including a clustered input
  only in the second position. Keep the old transform message where applicable.
  Remove the shared predicate locally and confirm a previously successful missing-code
  witness goes red for each helper. For delegated paths also pin correct forwarding with
  codes. Check singleton counts, unselected clustered entries where there is a selector,
  unclustered estimates and supplied codes. Compare values, curves, matrices, variances,
  counts, reference, support and carried records exactly against pre-change calls on the
  same environment. Avoid floating-point snapshots across environments.
- Exercise scalar and vector medians, a later offending draw, both X318 callback forms,
  a callback returning a clustered estimate from independent inputs, and a callback
  that would drop the count. Assert the draw prefix and no transform-domain translation.
  Preserve actual invalid-transform and partition errors. Verify X318's supplied reference
  callback still runs on valid inputs. Exercise both bootstrap helpers with real aligned
  draws for percentile and BCa, derived-only and input-only triggers and no-summary paths.
  Use a skew curve with unequal row and cluster accelerations. A sentinel callback must
  stay uncalled on missing codes. In `derived_bootstrap` pair missing codes with each of
  two complete-draw errors. Assert `mix intervals` for mixed summaries and `needs the
  derived estimate` for all BCa summaries without `derived`, with a callback that fails
  if reached (see `test_bootstrap_intervals.py:686-704`). Repeat on independent inputs
  and with codes supplied. Mixed intervals still precede the callback, while a deliberate
  callback exception on a finite BCa draw still precedes the missing-derived error.
- Reuse actual clustered replicate and jackknife records for direct refusals and
  supplied-code checks of primary and stored curve variance. Include a replicate design
  without grouped rows as a valid control. In `test_cluster_jackknife.py:659-664,733-736`
  pass the fit's codes to the mixed-record test so it still reaches the original
  CapabilityError. In `test_replicate_weights.py:1621-1636` supply `result.data.cluster`
  to the reference median and keep its scaling, tolerance and scalar identity. Pin
  missing-code behavior separately. Preserve the `Pass cluster=result.data.cluster`
  match in `test_cluster_population.py:467`. Keep the independent calls in
  `test_few_cluster_reference.py:325-340` (synthetic df alone) and
  `test_measured_targets.py:647` (G11.nodes4 survival grid, see
  `tests/studies/support_cases.py:2256` and `full_refit_bootstrap_properties.py:299-301`).
  Record shared test edits in the PR and review them for unchanged strength.

## 5. Studies

No study, rerun, comparator, recorded-before entry or CPU budget. The defect is directly
observable on a fixed sample. No gated statistic on a correctly supplied path changes.
Reassess under the rerun rule if a gated caller is found to have relied on the omission.

## 6. Plots and assessment

No new result class, fit, engine, option, target, estimand or support key. Plots,
refutation, validation and sensitivity read unchanged records from valid calls. No
capability sweep, matrix or exemption change.

## 7. Docs

Update the affected helper docstrings and `docs/technical-reference/inference.md:851-859`
with the direct-call rule, fit-method forwarding and remedy. No X323 listing in
`docs/roadmap.md`. Follow the docs impact report for other pages.

## 8. Order

Review this plan and remediate. Base implementation on the X318 merge, recheck anchors,
then reproduce, add failing witnesses, correct test calls, implement and document.
Run targeted pytest for the new module and the affected cluster, replicate, jackknife,
contrast, bootstrap, repeat, X318 and refusal tests. Check Ruff, mypy, prose and docs
under the checkout rules. Review implementation, remediate, run docs impact against
the draft body, then open the merge-ready PR and require green CI.

## 9. Open questions

None. Apply one missing-code rule across variance routes.
