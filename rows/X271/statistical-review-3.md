Merge after fixes. 0 blockers, 0 majors, 0 minors, 0 nits.

# X271 statistical review 3

Repeat static claim review of f0ae5a4befc through 92ddf74ca52 against plan rev 3 and review 2. I excluded the upstream changes in merge 9459d1b8433 and checked the interactions with its arm restrictions. GCP retests are separate and pending. I ran no local tests.

## Verified, no finding

- The larger samples in tests/unit/test_point_contrast_arithmetic.py:23-65,251-255, test_point_contrast_support.py:28-59 and test_point_ratio_routes.py:80-95,138-240 change unit fixtures only. The clustered control keeps the unequal cluster sizes and reduces treatment selection. The balanced callback control still requires a nonzero contrast and supported parents (test_point_callback_kinds.py:10-35). No study, calibration claim, floor or nuisance eligibility criterion changes.
- The callback and native ATE use different leverage corrections. The witness compares equal point estimates and checks the callback limits against the explicit arm difference, requiring separation from the native MOVER limits (test_point_contrast_support.py:208-223). The means-only T12 negative retains the input reference and differs from the fitted ratio (test_point_contrast_arithmetic.py:386-398). The optional centring check still rejects a missing counterpart before comparing arrays (src/cleverly/estimators/base.py:150-174).
- For fixed prevalence, the log ratio projection and the design I within-stratum centring map are linear in the curves at the fitted means. Reconstruction applies leverage once at design weights, then maps the report, matching the native order. Design II retains the matched cluster curves (estimators/base.py:1470-1525, estimators/two_phase.py:2018-2065,2101). The iid comparisons and 8,000-set positive require registered RR agreement. At 2,000 sets the treated arm restriction must survive agreement. Neither design licenses OR (test_point_ratio_routes.py:19-61,138-161, _support_rows.py:457-462).
- Direct Riesz lacks an effective arm count. Both post-fit ratios must retain that restriction on both reports even when the numerical intervals agree. The analytic twin remains a positive control. This separates the measured RR cell from fit eligibility (test_point_ratio_routes.py:36-95, estimators/_arm_leverage.py:936-942, estimators/base.py:1373-1400).
- Both T54 rows remain explicitly denied RR and OR. The inventory now pins P1 and absence of derived support, consistent with the adjustment evidence (_support_rows.py:4863-4896, test_point_contrast_support.py:503-540). Removing the provenance sentence from plain text leaves the underlying reason intact (_summary/_estimates.py:243-248, test_point_callback_kinds.py:30-35). The Wald paragraph split changes no null or reference.

## Findings

None remaining in this scope. No further statistical fixes requested.
