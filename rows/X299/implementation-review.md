Merge after fixes (none required by this review). Separate verification gates remain open.

Blocker 0, major 0, minor 0, nit 0.

X299 rev 1, plans `2cc4d72faeb8`, library `8eb4dc1501c8...06d43aef940` on
`codex/x299-wald`. Static implementation review. The row owner reports 12 new cases
passed. I ran no tests or benchmarks.

## Verified, no finding

- **Scope and ordering.** Only estimators/base.py and a dedicated test module changed.
  The module reuses existing fixtures and the independent matrix calculation while
  avoiding overlap with X310. At base.py lines 2211-2228, marginal and stratum aliases
  resolve before withholding. A failed draw stops before any read. Each permitted call
  binds the tuple once. The getter and its other callers are unchanged.
- **Selection and inference.** For an intercept followed by W2 and W1, one draw passes
  no matrix and the helper computes selected influence covariance. Three draws send
  W2 then W1 to the existing selection-dependent median and leverage scaling. A numeric
  intercept at index 2 leaves just W2 in both branches. Missing intercepts still select
  all repeated aliases before refusal. All-intercept designs skip empty covariance.
  The helper retains rank and finite checks, cluster handling, solve, stopping margin
  and reference law. No change to fits, folds, target, signs, masks or serialization.
- **Test sensitivity.** The old three-term path reads four times on the first call,
  failing the new count of one. A cache across calls would fail the cumulative count
  of two. Class-level learner spies observe training and prediction before checking
  zero deltas. Distinct nonzero slopes, off-diagonal covariance and repeated separation
  from central curves support the ordered matrix, quadratic form and tail checks.
  Numeric, named, empty and constant-two controls distinguish alternative detectors.
  Both branches exercise rank-one and nonfinite matrices and declaration refusals.
  Existing stratum, cluster and few-cluster witnesses remain intact.
- **Project rules.** No shared test, threshold, exemption, tier list, docs map, public
  signature, docstring, provenance or plot and assessment contract changed. No new
  interpreter dependency or timing threshold. Numerical comparisons use tolerances.
  Both logistic learners are test fixtures. No shipped learner, nuisance tracking,
  certification or guidance change under the four nuisance checks.

## Findings

None. Wider checks, docs impact and docs review, and matched GCP performance evidence
remain separate acceptance steps. This review makes no measured speed claim.
