Merge after fixes. Both fixes are present. The production guard review is clean.

0 blockers, 0 majors, 0 minors, 0 nits.

Fresh static repeat of production-review.md and its remediation table. Library diff 80ce1184148d7d6b3486f02e70ff8fc194b167ea..b48e618c1af2d6b93ce76ad6f8439815528b93b1 against the pair-rank change in plan section 3, c8af43684c55..e7acfdec7d20. No tests, fits, mutations or studies ran in this review. The randomized test still needs GCP verification. Pilot sizing and release readiness are outside this repeat.

## Verified, no finding

- B1. For nonnegative simplex rows an undefined on-pair rank exists exactly when the observed arm and another arm both have zero probability. The guard tests that condition across all rows before choosing any reference-specific odds. With (1,0,0) observed on arm 1 the whole fit stays at 20 even for reference 0 or weight zero. Observed on arm 0 the same row permits pooling. The test distinguishes both minima and checks all three references. Bypassing the predicate in the on-pair case restores pooling, so another veto cannot hide its removal.
- The pair mask precedes division. Positive lower clips yield a finite bounded share. Masked division overwrites a copy only for positive raw totals, preserving ranks of zero and one. The small-arm oracle puts the undefined row in the half-share tie and checks both orientations and exact target rates before and after numeric clipping. Replacing all ranks with bounded shares would move the defined zero. Cross-fit coverage is compositional. test_unaffected_routes pins guard exclusion and the new unguarded version(20) exercises the same baseline with undefined scores. The direct small-arm test also covers clustering. The development diagnostic explicitly rejects undefined fitted ranks before division and leaves population truths alone.
- m1. The in-sample three-arm fixture can take either minimum. Its shared test now checks pair denominators independently, then uses the development screens and all-reference support audit on fixed mechanisms for defined ranks. Neither the stored ratios nor simulated truths select the minimum. The original ATT and ATC checks for both arms, relative tolerance and movement witness remain intact. This edit is necessary to validate the eligible route. No gaming, weakened threshold, exemption, learner dispatch change or support override.

## Findings

None.
