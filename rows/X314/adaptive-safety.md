# X314 AdaptiveIPTW failure handling
Rev 3, 2026-12-24

Static audit under [§1](plan.md#1-decision-and-scope) at library
`066b8519f64`. Line numbers refer to `src/cleverly/estimators/iptw.py`
unless otherwise stated. No runs, verdict changes or release clearance.

## Availability first

Before further AdaptiveIPTW fixtures, apply [the availability requirement](plan.md#required-coupled-updates-on-shared-paths) to the first 40 draws of every affected registered setting. Use the registered draw and fit pair, including the scene dispatch in `tests/studies/canonical_adaptive_iptw.py` (`_draw`, `_replicate`) and affected pairing, repeat and missingness studies. Compare per key, fold, targeted output and dependent contrast, preserving untargeted companions separately. Count failed targeting attempts even if a later attempt would succeed. Require no new lost fit or inferential output. Diagnose any miss here before proceeding. The present hold blocks launches and this route remains paused.

## Supported failure

Request ey1, ey0 and ate in sample, unit weights, complete binary data,
no strata, pooled targeting, known randomized probability .5, numeric
`g_bounds=(.25,.75)`, `tol=1e-8`. Repeat blocks of 16 with two treated
and fourteen controls, half the outcomes one in each arm. Each assignment
has positive probability. The declaration is interior and neither arm
is empty. Use an intercept mean reduction on the constant index.
For the treated key the entry regression is .5, so H = .5/.5 = 1.
For **every** coefficient the fixed-design mean score is at most
1/8 − .25 = −1/8. The control key has the opposite obstruction.
Neither can meet the inner tolerance, even after root recovery
(`../fluctuation/mechanism.py:658,751–871`).

Lines 1638–1665 adopt the failed probability and coefficient, tilt any
fold slab and refit. The next solve can overwrite the reason. Lines
1799–1831, 2109–2143 and 2179–2193 allow assembly even at a cap and
derive convergence from the last restated score alone. At a pinned
treated endpoint .25 the targeted mean would be .25, versus .5 for
the initial one-step estimate. This establishes unsafe consumption
even on a route eligible for intervals. It needs neither a particular
fallback nor eventual apparent success.

## Per-key transaction

* At 1546–1679 validate entry and stage each round on copies. Inspect the
  **returned** bounded solve before adoption, step append, slab movement
  or refit. Require convergence, no failure, finite correctly shaped
  coefficients, probabilities within the key's bounds, finite objective
  and fixed-design scores meeting the existing inner rule in its own
  units. Keep valid recoveries. Check required offsets, columns and
  increments before clipping can hide invalid arithmetic. Keep the
  existing weighted, blocked equation, automatic and explicit bounds,
  independent key tilts, composite product limits and natural-course
  floor and ceiling (1443–1535, 1736–1798). Do not impose the DR free
  path, complementary tilts or DR displacement thresholds. Contact alone
  proves no defect in a successful AdaptiveIPTW root.
* Apply an accepted coefficient to each required training slab on its
  own design (803–853), keeping production on own-fold rows and fold
  exclusion intact. Validate required carry rows before refitting.
  Commit only after finite valid reduced predictions, covariates,
  scores, scales and restated relative score. Keep zero-column semantics.
  On rejection stop that key including all its jointly solved strata.
  Roll back slab, regression, diagnostics, steps, counters and trace.
  Record the first cause, rejected values, key, owner, bounds, stage,
  round, block, fold and draw separately. Keep the last committed state
  diagnostic only. Never translate configuration or data refusals into
  solver failures. Keep genuine outer caps after successful inner solves
  and their existing warning and reporting.
* With `keep_learners=True`, stage each reduced fit from before
  `next_round(spec.name)` (1591–1617), including the entry fit. Commit
  the draw's counter for this key and all new learner entries together
  with the validated state. Include entries returned by parallel workers
  (`../learners/_keeping.py:374–394,425–444,750–757`). On rejection discard
  only that attempt's counter advance and filings. Preserve committed
  rounds and independent keys. Identify rejected attempts separately in
  diagnostics so the public learner store contains only complete fold sets.
* Use the shared structured `targeting_unsafe` failure with “AdaptiveIPTW
  withheld affected results because a mechanism update failed a targeting
  safety check.” Warn on partial results and raise the structured exception
  with diagnostics when no requested point remains. Mark failed targeting
  unconverged with a distinct unsafe stop even if a score looks small.
  Preserve other reasons, precedence and existing refusals.

## Dependency and indexing rules

Freeze the requested names, arm and regime codes, labels, reference,
key-to-owner map and stratum aliases before filtering. Finish independent
keys. At 749–801 and 1873–2100 build each form separately. A targeted
owner requires **every** constituent key, including every nonzero stochastic
regime arm. Propagate loss to all dependent targets and curves, including
natural-course dependencies. Build by original named dependencies, never
sum a partial owner, renumber survivors or substitute a different form.
Keep complete-data closed forms independent where applicable.

Only `form="one_step"` selects initial corrected estimates for public
reporting. Require valid initial inputs for all their keys and all other
dependencies. The initial terms and curve need no tilt, but the range
rule reads final scales over owners (1873–1919). Withhold guarded targets
when any required scale is unavailable. Preserve all evaluable domain
refusals and default drops. Never substitute an entry margin. Keep valid
initial diagnostics separately in the record. Omit unavailable targeted
entries with explicit keyed reasons. Retain the existing known versus
estimated mechanism and sampling restrictions on survivors.

Keep every attempted name and draw addressable in diagnostics and replay,
including later failures behind draw zero (2206–2222). Index by name
across repeats and resampling. Require all draws needed by each output.
Withhold dependent inference, contrasts, bands and aggregates. Preserve
failed grid rows and reasons through direct fits, retargets, truncation
curves, refuters, saved results and summaries. A fresh independent fit
at another bound can succeed. No downstream score can clear the rejection.

## Verification and evidence

Pin the witness and the feasible control with treatment fraction .25.
Retain successful clipped and touching controls and longhand curve checks in
`tests/unit/test_adaptive_iptw_{exact,truncation}.py`. Inject zero-score
failures, inconsistent flags, nonfinite steps, failed training carries
and failed refits after a committed round. Spy on calls and snapshots.
With `keep_learners=True`, reject a refit after one fold files, in serial
and parallel (`tests/unit/test_keep_learners.py:1–19,143–182`). Check the
draw counter, complete committed labels, no rejected round in the store
and intact independent keys. Compare surviving one-step and independent
estimates, availability and reasons with keeping disabled.
Test both forms, multi-key partial loss, strata, composite and observation
axes, estimated and declared mechanisms, weights, outer caps, range
refusals, later draws, grid parity and all-failed exceptions. Keep successful
equations, statuses and existing refusal tests. Update
`docs/technical-reference/adaptive-iptw.md:80–103,256–321` and API examples
that presume every point available.

Extend [root exposure](root-remedy.md#evidence-affected) separately from
the [DR treatment change](targeting-evidence.md). Audit adaptive-iptw,
adaptive-iptw-pairing, adaptive-iptw-regime-missing-crossfit and
adaptive-iptw-repeats (`tests/studies/evidence/registry.py:1122–1125`)
and actual indirect consumers. Compare attempted keys, availability by
form, inner failures versus caps, point and interval gates, losses,
controls, repeat medians and comparator pairing on original denominators.
Retain untouched R records and reassess paired claims when Python changes.
Final scores and bound counts cannot rule out earlier failure. Apply §5's
invalidation and reviewed rerun rules before release. No blanket rerun.
