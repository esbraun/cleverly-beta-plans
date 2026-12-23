Merge after gates. No fixes required for this sync.

0 blockers, 0 majors, 0 minors, 0 nits.

Independent repeat review of f702405c10e against 4524f51cffe and e4a8e5bc0d9. Scope follows the previous sync217 review and covers the integration delta through #1271.

## Verified, no finding

- The remerge diff and intersection of changed paths against the two parents agree on exactly two overlaps. In _support.py, band_support removes density or T21 gaps already reported by experimental members and retains new reconstruction failures. The subsequent kind check reads uncounted_arm_reasons from the original members. In inference/results.py, attach_bootstrap passes both the individual estimand key and that estimate's missing-count override, retaining explicit kind selection.
- For a 20-bin known in-sample T21 fit, the fitted shift versus natural contrast avoids the property gap while each mean and a missing key fail. The contrast's qualification remains limited to Python property evidence with both nuisances correct. Bootstrap eligibility is separate. test_policy_map_label.py checks the per-key bootstrap split, retargeting with a changed reference, and rebuilt bands with a missing diagnostic on a later draw. The 320-bin and learned density routes are unchanged by the sync.
- X302's _sparse_support retains estimate.name. A missing DirectRiesz count selects the unavailable sentence, a measured shortfall keeps the default, and a higher-priority shown status retains its own reason. Longitudinal replay propagates the count flag to the nested record. The explicit reference df path in influence.py and _summaries.py agrees for one row per cluster. test_support_reason_text.py includes counted, missing, precedence, history, band and bootstrap controls. Both inference guides describe the missing count without claiming a correction.
- X217's restricted Wald check still reads the named target only for Wald intervals. A trial git merge-tree against newer main 1abb300e101 (#1265, X219) succeeded at f644b27a1cd. Its T54 stacked ATE restriction coexists with T53, with T54 confined to P1 and its in-sample means retained. X219 is outside the reviewed commit.
- #1271 restricts the second full-column read to selected groups holding moved cells and restores the original screen indices before applying recomputed coverage. test_interval_audit.py puts the judged group last and requires complete row equality. The 6075 to 2338 change in tests/memory_budget.py is a scheduling measurement. The verdict rule, coverage floor and mutation control remain. No integration-specific exemption, threshold change, new learner condition, artifact or expanded statistical claim.
- git diff --check e4a8e5bc0d9 f702405c10e passed. Static review and Git comparisons only. The parent reported 215 short checks passing so far and green Ruff checks. Broader GCP and CI gates remain pending. No study ran.

## Findings

None.
