Merge after gates. No integration fixes required.

0 blockers, 0 majors, 0 minors, 0 nits.

Independent review of X218 sync 170908ce93e against 91fba57c472 and dc95503af3f (#1276).

## Verified, no finding

- The remerge diff shows one manual resolution in tests/tiers.py. The two parent diffs show a strict union. The density learner, tuned cap and ratio route modules import study fixtures to exercise library behavior and remain on every interpreter alongside policy_map_label. Only point_ratio_evidence joins ONCE for committed coverage checks. The arithmetic and support tests retain the every-interpreter default. No exemption, relaxed threshold, evidence substitution or test removal.
- Four source files overlap. In _support_rows.py T21 remains a continuous-treatment point row outside POINT_RATIOS. In _support.py the fitted 20-bin known-density +0.5 shift capped at 3 versus natural can retain property evidence in either direction. Its separate means cannot. A callback reproducing that difference still reaches point_contrast_gap with custom=True in inference/results.py. An already experimental ratio stays experimental. In estimators/base.py _ratio_arms rejects continuous treatment before any positive arm-ratio decision, including for eligible 320-bin inputs and on repeated splits. The learned-density route has the same exclusion. Rowless callbacks have the explicit point-fit fallback.
- A fitted bootstrap reads the individual estimand name. A derived bootstrap rechecks the point records after refit diagnostics and clears the measured flag on qualification. Rebuilt effect bands still resolve all shift draws. test_policy_map_label covers the 3/20/320 grid, forced-grid control, replay, reversal, missing draw evidence, bootstrap and bands. test_point_contrast_support checks callback agreement, direct calls, repeated splits and bootstrap restrictions. These are complementary controls. I did not find a dedicated end-to-end T21 callback test.
- The two inference guides and reading-output page distinguish fitted targets from callbacks and require measured ratio intervals. No claim extends the binary log interval evidence to shifts or turns the property result into learner validation. No new nuisance selection or tracking rule in the integration delta.
- Static review and Git comparisons only. git diff --check dc95503af3f 170908ce93e passed. The parent runs the gates. No studies ran in this review.

## Findings

None.
