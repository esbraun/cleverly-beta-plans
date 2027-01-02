## Known issue before release

Clustered PAR and PAF intervals can be too narrow when few clusters respond in a group, even when marked supported. Check response counts by treatment and covariate group before using the interval.

## Fixed

- Binary clustered population attributable risk and fraction intervals can widen
  when few groups respond. In exploratory fits with poor overlap and 5% reference
  risk, PAF widths grew by median factors of 1.26 and 1.43 at 200 and 50 clusters.
  The 95th percentiles were 2.13 and 3.06. Refit saved analyses for the new limits.
  A group with both outcomes can still yield a narrow interval. Check response
  counts even when no warning appears.

Add the merged pull request link at release.
