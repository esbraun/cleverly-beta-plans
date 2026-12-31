$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONPATH="$(Resolve-Path tmle/src);$(Resolve-Path tmle)"
$env:OPENBLAS_NUM_THREADS=$env:MKL_NUM_THREADS=$env:OMP_NUM_THREADS=$env:NUMEXPR_NUM_THREADS="1"
$env:TEMP=$env:TMP="$(Resolve-Path tmp)"
$priorCore=$env:OPENBLAS_CORETYPE
try {
 $env:OPENBLAS_CORETYPE=$null
 & env/Scripts/python.exe -B scratch/native.py | Set-Content -Encoding ascii scratch/native.out
 & env/Scripts/python.exe -B -u scratch/replay.py numeric
 if ($LASTEXITCODE) {throw 'numeric failed'}
 $env:OPENBLAS_CORETYPE='Nehalem'
 & env/Scripts/python.exe -B -u scratch/replay.py alternate cross
 if ($LASTEXITCODE) {throw 'cross failed'}
 $env:OPENBLAS_CORETYPE=$null
 & env/Scripts/python.exe -B -u scratch/replay.py faults check recovery edges evidence collect limits extra
 if ($LASTEXITCODE) {throw 'replay failed'}
} finally { $env:OPENBLAS_CORETYPE=$priorCore }
