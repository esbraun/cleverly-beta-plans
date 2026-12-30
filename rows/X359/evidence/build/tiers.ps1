param([string]$Tag,[string[]]$Runs=@("new","callers","static"))
$ErrorActionPreference="Stop"
$root=(Resolve-Path "$PSScriptRoot/../../../../..").Path
Set-Location "$root/tmle"
$env:PYTHONDONTWRITEBYTECODE=$env:OPENBLAS_NUM_THREADS=$env:MKL_NUM_THREADS=$env:OMP_NUM_THREADS=$env:NUMEXPR_NUM_THREADS="1"
$env:GIT_NO_LAZY_FETCH="1"
$env:PYTHONPATH="$root/tmle/src;$root/tmle"
$env:PYTEST_ADDOPTS="-o cache_dir=$root/tmp/cache"
$p="$root/env/Scripts/python.exe"
& $p -c 'from pathlib import Path; import cleverly; f=Path(cleverly.__file__).resolve().relative_to(Path.cwd()); print(f); assert f==Path("src/cleverly/__init__.py")'
if ($LASTEXITCODE) {throw "wrong checkout"}
foreach ($run in $Runs) {
    $env:CLEVERLY_TEST_TIER=$null
    $files = @(switch ($run) {
        "new" { "tests/unit/test_drtmle_projection_once.py" }
        "callers" {
            Get-Content "$PSScriptRoot/selected.txt" | Where-Object {$_ -match "projection|test_reduction_alternation|test_point_memory_guard" -and $_ -notmatch "projection_once"}
            Get-Content "$PSScriptRoot/baseline.txt" | Where-Object {$_ -match "test_support_rows|test_in_sample_donsker_gate|test_refusal_codes"}
        }
        "reader" { $env:CLEVERLY_TEST_TIER="static"; "tests/unit/test_longitudinal_mixed_node_sites.py::test_every_one_column_treatment_read_sits_in_a_dispatching_function" }
        "static" { $env:CLEVERLY_TEST_TIER="static"; "tests/unit" }
    })
    $workers = if ($run -in "callers","static") {"-n","2","--dist","loadgroup"}
    $log="$root/tmp/$Tag-$run.txt"
    & $p -m pytest -q --tb=short "--basetemp=$root/tmp/$Tag-$run" @workers @files *> $log
    $summary = @(Get-Content $log | Where-Object {$_ -match "^(FAILED |ERROR |SKIPPED |[0-9]+ (failed|passed))"})
    $summary | Select-Object -Last 6
    [IO.File]::WriteAllText("$PSScriptRoot/r6-$run.txt",(($files + $summary) -join "`n")+"`n")
    if (!$summary) {Get-Content $log -Tail 12; throw "no summary"}
}
