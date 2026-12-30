param($scriptName, $rev="head", [int]$count=1)
$ErrorActionPreference="Stop"
$env:PYTHONDONTWRITEBYTECODE="1"
$env:PYTHONPATH="$(Resolve-Path tmle/src);$(Resolve-Path tmle)"
$env:TEMP=$env:TMP="$(Resolve-Path tmp)"
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS="1"
$OutputEncoding=[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false)
$files=@{}
if ($rev -ne "head") {
    $paths=git -C tmle diff --name-only $rev ad1c3101 -- src
    if ($LASTEXITCODE -ne 0) {throw "diff failed"}
    foreach ($path in $paths) {
        $files[$path]=(git -C tmle show "${rev}:$path") -join "`n"
        if ($LASTEXITCODE -ne 0) {throw "show failed"}
    }
}
$files | ConvertTo-Json -Compress | env/Scripts/python.exe "$PSScriptRoot/$scriptName.py" $rev $count
if ($LASTEXITCODE -ne 0) {throw "probe failed"}
