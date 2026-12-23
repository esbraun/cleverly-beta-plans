Merge after fixes

0 blockers, 0 majors, 0 minors, 0 nits. No fixes required. Repeat scope covered implementation-review6.md (no outstanding fixes) and library diff `00eaf277e97..1f1fec6b2cc`.

## Verified, no finding

- The marked scikit-learn scorer keys by class, settings and score requests. Separating the request mapping avoids the owner cycle. Independent probes changed the metric function, sign and response method one at a time and each changed the key. Missing or wrong-type metadata raised `NoExactKey`.
- Both focused exact-key tests passed. Fresh defaults and clones agree. Changing the weight request or metric kwargs separates keys. A lambda in the settings and an unmarked scorer still fail closed.
- The shared test adds coverage for the generated lasso scorer and keeps the existing default-library check intact. No guard, threshold, assertion or exemption was relaxed. The diff changes no learner fitting or statistical claim.
- Targeted mypy passed on both changed files.
