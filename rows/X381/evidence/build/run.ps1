param($tree)
$rest=$args
$root=(Get-Location).Path
$env:PYTHONPATH="$root\$tree\src;$root\$tree"
if ($tree -like 'scratch*') {$env:PYTHONPATH="$root\$tree\src;$root\tmle"}
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS='1'
$env:MYPY_CACHE_DIR="$root\tmp\mypy-$tree"
$env:RUFF_CACHE_DIR="$root\tmp\ruff-$tree"
$env:PYTEST_ADDOPTS="-p no:cacheprovider --basetemp=../tmp/$([guid]::NewGuid())"
$env:PATH="$root\env\Scripts;$env:PATH"
$env:PYTHONUTF8='1'
$env:TEMP=$env:TMP="$root\tmp"
$py="$root\env\Scripts\python.exe"
if ($tree -like 'scratch*') {Set-Location tmle} else {Set-Location $tree}
& $py -c "import cleverly, pathlib; p=pathlib.Path(cleverly.__file__).resolve(); assert p.is_relative_to(pathlib.Path(r'$root\$tree\src')); print(p.relative_to(r'$root'))"
if ($LASTEXITCODE) {throw "wrong import"}
& $py @rest
Set-Location $root
exit $LASTEXITCODE
