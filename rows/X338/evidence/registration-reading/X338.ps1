# Run in the shared workspace. No fits. Read source before installed packages.
$ErrorActionPreference='Stop'
$env:PYTHONPATH="$(Resolve-Path tmle/src);$(Resolve-Path tmle)"
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
$env:VECLIB_MAXIMUM_THREADS='1'
$env:NUMEXPR_NUM_THREADS='1'
$env:BLIS_NUM_THREADS='1'
$env:GIT_NO_LAZY_FETCH='1'
$env:GIT_ALLOW_PROTOCOL=''
$python='env/Scripts/python.exe'
& $python -c "from pathlib import Path; import cleverly; assert Path(cleverly.__file__).resolve().is_relative_to(Path('tmle/src').resolve())"
if ($LASTEXITCODE -ne 0) { throw 'Source checkout required' }
foreach ($name in 'msm-cumulative-bound','msm-projections','validation-grid','working-model-few-events','_msm_cumulative_bound_law','rare-failures','test_method_evidence_subset','test_method_evidence') {
    Write-Output "Checking $name"
    & $python "scratch/$name.py"
    if ($LASTEXITCODE -ne 0) { throw "$name failed" }
}
& .\scratch\rare-failures.ps1
