Verdict — statistical claims pass. No remediation required.

0 blockers, 0 majors, 0 minors, 0 nits.

Repeat of claims-review.md, which had no findings to remediate. Scope limited to the five documentation changes in 784b6ea1f54..6cfdf9b6b04 and their corresponding behavior. Source paths below are relative to src/cleverly. This was a read-only inspection of code and tests. No tests or studies ran.

## Verified, no finding

- technical-reference/longitudinal-tmle.md lines 888 and 915–938 and point-treatment-tmle.md lines 3201–3207 distinguish the requested core from the surviving quantiles. learners/density.py lines 163–184, 332–349, 447–507 and 554–558 implement the default, remove duplicate boundaries and retain every surviving edge during refinement. With 20 requested intervals and three distinct quantile boundaries, the two surviving bins pass through refinement unchanged. Fewer than three boundaries raise a data error.
- technical-reference/nuisance-learners.md lines 720–727 match learners/density.py lines 1780–1800 and 2463–2473. Explicit edges supply only the final count. For generated grids, _support.py lines 4751–4767 and 4797–4813 reject unknown or inconsistent counts and loss to ties for T21, even if refinement restores the requested total. See tests/unit/test_density_reconstruction.py lines 746–753 and test_policy_map_label.py lines 422–431 and 991–994.
- user-guide/policies.md lines 79–97 and settings.md line 54 describe the route and its starting count. With the route unset, specifying bins selects density. An explicit classifier conflicts with that setting (_ratio_route.py lines 120–138 and 170–183). See estimators/_nuisance.py lines 3275–3300, longitudinal/sequential.py lines 3133–3179 and estimators/dose_response.py lines 1687–1727. The longitudinal training fold can reuse explicit edges from the at-risk grid. The count inequality describes a generated grid with a known surviving count.
- The corrected log polygon permits small shifts to change the ratio without promising they always do (learners/density.py lines 1191–1211). The learner guidance points to checks and leaves validation with the analyst. The revisions make no new learner certification, coverage or comparator claim.
