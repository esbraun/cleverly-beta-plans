Merge after fixes. 0 blockers, 0 majors, 0 minors. All four prior findings are resolved in this stage.

## X314 adapter repeat review

Reviewed the seven changed files in library 91ff49aad57..4bfd1be26ce against plans 1fb7964725f5, plan §5 and the remediation table in adapter-review.md. This verdict covers the adapter changes only. Static review and git diff --check were clean. No imports, test execution, fits, simulations or GCP calls. The pilot, registration, differential binding and GCP test results remain outside this verdict.

## Verified, no finding

- Major 1. tests/canonical/regenerate.py:1208–1234 loads the shared Python phase with round-trip precision from the ordinary unrounded CSV writer. The stamp and refit conditions are unchanged. tests/unit/test_drtmle_sparse_primary.py:113–137 exercises fresh and resumed rows with a long decimal, forbids refitting, compares both artifacts exactly and moves one endpoint by one representable step to require rejection.
- Major 2. tests/studies/drtmle_sparse_support.py:365–429 accepts the complete registered or two-draw smoke denominator. It reconstructs both projections in draw order and checks them exactly before summarizing with the phase's Dprimary bootstrap seed. The reversed smoke fixture retains the limit exit alongside the converged draw, counts both for each target and distinguishes EY1's matched and original ratios. drtmle_sparse_support_metrics.py:303–329,415–419 leaves the ordinary primary performance verdict as the sole gate.
- Major 3. drtmle_sparse_support_properties.py:271–355,400–425 uses the sorted cell rows and zero loss tolerance. The differential shares measurement but independently applies the endpoint inequalities. Registered readings also compare both paths against the paired audit. tests/unit/test_drtmle_sparse_properties.py:170–328 separates a flipped verdict, universal and absent labels, a lost S increment, each strict Dnegative upper limit and a reversed L ATE direction. The calibration witnesses exercise both limits in both groups and the 2,999 to 3,000 transition. Diagnostic rows remain outside the clause.
- Minor 1. drtmle_sparse_support_readings.py:280–285,309–312 and drtmle_sparse_support_metrics.py:116–124 require range-logit for EY1 and identity or MOVER for ATE, then require agreement with the earlier interval. The primary test changes both tags together on each target.
- The shared cache edit preserves the strict comparison. The reduced bootstrap and synthetic endpoints are confined to test fixtures. No threshold, floor, exemption, shared test allowance or nuisance choice changed.

## Findings

None.
