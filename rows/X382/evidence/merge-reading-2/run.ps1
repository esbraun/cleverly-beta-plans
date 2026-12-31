# Run from the folder containing the checkouts and env.
$ErrorActionPreference='Stop'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMEXPR_NUM_THREADS=$env:BLIS_NUM_THREADS='1'
$env:TEMP=$env:TMP="$PWD\tmp"
function Invoke-ReadingScript($tree,$scriptName) {
    $env:PYTHONPATH="$PWD\$tree\src;$PWD\$tree"
    & env/Scripts/python.exe "$PSScriptRoot/$scriptName.py" $tree
    if ($LASTEXITCODE -ne 0) { throw $scriptName }
}
foreach ($tree in 'before','tmle') {
    foreach ($name in 'replay','controls','matrix') { Invoke-ReadingScript $tree $name }
}
foreach ($name in 'verify','five','edge','scan','narrow','focused') { Invoke-ReadingScript tmle $name }
