$ErrorActionPreference = "Stop"
$root = (Resolve-Path "$PSScriptRoot/../../../../..").Path
Set-Location $root
$env:PYTHONDONTWRITEBYTECODE = "1"
$env:GIT_NO_LAZY_FETCH = "1"
$env:OPENBLAS_NUM_THREADS = "1"
$env:MKL_NUM_THREADS = "1"
$env:OMP_NUM_THREADS = "1"
$env:PYTHONPATH = "$root/tmle/src;$root/tmle"
$paths = @("estimators/tmle", "estimators/drtmle", "estimators/targeting", "estimators/reduced",
    "estimators/iptw", "inference/influence", "inference/replicate", "targets/base",
    "_support", "_support_families/_build", "_support_families/_projection",
    "_inference_status", "validation/score", "validation/drtmle", "validation/_fit_record",
    "validation/_learner_assessment", "validation/_score_summary", "_summary/vocabulary",
    "estimators/_method_summary", "effect_modification", "assessment", "sensitivity/positivity",
    "sensitivity/_tilt_targeting", "fluctuation/mechanism", "fluctuation/reduced")
$files = $paths | ForEach-Object { "src/cleverly/$_.py" }
$lines = @(
    git -C plans rev-parse HEAD
    git -C base rev-parse HEAD
    git -C tmle branch --show-current
    git -C tmle rev-parse HEAD codex/x366
    git -C tmle diff -U0 3e2fe8ff7 fcae02df9 -- $files | Select-String '^(diff --git|@@)' | ForEach-Object { $_.Line }
    foreach ($file in $files) {
        $file
        Select-String -Path "base/$file" -Pattern 'def (_solve\(|_solve_rows|_solve_reduction|_reduction\(|_estimates_for|_uses_corrections|_foldwise|_inference_status|_nuisances|_plan_extras|_fit_reduced|_refuse_classifier_regression_slots|_reduction_configuration_refusal|_in_sample_learners|_term_rows|group_clipping|fit_reduced|_replace_families|bounded_gr1|reduced_correction_parts|correction_parts|effect_modification_coefficients|solve_with_reduction|outcome_carry|slabs_of|bounded_status|precedent_status|projection_refusal|_check_drtmle|_validate_drtmle_settings|_reduction_submodel|_fixed_basis_transforms|_score_equations|score_verdict_support)|class (ReducedSet|ReducedFit|ReductionFluctuation)|GUARD_SENTENCES|needs_reduction\(|TargetContext\(|effect_modification_coefficients\(|solved_corrections|g_bounds_for\(|corrections=corrections|fluctuation.reduction is not None|kept_roles =|estimator._foldwise|DRTMLE_CURVE_TOOLS_REFUSAL' | ForEach-Object { "$($_.LineNumber) $($_.Line.Trim())" }
    }
)
[IO.File]::WriteAllText("$PSScriptRoot/sites.txt", ($lines -join "`n") + "`n")
Get-Content "$PSScriptRoot/sites.txt" -Tail 2
& env/Scripts/python.exe "$PSScriptRoot/compare.py"
exit $LASTEXITCODE
