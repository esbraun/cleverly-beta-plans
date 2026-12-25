# X314 route capture implementation review

Reviewed plans 26a7a10e5e63 against R e8935ffeb594, D eccc61e254d and C
26a892ca2a3. Static inspection under hold. No imports, fits, fixtures or
studies. No clearance decision.

**One major, no blocker. Fix before dispatch.**

## Major 1. An absent band loses its reason

[The declaration](route-availability.md) requires the reason for an absent
automatic band on either single-guard fit. In [capture](route_capture.py),
`_target` reads only the named limits and their support. No family at all
and a family missing that target both produce the same pair of nulls.
`_interval` also collapses invalid endpoints to null. Neither the target
status nor a warning reliably explains this. In all three trees
`TMLE._with_simultaneous` can silently skip the family, and
`estimators/_point_summary.py::_band_settings` reports the reason separately.
For example, a withheld member can leave an otherwise eligible estimate
alone. A missing band for that remaining estimate then has a family-level
cause. A regression dropping the band could yield the same record.

Preserve the actual band family and a bounded reason code for each absent
requested band, including automatic bands. Distinguish documented family
suppression, excluded member, invalid endpoints and unexplained absence.
Keep unexplained cases open for diagnosis. Validate and compare the codes
in [the reader](route_compare.py) and retain the existing loss counts.
Use synthetic records to distinguish identical null endpoints with different
causes and catch an excluded member in an otherwise present family.

## Checks

- The pinned [probe](route_probe.py) and the copy under review agree.
  MAR requests both means and ATE. Multi-arm MAR has high as reference,
  three means and the low and mid contrasts for ATE, RR and OR. Both
  composite calls request five targets, with the extra treatment observation
  flag only in the second. The separate empty-guard comparator is excluded.
  All four use n = 2,000. Only the latter three request explicit bands.
- The three canonical regimes use n = 3,000, the fixed assignment and each
  regime's column choices. Their subclass overrides folds and inherits the
  observed nuisance method. Both ordinary draws preserve the two seeds,
  coefficients, learners, covariates, guard case, ATE and EY1, and the
  default automatic band. No changed draw or target found.
- R, D and C have the same observed method signature and return a nuisance
  object first. The single draw carries an integer seed. The selected
  constructor and resolved fields exist. Targeting settings, learner class
  names and selected tuning values are JSON-compatible here. Fold counts,
  assignments, initial observed and arm predictions, propensity codes and
  values, missingness, treatment observation and available inner slabs match
  their declared types. The multi-arm input has string labels and numerical
  internal arm codes. Missing binary treatments and outcomes are numerical
  arrays hashed as bytes. The digest never needs to JSON-encode those NaNs.
  The hook reads after initial reductions, so an earlier refusal can lack
  prediction identity. The reader correctly leaves that key unverified.
- The result mapping, singleton repeat, reduction exits, public inference
  accessors, score rows and targeting failure fields match the reader's
  types. Nonfinite values map to missing. Access to pointwise inference
  is guarded. The default band scale is logit on all three trees. No
  unavoidable attribute, type or serialization error found by inspection.
- The driver imports the four registrations before capture in each spawned
  worker. The warning filter records repeats in emission order without
  paths from the warning location. Hashes still compare literal message
  text, and workers are reused within a role. Static inspection cannot
  establish repeatability of lazy imports or numerical messages. Compare
  the overlapping smoke and full records, including warnings, as declared.
  No actual digest equality or availability result is asserted here.
