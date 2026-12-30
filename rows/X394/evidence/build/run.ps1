param($tree='tmle')
$root = (Get-Location).Path
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONPATH="$root\$tree\src;$root\$tree"
$env:TEMP=$env:TMP="$root\tmp"
$env:MYPY_CACHE_DIR="$root\tmp\mypy-$tree"
$env:RUFF_CACHE_DIR="$root\tmp\ruff-$tree"
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS='1'
$env:MPLCONFIGDIR="$root\tmp\mpl"
$env:PYTHONUTF8='1'
$ev="$root\plans\rows\X394\evidence\build"
$py="$root\env\Scripts\python.exe"
Set-Location $tree
& $py -c "import cleverly,pathlib; p=pathlib.Path(cleverly.__file__).relative_to(pathlib.Path.cwd());print('$tree',p);assert p.parts[0]=='src'"
if ($LASTEXITCODE) {throw 'wrong tree'}
function Invoke-Tests($tag,$files){
 & $py -m pytest -p no:cacheprovider --basetemp "$root\tmp\$tag-$tree" -q --tb=short --disable-warnings @files *> "$root\scratch\$tag-$tree.log"
 Get-Content "$root\scratch\$tag-$tree.log" -Tail 10
}
