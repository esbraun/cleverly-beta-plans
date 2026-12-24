Implement

Reviewed plans `c8af43684c55a013a69c86427cbc5c07da5cbf19` against library `b8da26d12e79ef2aeb272c4f4359bf7341aab83f`. Zero blockers, zero majors, two minors, zero nits. Correct the two inventory entries in this row. This is a static repeat under guide/process.md, limited to the previous review, its remediation and the changes since `c40b4e73c48d` in plan.md, diagnostic-design.md and study-impact.md. No fit, smoke, pilot, probe or study ran. This review does not authorize a run.

## Verified claims

Library modules below are relative to src/cleverly or tests/studies.

| Claim | Verdict |
| --- | --- |
| B1, support veto | No finding. estimators/_propensity_calibration.py 477–527 encodes conditional odds relative to the reference. estimators/_arm_leverage.py 249–258,270–374,463–528,851–918,967–995 and _inference_status.py 289–300 confirm a 160 in-sample floor, minimum marginal count for ordinary contrasts and pooled flat plus carrier count for conditional labels. Carrier-only factor changes need not imply a label transition. Check all references and both directions on the final bounded arrays as planned. |
| B1, concentration and parity | No finding. inference/influence.py 1356–1398,1644–1711,1769–1773,1865–1867,1895–1897 confirms that the separate members determine concentration without residuals. Testing before status precedence is conservative. The two-group example recovers the prior review's count calculation. Pooling rescales by (20/.4 + 180/.6)/400, yielding the stated inverse weights. The balanced signs remove centring as an explanation. Exercise both stored and recomputed paths at estimators/tmle.py 5213–5225,5255–5260,9930–10016 and the remapping at estimators/two_phase.py 1455–1468. |
| M1, progression | No finding. The unrestricted test and Guarded screen now have distinct readings. The latter counts target-specific carrier sets over all planned keys, keeps unchanged numeric pairs at zero and distinguishes refusals, missing rows and support. evidence/schema.py 54–84, omitted_variable_bound_plugin.py 1134–1158, omitted_variable_bound_plugin_properties.py 84–100 and sparse_arm_support.py 1707–1711 support the distinctions. The favorable sign calculation uses .010 sqrt(144)/.030 and the union calculation needs no cross-target independence. It is a planning approximation. |
| M2, changed-fit protection | No finding at plan level. sparse_arm_support.py 515–516,598–602,690–702 and sparse_arm_support_laws.py 80–112,214–265 support Law 21. tests/canonical/sparse_arm_support/registered-report.txt 40–42 shows historical support only. The additional subset requires actual weight movement as well as a partition change. The matched comparison and separate support stop prevent gains by dropping hard draws. The registered M1 width ratio agrees with sparse_arm_support.py 1723–1730,2338–2355. |
| M2, weighted law | No finding. The independent weight cancels from each normalized target. Symmetry interchanges the two orientations. For the carrier plus flat block the second and fourth moments before weighting are E[(1−p)²/p + 1−p] and E[(1−p)⁴/p³ + 1−p], giving the stated expressions. The proposed logistic g and Q include the generating terms. Law 21 retains the c1 interaction logistic Q and logistic g. These are study nuisance choices with no new shipped learner or certification. The observed discordance stop supports only the operational claim. |
| M3, inventory | Two minor corrections below. Registry return entries occupy evidence/registry.py 950–1179. A static name check found no missing manifest directory, including auxiliaries. From the library root, with $content the raw study-impact.md text, `$names = Get-ChildItem tests/canonical -Directory | Where-Object { Test-Path "$($_.FullName)/manifest.json" }` then `$names.Count` returned 238 and `($names | Where-Object { !$content.Contains(([char]96 + $_.Name + [char]96)) }).Name` returned nothing. This checks names only. Route checks include band_t_reference.py 160–188,646–653 and its method evidence 140–141, evalue_limit_coverage.py 11–50, marginal_bound_coverage.py 153–169, cvtmle_properties.py 38–106 and sparse_arm_support.py 427–464,598–658. The original-key projections and separate sparse ownership agree with docs/development/method-benchmarking.md 679–710 and tests/canonical/reruns-pending.md. |
| m1, declarations and sampling | No finding. data/causal_data.py 859,871,980,990,1210,1231,1341–1347,2073–2078 and ovb_limit_coverage.py 282–308 support the explicit declaration and inner PSU exclusions. estimators/two_phase.py 887–920,1799–1802,2059–2074 supports full replay, measured-row truth and the separate prevalence direction. datasets/synthetic.py 1810–1817 confirms probability order. |
| m2, documentation and parity | No finding. _case_control_known_prevalence_law.py 171–172,203–225, docs/technical-reference/index.md 37 and evidence.md 117–121 agree. Plan §4 now separates numeric parity from exact branch and threshold readings. |

## Findings

1. **Minor.** study-impact.md 40 already identifies the K1 path and requires upgrading Check when an exposed gate is found. That condition is met now. _atmle_laws.py 921–958 returns the in-sample ATE SE. adaptive_tmle_trial.py 354–356,404–418 builds the pooled control interval with it, and 583–605,631–632 gates its exact coverage upper endpoint. The trial-only RMSE comparison is distinct. Mark adaptive_tmle_trial **stands, P** and project K1 on the a1b keys against the original coverage floor. This applies the existing rule without changing rerun eligibility.
2. **Minor.** study-impact.md 54 reverses the fold counts. calibration_slope_warning.py 55,314 uses three and inverse_weight_calibration.py 128,549 uses ten. Reverse the numbers. Both remain unaffected.

## Before any run

Retain the separate quantitative design reviews. For the diagnostic check exact mechanism power, numeric availability, change tails and joint progression under dispersion sensitivity. For safety review the pilot first, then forecast the actual near-floor changed denominators and joint coverage, discordance, failures and sparse controls with pilot uncertainty. Neither the true-score count limits nor the favorable power illustrations establish feasibility. Reconcile X313 and the active predicates before acceptance. Keep all runs on the authorized GCP launcher.

## Remediation

| Finding | Decision | Change |
| --- | --- | --- |
| 1 | Adopted | Marked adaptive_tmle_trial for paired K1 projection on a1b because the control reads the affected standard error. |
| 2 | Adopted | Corrected the two fold counts in study-impact.md. Both routes remain excluded. |
