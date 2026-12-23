merge after fixes

Blockers 0, majors 0, minors 0, nits 0.

Static implementation and statistical review against X271 revision 3, following review 4. Scope was 5125640e155..2949063415f, including the resolution at f7e0e43bb0c and interactions with 8777b6397e2. Unrelated upstream work excluded. No local tests, mutations, docs-impact check or studies run. Green CI remains required.

## Verified, no finding

- In src/cleverly/estimators/base.py:1441?1501 both log projections rebuild each draw from its ordered arm estimates. For example, risks 0.4 and 0.2 yield RR 2 and OR 8/3. Both arms recording binomial give binomial. A missing first family with a binomial second gives None through inference/results.py:240?255, including on the direct report path. The median path carries the rebuilt family through inference/influence.py:4454.
- Binomial and missing family both bypass the Gaussian-specific reference and skew rules in inference/influence.py:2155,2299. The log slopes, covariance, cluster reference, median and leverage correction are unchanged. The family field grants no study match. The measured pair, parent permissions and interval equality checks still apply. Upstream treatment_arms retains the observed binary arm masks for clustered point fits.
- tests/unit/test_small_sample_scale.py:954?1000 now classifies the sole make_estimate call in estimators/base.py as derived. The explicit decision is necessary, disclosed in pr-body.md and checked against actual call sites by decided <= sites. The existing enclosing-function heuristic operates by file, but there is no other builder in this file for it to mask. No skip, relaxed floor, threshold or new exemption. The inventory alone would miss a dropped keyword. The added checks in test_point_contrast_support.py:314?320 catch that omission and a hardcoded binomial family for both RR and OR on pooled and stacked fits. Existing interval comparisons and negative reference and leverage controls remain. Review 4's shared callback witness is unchanged.
- docs/user-guide/reading-output.md:340?363 preserves the point example, callback restriction, separate bootstrap label and input citations. It also preserves the measured last-visit exception, reference plan and separate restricted-mean questions. Longitudinal contrast applies the missing-target check on both ordinary and repeated paths in longitudinal/estimator.py:2826?2866. The merged registry keeps both imports and separate evidence routes. No new nuisance selection, study, plot or assessment change.

## Findings

None. No further remediation requested.
