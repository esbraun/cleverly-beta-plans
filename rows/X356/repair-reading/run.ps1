param([string]$tree,[string]$job)
$env:PYTHONDONTWRITEBYTECODE="1"
foreach($key in "OMP","MKL","OPENBLAS","NUMEXPR","BLIS","VECLIB") {Set-Item "Env:${key}_NUM_THREADS" "1"}
$env:LOKY_MAX_CPU_COUNT="1"
$env:PYTHONPATH="$(Resolve-Path $tree)/src;$(Resolve-Path $tree)"
$env:TMP=$env:TEMP="$(Resolve-Path tmp)"
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD="1"
$env:PYTHONHASHSEED="0"
& env/Scripts/python.exe -B -u scratch/reading/entry.py $tree $job
exit $LASTEXITCODE
