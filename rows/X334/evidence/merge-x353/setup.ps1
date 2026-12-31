$root=(Get-Location).Path
$py="$root/env/Scripts/python.exe"
$s="$root/scratch/merge4"
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONUTF8='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
$env:TMP="$root/tmp"
$env:TEMP="$root/tmp"
$env:MPLCONFIGDIR="$root/tmp/m4mpl"
function Set-CheckTree($tree) {
    Set-Location "$root/$tree"
    $env:PYTHONPATH="$root/$tree/src;$root/$tree"
}
Set-CheckTree tmle
