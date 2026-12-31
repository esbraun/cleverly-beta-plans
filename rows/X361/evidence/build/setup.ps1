param($tree='tmle')
$root=(Get-Location).Path
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONUTF8='1'
$env:OMP_NUM_THREADS=$env:OPENBLAS_NUM_THREADS=$env:MKL_NUM_THREADS=$env:LOKY_MAX_CPU_COUNT='1'
$env:TMLE="$root\$tree"
$ev="$root\plans\rows\X361\evidence\build"
$env:PYTHONPATH="$root\$tree\src;$root\$tree;$ev\..\..\probes"
$env:RUFF_CACHE_DIR="$root\tmp\ruff"
$env:MYPY_CACHE_DIR="$root\tmp\mypy-$tree"
$env:TEMP=$env:TMP="$root\tmp"
$py="$root\env\Scripts\python.exe"
Set-Location $tree
& $py -c "import cleverly,pathlib; print(pathlib.Path(cleverly.__file__).relative_to(pathlib.Path.cwd())); assert pathlib.Path(cleverly.__file__).is_relative_to(pathlib.Path.cwd()/'src')"
if ($LASTEXITCODE) {throw 'import'}
function Invoke-Checks($tag,$cases) {
 & $py -m pytest -q --disable-warnings --tb=short -p no:cacheprovider "--basetemp=$root\tmp\$tag" @cases *> "$root\scratch\$tag.log"
 Get-Content "$root\scratch\$tag.log" -Tail 10
}
