Verdict — merge after fixes. No fixes required by the statistical or regeneration review.

Blocker 0 · Major 0 · Minor 0 · Nit 0

## Verified, no finding

Reviewed cleverly-tmle audit/x207 `fbfcb13694e...cdfb32908c9` and tests through
`67c998217cd` against X207 scope and plan rev 2 at `3be09ff53988`, especially §5.
The verdict covers statistical claims and study impact.

- The six registered bootstrap kinds match the settings test. All three canonical
  manifests give alpha .05. The point and longitudinal defaults agree. The T31
  measurement passes the study margin explicitly. With linear interpolation the
  lower rank is (m−1)α/2. This gives .05 for three values at 95%, .95 for 20 at
  90% and 4.975 for 200 at 95%. Neither matching that rank nor increasing B
  establishes calibration. Exactly 200 requested and finite, no throws and 95%
  confidence narrow an existing license. Completeness is a conservative restriction.
  The studies do not establish coverage conditional on success.
- I compared the declarations and measurement code below with each committed
  properties table and aggregated its property-replicates parquet independently.
  Counts of failures are per fit group. Repeated targets share the same refits.
- `canonical_full_refit_bootstrap.py:48–91` and
  `full_refit_bootstrap_properties.py:236–334,412–477` use B=200. T01.binary
  measures the ATE, with coverage .93775 in 4,000 samples and no throws or
  shrunken control. G01 measures the always mean and always vs never ATE with
  shrunken controls. Six of 800,000 refits failed across five samples.
  G11.nodes4 measures always risks at 2 and 4 and RMST through 5. There were
  2,013 failures across 576 samples out of 4,000. The corresponding shares
  .0000075 and .00251625 count throws only. The study cap reads those shares.
  Cross-fitted ATE and mean and clustered ATE remain red. The clustered mean
  alone supplies no group license.
- `known_mechanism_properties.py:74–76,180–222,374–392` uses B=200 for the
  known-g, wrong-Q ATE. T31 covered 477/500 at n=500. A dropped draw would
  invalidate that sample via the extra row check. No outer failures were recorded.
- `projection_compositions.py:76,354–385,656,739–750` and
  `projection_compositions_properties.py:123–156` read the intercept, W1 and W3
  for the in-sample difference and log-ratio groups. Each coefficient had 20,400
  samples at n=2,000 and 200 requests with zero throws. Stacked results remain
  diagnostic. Zero throws alone cannot certify every individual value was finite.

## Regeneration decision

No registered study, comparator, diagnosis count, validator or artifact needs
regeneration. The changed collector can recover absent targets on other inputs.
Here point refits reuse the resolved ATE or fixed projection basis and return
the combined estimates (`estimators/tmle.py:10538–10592`). Longitudinal fits
fix regimens, reference and times. Materialized successes emit each estimate
(`longitudinal/estimator.py:10600–10638`) and frequency fits iterate fitted names
(`longitudinal/frequency.py:491–504`). Thus padding introduces no new measurement.
The RMST calculation still uses aligned risks, the same finite-row mask and
transformation. The band retains first-success membership. Long-horizon BCa
and continuous survival have separate paths.

The readers consume numerical limits, estimates, spreads, median-based controls
and global thrown counts. None uses the new support fields or changes a role
based on the attached label. No support columns enter the three property records.
Derived total losses still count the union of incomplete rows plus nonfinite
transformations on complete rows and throws. The new failed-refit field isolates
throws. Neither the loss decomposition nor a demotion changes a measured endpoint.
No new family, nuisance, estimator or conditional coverage claim follows.

Targeted pytest on the percentile support module, settings pin and method evidence
with `-k "percentile or full_refit_bootstrap or known_mechanism or projection_compositions"`
passed 324 checks. These include missing-setting mutations and distinct input
and transformation losses. No study ran.

## Findings

None.
