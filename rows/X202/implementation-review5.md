Merge after fixes

0 blockers, 0 majors, 0 minors, 0 nits. No further fixes required. Repeat scope was implementation-review4.md and library diff `92487664471..b24dc57a5ef`.

## Verified, no finding

- The routing-off guard matches installed Pipeline.fit. With 1.9.1 only None passes. With 1.10.0 the default tuple ("X_val",), None and empty collections pass. A nonempty list naming X_val still fails. The new comparison exercised all six configurations on both versions, including delivery of the requested weights on success and library configuration errors on refusal. Substituting the other version's default in memory made the empty-list case fail on each version.
- LogisticRegressionCV in 1.10.0 requests score weights for the string "neg_log_loss". The explicit scorer keeps the request unset. Substituting the string in memory reproduced "Sibling fitted before validation". Both direct and nested checks passed with the revised fixture on both versions. This restores the intended negative control and preserves the opt-out check.
- The shared test edits add coverage and make the unset state explicit. No assertion, threshold, exemption or expected count changed. Focused calls only, using the checkout environment with the installed 1.10.0 packages overlaid for the second version. No suite or study run.
