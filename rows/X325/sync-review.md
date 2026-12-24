merge after fixes

Counts by severity - blocker 0, major 0, minor 0, nit 0. No fixes required.

X325 sync review at plans `c8ae4e40fbcc`. Compared library `aa493a50c859`
with X325 `c6f0795668ec` and X321 `b10cc1be853` from `92073d3da04`.
Scope is the merge and interactions since the prior reviews. Static traces and
`git diff --check` only. Test execution belongs to the separate checks job.

## Verified, no finding

- The combined module description keeps X321's two levels and X325's
  distinction between median draws and a learned split mean. In
  `sensitivity/omitted_variable.py:1646-1660,3762-3796,5097-5114` a widened
  fold median at zero or positive strength retains the points and refusal.
  Both limits are computed together or absent together. The lower-limit
  presence check therefore skips both registry reads on refusal. The
  standalone robustness value returns before reading evidence too. Available
  limits pass the requested level and separate strengths to X321's reader.
  Existing configuration, width and learned-estimate support checks still apply.
- Summary vocabulary and dispatch retain the stopping explanation. Assessment
  returns the refusal before formatting descriptive causes. The sentinel and
  public-output tests in `test_omitted_variable_fold_limits.py:136-169,393-445`
  catch an accidental read or license. X321's registry tests still check both
  levels, passing cells, minima and negative controls. No shared test was
  weakened or exemption, threshold or floor changed by the resolution.
- Study D (`tests/studies/ovb_limit_default_level.py:9-31,500-513`) reuses
  in-sample O1-O5 and learned S1-S7. S2 stays stacked, S3 is a mean over
  splits, S6 measures the learned value and contrasts, and S7's known
  mechanism is for the optimal value. No standalone comparator, clustered
  known-score ATT/ATC or widened fold median enters those readings.
  Independent fold curves retain the same sum of squares over n squared
  up to rounding. No changed measured result, rerun or Recorded before entry.
  Study files, canonical artifacts and registry are unchanged from X321.
- The shared inference, validation methods and sensitivity pages distinguish
  matching a two-sided 95% interval at one-sided 97.5% from default 95%
  limits. The stopping exclusion coexists with the registered configuration
  restrictions. Study D supplies no new coverage claim for ordinary fold
  estimates. The held CDE level-one diagnostic remains identified separately.

## Findings

None.
