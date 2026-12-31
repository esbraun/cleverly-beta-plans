. "$PSScriptRoot/setup.ps1"
$env:M4_END=[DateTimeOffset]::UtcNow.ToUnixTimeSeconds()+3600
function Invoke-List($name,$selection) {
    if ([DateTimeOffset]::UtcNow.ToUnixTimeSeconds() -ge [long]$env:M4_END) {return}
    $params=@('-q','--tb=short','-o',"cache_dir=$root/tmp/m4cache","--basetemp=$root/tmp/m4-$name")
    if ($name -ne 'rules') {$params+=@('-n','2','--dist','loadgroup')}
    Write-Output "$name $(Get-Date)"
    & $py "$s/run.py" @params @selection *> "$s/$name.txt"
    Get-Content "$s/$name.txt" -Tail 4
}
function Get-Modules($names) {
    $names.Split(' ',[StringSplitOptions]::RemoveEmptyEntries) | ForEach-Object {"tests/unit/test_$_.py"}
}
$env:CLEVERLY_TEST_TIER='static'
Invoke-List static @('tests/unit')
Remove-Item Env:CLEVERLY_TEST_TIER
$core=Get-Modules 'x334_design hidden_flag correlated_contrast_interval hidden_variance_refits boundary_node_mass boundary_node_reach boundary_node_variance adaptive_iptw_support hazard_walk_blocks hazard_limit_targets longitudinal_record_memory longitudinal_memory_guard longitudinal_memory_guard_pooled longitudinal_memory_guard_joint longitudinal_memory_guard_drift continuous_longitudinal_memory continuous_survival_memory survival_memory survival_ctmle_memory_guard targeting_curve_memory'
Invoke-List core ($core+@('--deselect=tests/unit/test_x334_design.py::test_flag_and_parts_on_a_nonzero_fit'))
Invoke-List rules @('tests/unit/test_method_evidence.py','-k','TestDeclaredRules')
$shared=Get-Modules 'parameter_owners drtmle_projection_once drtmle_projection point_tuned_caps point_memory_guard replicate_weights_longitudinal unseen_history_status longitudinal_cluster_status cumulative_bound_omission support_reason_text support_rows asymmetric_default asymmetric_audit riesz_hidden_variance separable_contrast_variance correlated_contrast_interval_design thin_node_supplement_design hazard_time_varying_multinode hazard_msm'
Invoke-List shared ($shared+@('--deselect=tests/unit/test_thin_node_supplement_design.py::test_a_key_writes_every_arm_and_the_gates_read_them_back','--deselect=tests/unit/test_thin_node_supplement_design.py::test_the_primary_row_is_the_shipped_interval_of_the_primary_cell'))
