Merge after fixes (none for this repeat). 0 blockers, 0 majors, 0 minors, 0 nits.

# X314 recovery repeat 5

Static review of `7cc6d29ab1d..613d6582743` against [review 4 and its
response](recovery-review-4.md) at plans `d4cfe1d395ed`. No probes, tests
or studies run. The separate [plan hold](row.md) remains in place.

## Verified with no finding

- Major 1 is addressed. For positive H the heavy pair contributes
  -2^-55 after normalization. The light pair leaves that sign reversed
  in the original witness and cancels it exactly in the zero variant.
  Both fall inside the roundoff band. The two orientations now include
  the entrance at -logit(.001) / H_last even when the line step is zero.
  Negating H reflects the entrance and preserves the fitted probabilities.
  Outside the band the existing one-direction search is preserved.
- At that entrance both pairs cancel in original units. Probes still need
  mapped block verification and full verification, including the gradient
  when required. The forced unchanged hybrid fails the original score at
  zero, so it must enter recovery. The new direct and forced tests cover
  both signs and both rounding cases. The interior carry in the forced
  route distinguishes a later point with identical fitted probabilities.
- Only additive regression coverage in the shared test file. No lowered
  threshold, exemption, accepted red cell, nuisance or assessment change.
  The [check brief](solver-checks.md) pins the exact reviewed library HEAD
  `613d6582743146939b4d47f045c97b01ff8cecbb`.
