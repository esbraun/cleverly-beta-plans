$env:PYTHONDONTWRITEBYTECODE='1'
$env:OMP_NUM_THREADS=$env:OPENBLAS_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMEXPR_NUM_THREADS='1'
$env:TEMP=$env:TMP="$pwd\tmp"
function Invoke-Probe($tree,$script) {
 $env:PYTHONPATH="$pwd\$tree\src;$pwd\$tree"
 env/Scripts/python.exe -u scratch/$script $tree
}

function Invoke-Group($tree) {
 $env:PYTHONPATH="$pwd\$tree\src;$pwd\$tree"
 env/Scripts/python.exe -u scratch/batch.py $tree @args
}
