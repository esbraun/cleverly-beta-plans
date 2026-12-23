needs another review

Blockers 0, majors 1, minors 0, nits 0.

Static review of X271 revision 3 at 7a60c84368b against ffe79122c1b and 913b0c66feb, limited to merge interactions since review 6. No tests, studies, mutations or docs-impact run.

## Verified, no finding

- The results.py resolution keeps both imports. The smooth, ratio and bootstrap paths call point_contrast_gap. Percentile diagnostics at 1800 and the reason replacement at 2259 still read support_conditions.
- With two T12 Wald parents the supported fitted ratio retains the condition through estimators/base.py:1439 and _support.py:5405-5420. A custom callback keeps it once through _joined_reasons, including when an experimental combined record already states it. The cluster qualification does not license a ratio or change the label. Measured limits remain attached.
- The input-row cleanup in _summary/_estimates.py:266 removes provenance only. The cluster note reads the original reason. test_cluster_population.py:410-432 covers ordinary derived outputs. The T12 ratio role and reference controls remain in test_point_contrast_support.py and test_point_contrast_arithmetic.py. Shared edits to test_support_label.py and test_outcome_tail_grid.py retain the separate cluster-note and point/interval assertions. No new waiver, plot exemption, threshold change, nuisance selection or estimator arithmetic in the resolution.

## Findings

1. Major. src/cleverly/_support.py:515-529 loses the cluster qualification added by combine_support when a supported combined record becomes experimental. Use the T12 point record from tests/unit/test_cluster_population.py:135-142 twice as parents. The row licenses derived, so combine_support(parents, kind="derived") is supported and restores CLUSTER_POPULATION at line 491. Neither parent carries it. The gap helper copies combined.reason only for an experimental record and searches only parents for standing conditions. Both a custom callback and an unverified ratio therefore lose the restored sentence. The summary note at _summary/_estimates.py:327 also requires that sentence for an interval. This is a support-composition gap. I found no evidence of a changed numeric result or an ordinary fitted Wald failure.

   Include combined alongside parents in the records passed to _joined_reasons. It extracts standing conditions without importing the supported row claim. Extend the point-only T12 control through point_contrast_gap for custom and ordinary calls, asserting experimental, no evidence and exactly one cluster sentence. Keep the existing condition-removal mutation and ordinary interval controls.

## Remediation

Adopted the major finding in 862775a3951. The point-only record check failed before the change. Nine static combinations of point and interval records and the cluster-condition mutation now pass. The result has no supporting study. Its reason states the restored condition once.
