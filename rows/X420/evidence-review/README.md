# X420: independent review of the build

Reviewed: codex/x420 54a913d4, on d7144018. Independent reviewer, 2027-01-02.

**No blocker and no major.** Merge it after PR 1392. Rebase or join it on the merged main first, because PR 1392 moved to e97d7f91.

- The two refusals are right. A pooled median has one variance and no slopes or displacements of the splits, and a second transform needs the slope of the first.
- No public route hands a pooled median to transform_estimate. The only call in src is in median_derived, which maps the result of each split before it pools. I checked this on a fit with three repeats: result.contrast(..., transform=log) works, and transform_estimate refuses the fit's own row, also after a pickle round trip.
- The removed branch on _split_added was dead code: only median_estimates sets that field, and it now sets _pooled too.
- The three changed tests demanded the unsafe call. Each still checks the status it was written for, on the route that pools after the transform.
- test_policy_ratio_interval and test_level_bound: 99 passed here.

**Minor, no change needed in this row.** smooth_contrast on rows that are pooled medians returns an estimate without the mark, so transform_estimate accepts it (1.129, against 1.128 from result.contrast in my example). That reading of a function of medians existed before, and the docstring could say so.
