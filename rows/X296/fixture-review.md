Merge after fixes

0 blockers, 0 majors, 0 minors, 0 nits

Focused X296 fixture review, 8bdf35b65..1bab4a79a. Source inspection only. No tests ran in this review.

## Verified, no finding

- The stage builder passes metadata_only by keyword even for a full fit. The old _saturated double rejected it before the solve. The corrected double forwards it to fit_dictionary and matches production training masks and maximum training count.
- Each fold trains on one complete mass-weighted copy of NESTED3 restricted to the node's moment rows. The fixed saturated levels and population law are unchanged.
- Only the fixture changed. Both factor comparisons retain rtol=0 and atol=1e-12 at all three nodes. The observed-state control still requires error above 1e-3. No exemptions, thresholds or production code changed.

## Findings

None.
