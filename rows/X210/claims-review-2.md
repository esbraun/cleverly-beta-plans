Clean. 0 blockers, 0 majors, 0 minors, 0 nits.

# X210 statistical claims repeat review

I checked the single major in `claims-review.md` and its remediation at plans `7c0760baeb65` against `codex/x210-coverage` diff `2167189dc89..f83a8ad05197fcfa5cb97df0b588baa9a0bf46cf`. I checked the affected paths at `016e63cc159a` after the X318 addition. No unchanged claims were reopened.

**Major resolved.** The stacked evidence table now gives the adjusted probability (9999 × 0.95 + 1)/10001 ≈ 0.94991 for 10,000 draws. I used the deterministic influence-correlation CDF in `tests/unit/test_arm_indexed_cvtmle_method_study.py` and the committed `tmle_mar_arm_indexed_cvtmle/property-replicates.parquet` band rows. For each law I subtracted the target from the mean of 2,000 critical values. The margin is (0.005 − absolute offset) divided by the multiplier Monte Carlo standard error of the mean estimated from the density at the 0.95 quantile.

| Law | Target | Offset | Margin in SE | Šidák gap | Bonferroni gap | Šidák covered | Bonferroni covered |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| L1 | 2.325285 | −0.002819 | 5.59 | 0.24348 | 0.25054 | 1933 | 1933 |
| L2 | 2.312335 | −0.002009 | 7.69 | 0.07540 | 0.08164 | 1926 | 1926 |
| L3 | 2.506828 | −0.002070 | 7.85 | 0.25870 | 0.26609 | 1948 | 1948 |
| L4 | 2.485436 | −0.002158 | 7.65 | 0.08333 | 0.09039 | 1931 | 1932 |

Both mutations exceed the target by more than 0.07 throughout. Applying each cutoff to the stored maxima gives three passing exact 99% intervals per rule. Only L3 exceeds 0.98, with interval [0.96339, 0.98228]. The revised text separates this calculation from pointwise coverage and identifies the retrospective offset assessment.

The updated documentation witness pins the corrected quantities. Renaming the control series before joining preserves one-to-one matching by replicate. All three focused `test_method_evidence.py` checks selected by `survival_joint_coverage or joint_coverage_documentation` passed locally. This lean checkout contained both required replicate files. No study, regeneration or simulation ran.
