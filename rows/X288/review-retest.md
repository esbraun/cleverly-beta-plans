Merge after fixes

Blockers 0, majors 0, minors 0, nits 0.

X288 repeat implementation review, cleverly-tmle 43f07b70b4e..adf33870e70. Static review of the remediation and conflict resolution only. Excluded unrelated changes from main e4fbbc29054.

## Verified, no finding

- The inference reference adds a paragraph break. It keeps the ten-member in-sample comparison separate from the seven-member cross-fitted evidence without changing any claim.
- The tier merge retains both fit_record and binary_band_family in EVERY_WITH_STUDY_IMPORTS. Against main the only tier change adds the latter module. Neither module skips an interpreter.
- In the schedules summary, _band_reason retains the joint evidence gap, drops the adjacent copy of the sparse-arm sentence and keeps the leverage explanation and count. The regression compares the full text for both summary views and checks the stored reason. It covers quoted punctuation, repeated blocks and different decimal counts.
- The tutorial test replaces a retired wording check with explicit experimental status, the 95% target across two rows, the evidence gap, a single sparse-arm warning and the leverage caveat. It rejects the former unconditional promise and retains the pointwise checks. The notebook diff changes no lesson code or numerical result. No threshold or exemption changed.

## Findings

None. The intermediate notebook from 9ef27e0c769 still prints the warning twice, which the new count assertion rejects. Regeneration against the corrected formatter and verification remain pending on GCP. No tests or studies run in this review.
