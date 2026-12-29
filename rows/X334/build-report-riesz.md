# X334 direct Riesz repair, plan revision 14

## Open questions

None. The signed representer rule resolves the question from the previous repair.

## Changes

- src/cleverly/estimators/tmle.py constructs a static record for each direct arm. It reads the out-of-fold member's alpha_star for all rows, arm predictions from the fitted outcome columns and the residual from the targeted prediction. The observation factor is already in alpha_star. The record references full fitted columns directly and slices them for a subset. It fits no treatment or observation model.
- src/cleverly/inference/_hidden.py reads the signed column only on a direct arm record. A unit with the arm and known outcome follows even at a negative or zero coefficient. The order is by absolute weighted coefficient. The score keeps its sign. The mass includes nonfollowers. There is one weight order, both prediction directions and no second weight order. The existing follower test for other records is unchanged.
- src/cleverly/inference/influence.py removes the special exemption for RZ01 and RZ02.
- tests/unit/test_riesz_hidden_variance.py adds four cases, including the two leverage settings. No existing test, threshold, seed, support rule or interval criterion changed. No departures from rev 14.

## T11 calculation and mutations

The constructed record has 100 unit-weight rows alternating arms. Arm 1 has coefficient 4 on the first 20 rows, -3 at zero-based row 21 and 1 elsewhere. Row 21 is the only event, with residual 1/4. Other residuals are zero. Predictions tie. The arm 1 prefix of mass 20 has ten followers with no event. Every larger prefix includes the event, and neither prediction direction separates it. Arm 0 has a single tie of mass 100 and fifty event-free followers. The event contributes -0.75 to the signed score and its square is credited once. The following independent calculation uses only the standard library.

```python
from statistics import NormalDist
z = NormalDist().inv_cdf(0.975)
one = (0.2 * (1 - 0.025 ** (1 / 10)) / z) ** 2 - (0.75 / 100) ** 2
zero = ((1 - 0.025 ** (1 / 50)) / z) ** 2
print(one + zero)
# 0.0022514982885479744
```

The high-correlation fixture asserts r > 0.3 and skew_t. The same disjoint records on a low-correlation pair retain MOVER with zero addition.

I ran the following mutations individually in memory, restored the original function and checked the clean test. All failed as intended.

| Mutation | Check detecting it |
| --- | --- |
| Drop followers with nonpositive coefficients | Added variance |
| Order by signed weight | Added variance |
| Take absolute values in the score | Signed residual vector |
| Remove residual credit | Added variance |
| Order by mass alone | Added variance |
| Add the part to a MOVER contrast | Low-correlation control |
| Use curve-only SE for the reported bootstrap half-width | Band width |

The first unsigned-score mutation run left the test's imported function reference unchanged. I corrected the mutation harness to update both references. For the band mutation I used the unwrapped method's globals so the test ran through the actual calculation. No mutation remains.

## Fit and bootstrap checks

| Row | r | Usual leverage | without_arm_leverage | Interval | Addition | Maximum curve reconstruction error |
| --- | ---: | --- | --- | --- | ---: | ---: |
| RZ01 | 0.0024165302 | experimental | supported | MOVER | 0 | 4.45e-16 |
| RZ02 | 0.0112432227 | experimental | supported | MOVER | 0 | 1.78e-15 |

Both fits have disjoint records. Adding the signed parts to the centered targeted arm difference reconstructs the curve, including the missing-outcome case. For each leverage setting the labels, correlations, interval scales, point values, added variances, plug-in standard errors and plug-in intervals match 84ef74136 byte for byte.

The calibrated propensity and bootstrap logic already match rev 14. The existing calibrated residual and identity-resample checks ran. The new IPSI band test uses 24 replicates and a nonzero supplement. It checks that the half-width equals the critical value times the reported SE and exceeds the critical value times the curve-only SE. The individual replicates remain studentized by their curve-only SE.

## Comparison and commands

The checkout started at 42c8f40cb. The git archive attempt lacked object 300e65118a763f5727b379ffefd0fcdccc5c2f15. With lazy fetching disabled I extracted all 408 source blobs of 84ef74136 via git ls-tree and git cat-file --batch. No network fetch was made.

For the correlated contrast fixtures and longitudinal drift fit I recorded hexadecimal estimates, supplements, SEs and limits, plus shapes, dtypes and byte hashes of the record columns. All 1,887 snapshots matched exactly. I also instrumented the ordinary group calculation in memory on each source tree to record the node, level, sign and complete follower mask. All 597 masks matched byte for byte. These comparisons cover the fixtures run.

P and R stand for the supplied Python and Ruff. Pytest ran with -p no:cacheprovider and separate scratch --basetemp directories. The 58-file list in scratch (rzfiles.txt) selects test filenames containing riesz, bootstrap, band or serializ, plus test_correlated_contrast_interval, test_separable_contrast_variance, test_fold_average_record, test_hidden_variance_refits and test_study_source_columns. It includes the saved-size test and its mutation control.

```text
P -m pytest -q tests/unit/test_riesz_hidden_variance.py
4 passed in 4.76s
P rzcompare.py <tag> <source>  (merge and current)
snapshots 1887
P rzmasks.py <tag> <source>  (merge and current)
597
P rzlabels.py <source>  (merge and current)
False supported RZ02 mover 0.011243222703405378 0.0 0.11139694506891312 0.05549400296486373 (0.001672659691335926, 0.217459939976334)
P -m pytest -q -n 7 --dist loadgroup @rzfiles.txt --tb=short
44 failed, 2302 passed, 1033 warnings in 461.62s (0:07:41)
CLEVERLY_TEST_TIER=static P -m pytest -q -n 8 --dist loadgroup tests/unit --tb=short
15 failed, 12060 passed, 1 skipped in 214.81s (0:03:34)
R check .
All checks passed!
R format --check .
4025 files already formatted
P -m mypy --cache-dir <scratch-cache>
Success: no issues found in 412 source files
git diff --check
No output
```

## Limits

All 44 targeted failures require missing study artifacts. There were 43 FileNotFoundError cases and one explicit lean-checkout error for adaptive_iptw. The counts are 37 in test_band_rerun, four in test_band_shortfall_reading, two in test_band_t_reference_design and one in test_band_scale. No Riesz, bootstrap, serialization, X334 or saved-size test failed.

The static tier had 13 Bash E_ACCESSDENIED failures in test_ci_scope_sites and two missing continuous-time longitudinal study data failures in test_red_cell_ledger. Git warned "Permission denied" for the user git/ignore file. I did not bypass those denials. The initial PowerShell commands stalled and later exited. I used the Windows command shell for the build. No study refits, commit or push. Scratch remains.
