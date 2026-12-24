Verdict — no numerical blocker for the independent early probe. Fix the reporting gap before full implementation sign-off. The row hold remains in force.

Counts — 0 blockers, 0 majors, 1 minor, 0 nits.

## Scope

Static review of library branch `codex/x314-segment` from `a0e7ec11fe2` to `c1412f0cb0a` against plans `b1089abe3c35`, especially `targeting-repair.md` rev 11. Reviewed `fluctuation/_treatment_step.py`, `_treatment_segment.py`, their unit tests and the immediate certificate and fit interfaces. The implementer reported 71 passing numerical checks before the storage change. I ran no tests, probes or studies. This review does not assess paired availability, inference, full replay or readiness to merge.

## Verified, no finding

- The carrier walls use directed rational rounding. For binary treatment the opposite wall on the formed entry complement further restricts the carrier. Searching positive float bit patterns between a failing wall and passing entry handles multiple carrier values mapping to one complement. The explicit pair applies only to the carrier. The independent fraction tests check both walls and their outward neighbors. Numerical exclusion remains a separate gate.
- Newton and final prediction share the signed round-trip guard. The free endpoint passes the original certificate and objective before segment selection. An unchanged production block fixes the fraction at zero. A feasible moving free endpoint uses its own certificate. Projected movement uses the stored direction, with positive derivative advancing the lower bracket, and an independent final one-sided or interior check including rounded identity.
- The derivative enclosure includes residual subtraction. In the exact comparison the common scales for weights and directions cancel, leaving the probability denominator on the tolerance side. The dyadic tie and adjacent-float tests exercise this distinction. The search refuses exhaustion.
- The two-group interior control checks the optimum against direct high-precision likelihood and restores objective units even at weight scale 2^-700. Actual residual products use stored log odds changes. A nonzero carry projects before interpolation, including saturation. A zero fraction leaves the incoming checked state untouched. The audit stores constant-size summaries. No shared allow-list or threshold changes in scope.

## Finding

**Minor 1 — diagnostics lost on a rejected segment.** At `_treatment_segment.py:267–282`, `_treatment_step.py:292–297` and `_treatment_fit.py:332–343`, consider a certified free proposal followed by a projected result that fails the gain or likelihood identity check. The check writes the measured quantities and slack into a local dictionary before raising. The caller copies that dictionary only after a successful return. The structured failure therefore retains the rejection reason and prior block information but loses the segment fraction, derivative and actual comparison that triggered rejection. The endpoint is correctly withheld.

Pass a separate segment audit dictionary from the caller and retain it on failure, keeping the free diagnostics distinct. Pin both rejection paths by perturbing the realized objective and identity separately after a successful free check. Assert the failed stage, measured comparison, slack and withholding. Current negative gain controls on the free or historical clipped endpoint cannot catch loss of the second check's diagnostics.

## Owner response

1. Preserved the rejected segment measurements separately from free checks and added forced rejection coverage.

Adopted in 582f240ce8b and 68579f9b8f0. All 46 fixed treatment fit and segment checks passed.
