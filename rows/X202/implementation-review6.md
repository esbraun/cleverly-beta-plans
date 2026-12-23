Merge after fixes

0 blockers, 0 majors, 0 minors, 0 nits. No fixes required. Repeat scope covered implementation-review5.md and library diff `b24dc57a5ef..00eaf277e97`.

## Verified, no finding

- The recording classifier and both direct reference fits retain C = 0.03 where only C is supported. Where alpha is supported, all three pass alpha = 1 / 0.03, approximately 33.3333. The installed scikit-learn 1.10.0 logistic source explicitly confirms this equivalence. This avoids the deprecated keyword without suppressing warnings.
- The shared flag checks the constructor signature. The fixture computes the reciprocal locally. Both oracles still fit scikit-learn directly with their own training inputs and weights. Neither depends on production routing or fitted predictions. Sharing a fixed penalty leaves the routing and scaling contrasts intact.
- The shared test edit changes only the constructor arguments and their setup. No assertion, tolerance, control, exemption or production behavior changed. Static review only, with no test rerun.
