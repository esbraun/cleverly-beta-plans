implement

# X317 independent plan review, revision 1

Plans cc1603598b4c293018fe5bdd289e3ac80496bf06. Library b8da26d12e79ef2aeb272c4f4359bf7341aab83f.
Blockers 0, majors 0, minors 0, nits 0.

| Plan claim | Verdict |
| --- | --- |
| Direct evidence is required for the statistic | Verified. In longitudinal/structural.py:888–915,3094–3119 the level adds the reference curve, feature averaging and loaded coefficient curves. Difference curves cancel the common reference. Marginal coefficient checks miss cross-covariances. Neither a blip nor ey_reference licenses a separately named regimen statistic. No change to identification, equations, linear remainder, estimated-index conditioning or withholding. |
| X221 matching and limits | Verified in _support.py:3419–3446,4238–4261,5844–5891. Reversal preserves a scored pair and a scored interval covers its point. The configuration gate still distinguishes t from normal. No extension to custom functions or bands. |
| Two-node and repeated | Verified against structural_nested_mean_laws.py:309–312,347–560 and the committed checks below. S2 contributes levels 10 and 11 and D11, H level 11 and D10 and D11, P level 01 and D11, M D11. N corroborates D11 only and has no independent licensing citation. L has no plan. Repeated.py (structural_nested_mean_repeated.py:17–54,243–250) and _support_rows.py:7252–7328,7408–7525 separate the single five-fold arm from repeated primaries and unsuffixed cells. |
| Other rows | Verified from the same setups and checks. S3 has only D111 and D101. K has level 12 and D12 and D21. C has the mid level and both differences from zero. Weighted and clustered have level 11 and D11. D uses the matching all-zero path. |
| Thin evidence | Verified in snmm_clustered_thin.py:131–144,218–244,341–345,373–384,545–564,627–629 and test_support_dispositions.py:151–163. Only spread1 gates the two relevant thin intervals, a vs n and level_a. The latter needs the study truth. Positive includes width-only checks. The plan excludes these, diagnostic level_n, unequal clusters and dense40 from licensing. |
| Resolution and propagation | Verified in structural.py:1065–1129,2031–2050,2099–2154,3024–3137,4587–4596,4710–4785,5081–5086 and inference/influence.py:4441–4497. Qualifying after cluster restamping lets the precedent draw carry the correct record. Check it again at the median before bands. The generic _target_descriptors.py:123–146 loses dose values, so local exact tokens and recursive rendering in _support.py:6026–6040 are necessary. |
| Inventory and mutation tests | Verified against tests/end_of_study_targets.py, tests/studies/support_cases.py:252–270,1989–2045 and test_measured_target_inventory.py:47,505,562–577,613–855,887–955. The independent map must count rows before dictionary conversion at 651–654. The planned multiplicity, truth, citation, pass and placement checks catch a lost witness even when another setup scores the target. Descriptor, statistic, reference, visit, cause, interval and dose mutations exercise independent dimensions. |
| Runtime witnesses | Verified against test_structural_support.py:88–124,409,547,596, test_structural_deciding_clusters.py:834 and test_measured_targets.py:192–254. Mixed names make disabling qualification observable. Preserve split and t boundary controls, configuration misses, evidence on the original record, and numerical invariance. |
| Documentation and assessment | Verified the G42 exception in longitudinal-tmle.md:2371, structural-dynamic-effects.md:471–487,529,878, model-based-over-time.ipynb:464,813,825–834,873 and tutorial_semantics/model_based_over_time.py:185. The notebook uses D111 and two unscored levels. Searched docs and tests for G42, X317 and structural fits. No other notebook label change identified. No new fitted object, estimand, option, support key, sweep, plot or assessment operation. |
| Nuisances and studies | No new learner or learner-dependent decision. GLM and law N's early-stopped HistGradientBoostingRegressor and HistGradientBoostingClassifier are existing study nuisances. Their results remain descriptive of the study laws. Users retain selection and validation responsibility. No new statistical claim, study, power calculation or comparator needed. |
| Open questions | None. |

## Independent artifact check

PowerShell from the library root, with the primary estimands grouped by scenario and calibration names checked against the declarations. The counts include non-regimen estimates.

~~~powershell
foreach ($d in 'structural_nested_mean_study','structural_nested_mean_repeated','snmm_clustered_thin') {
    $p = Import-Csv "tests/canonical/$d/performance-tests.csv" | Where-Object implementation -like 'cleverly-*'
    $c = Import-Csv "tests/canonical/$d/properties.csv" | Where-Object {
        $_.role -eq 'positive' -and $_.property -match '^(interval|clustered_thin)_calibration$'
    }
    "$d $($p.Count) $($c.Count) failures=$(@(($p+$c) | Where-Object passed -ne True).Count)"
}
~~~

Output in primary, positive calibration, failed order

~~~text
structural_nested_mean_study 61 61 failures=0
structural_nested_mean_repeated 29 58 failures=0
snmm_clustered_thin 24 25 failures=0
~~~

## Findings

None. No studies or fits run.
