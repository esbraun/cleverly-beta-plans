# X314 paired reader repeat review

**No blocker, major or minor remains in scope.** Static review of
`paired_read.py` and `test_paired_read.py` at `75b4235ecc3f` against
[rev 4](frozen-acceptance.md) and [the first review](paired-review.md).
No execution, launch or clearance. The independent hold remains.

- **Major resolved.** Both reports are checked before subsetting. The
  shifted X points fail ATE support, as does Y at excluded offset 9 even
  though its interval contains the point. Reversing the endpoints' row
  order preserves truth coverage but fails containment at all ten offsets.
  The check applies to arm reports too. Equality at either endpoint and
  ATE points of ±1 remain valid.
- **Minor resolved.** The selected X and Y sample variances are 7/300 and
  4/300. Equal median SEs give the asserted ratio 2/√7. Substituting the
  mean would multiply it by 5/3 and fail.

The diff leaves inclusive coverage, inference scales, paired mask
reselection, percentile limits, gross vetoes and tail definitions intact.
The caller still owns key alignment, panel completeness, shared resample
generation and applying all required gates across pairs and masks.
