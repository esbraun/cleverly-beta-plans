Merge after gates. No integration fixes required.

0 blockers, 0 majors, 0 minors, 0 nits.

Independent repeat review of 91fba57c472 against X218 ad1c98f2e27 and main 913b0c66feb. Scope is the integration of #1269 and #1283 since sync273.

## Verified, no finding

- From merge base 29ac96dbf48, the ordered additions and deletions per path match the opposite parent to merge diff in both directions, all 30 X218 paths and 85 main paths. Canonical artifacts match main byte for byte in Git. The six shared paths are the technical reference index, _support.py, _support_rows.py, estimators/tmle.py, inference/results.py and tests/tiers.py. Git remerge shows only three marker deletions at the tmle.py imports.
- In tmle.py density_learner_kind records the fitted route with splitting and bin choice. Both fit and replay call resolved_policy_maps. The other import, experimental_for, relabels continuous MSM coefficients and any nested pre-target record while preserving standing conditions. OutcomeTailWarning still reads only outcome conditions. For continuous treatment point_arms_read counts observed rows across clusters without creating a discrete treatment arm.
- A known in-sample +0.5 shift capped at 3 against natural clears the 20 intact core bin check only for the named difference, with Python property evidence when both nuisance models are correct. The means and a missing key fail. The 320-bin row retains both shifts and means. Missing diagnostics, ties, changed comparisons and the learned stacked route still have their own checks. test_policy_map_label.py covers reversal, later-draw failures, reconstruction, bands and bootstrap. attach_bootstrap still passes each name and kind separately. Cluster and outcome conditions survive reason replacement without granting bootstrap eligibility.
- X238 qualifies clustered, t and below-floor intervals independently of label. The technical reference index preserves both evidence descriptions. The new measured limits name T11.in_sample, T11.stacked and T12. The exempt reporting study licenses no row. Five positive red cells have named X238-rare-clusters dispositions. The shared evidence test still requires a matching study for the row, with each alias a singleton. Support surface tests check the distinct cluster note and retained experimental reason. Both X218 study-import tests remain on every interpreter and the X238 design joins the once tier.
- #1283 changes only test_density_projection.py. It measures both sides in one-thread CPU time, keeps both 512-redraw cases and the three-attempt bound, and requires every attempt to detect a 2048-redraw call priced at 512. No production timing change, new integration exemption, lowered floor, learner restriction or expanded claim.
- git diff --check against main passed. The first-parent comparison flags a trailing blank line in the incoming clustered_site_composition/run.log, identical to main. Static and Git checks only. Runtime, GCP and CI gates remain with the parent. No study ran.

## Findings

None.
