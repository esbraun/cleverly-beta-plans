Merge after fixes. No fixes required for this sync.

0 blockers, 0 majors, 0 minors, 0 nits.

Independent repeat review of audit/x218 at 4524f51cffe against adcc87b0008 (reviewed X218) and bd9cb302d16 (main through X217). Scope is the integration delta, including automatically merged overlaps. Earlier X218 implementation, claims and memory reviews cover unchanged work.

## Verified, no finding

- The remerge diff shows one textual conflict in influence.py. Accepting main there alone would have left two independent keywords in support_for. The resolution also updates _support.py, results.py and the direct policy tests. A Python AST comparison against adcc87b0008 identified exactly the same calls after keyword normalization in inference stamping (1), bootstrap attachment (1) and test_policy_map_label.py (5, including the nameless negative control). The Wald restriction matches main's AST unchanged.
- For stacked T53 with ate, ey1 and ey0, only ate passes the measured Wald target check. The rule stays conditional on Wald kind and a restricted row. test_option_outcome_by_arm_witness.py checks mixed reports, repeats and retargeting. The sparse arm path passes estimate.name before adding the experimental label and retaining the stronger status. X216's arm handling and X151's calibrated discrete variance mechanism do not change the fitted dose grid. X217's longitudinal target checks remain separate from point shift eligibility.
- At 20 intact T21 core bins the capped +0.5 versus natural difference in either direction gets only the both-correct Python property qualification. A mean or absent key fails that check. At 320 the measured means and differences retain primary eligibility. The fitted map, reference, route and grid checks still precede stamping on replay. A changed receiving estimator cannot confer a missing fitted grid. The learned density row still requires explicit 40 and stacked fitting. No new learner setting or class gate.
- Bootstrap summaries pass the individual draw key and explicit kind. The 20-bin contrast avoids the mean's gap without licensing a bootstrap interval. Rebuilt bands check all retained draws for the two density rows and deduplicate existing gaps while preserving newly discovered ones. Policy tests retain the missing-diagnostic, changed-reference, fitted-route, bootstrap and rebuilt-band controls.
- Compared overlapping support rows, docs and fixtures to main. The 320-bin positive case replaces an ineligible five-bin configuration. Boundary, tie and unknown-grid negatives remain. The two study-importing tier entries retain every-interpreter coverage. No weaker floor, exemption, artifact change or new statistical claim. The edited pages retain the distinctions between requested, surviving and refined counts and between property and comparator evidence. Prior numerical verification is in sync-review.md.
- Worker fix c44b4ff648e survives in test_atmle_parallel.py. The PID barrier imports the package on both workers before VmRSS sampling. Both bounds remain. The retained-array accounting controls coexist with that test and the maximum of both phase measurements still has to fit the prediction.
- git diff --check bd9cb302d16 4524f51cffe passed. Static review and short AST checks only. The parent owns runtime, docs-impact and CI gates. No studies ran.

## Findings

None.
