param([switch]$SmallOnly)
$ErrorActionPreference="Stop"
$root=(Resolve-Path "$PSScriptRoot/../../../../..").Path
Set-Location $root
$env:PYTHONDONTWRITEBYTECODE=$env:OPENBLAS_NUM_THREADS=$env:MKL_NUM_THREADS=$env:OMP_NUM_THREADS=$env:NUMEXPR_NUM_THREADS="1"
$env:GIT_NO_LAZY_FETCH="1"
function Invoke-Check($tree,$script,$arguments) {
    $env:PYTHONPATH="$root/$tree/src;$root/$tree"
    $lines = & env/Scripts/python.exe "$PSScriptRoot/$script.py" @arguments
    $code=$LASTEXITCODE
    $lines | Select-Object -Last 3
    if ($code) {throw "$tree $script failed"}
    [IO.File]::WriteAllText("$PSScriptRoot/r6-$script-$tree.txt",($lines -join "`n")+"`n")
}
if (-not $SmallOnly) {
foreach ($t in "before","tmle","base") {
    Invoke-Check $t laws @($t)
    Invoke-Check $t bits @($t)
    Invoke-Check $t compare @($t)
}
Invoke-Check tmle smoke @()
Invoke-Check tmle mutate @()
}
if (-not $SmallOnly) { Invoke-Check before small_runs @("before") }
Invoke-Check tmle small_runs @("tmle")
if ((Get-FileHash "$PSScriptRoot/runner-brief.md").Hash -ne (Get-FileHash "scratch/runner-brief.md").Hash) { throw "runner brief mismatch" }
foreach ($t in "base","before") {
    if ((Get-FileHash "$PSScriptRoot/bits-$t.txt").Hash -ne (Get-FileHash "$PSScriptRoot/bits-tmle.txt").Hash) { throw "unaffected estimates differ" }
}
$counts = foreach ($file in "smoke.txt","r6-smoke-tmle.txt") {
    ((Get-Content "$PSScriptRoot/$file" | Where-Object {$_ -match " seconds "}) -replace " seconds .*","") -join ", "
}
if ($counts[0] -ne $counts[1]) { throw "row counts changed" }
$counts[0]
