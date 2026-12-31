param($tree,$name)
$command=$args
$root=(Get-Location).Path
$env:PYTHONPATH="$root\$tree\src;$root\$tree"
$env:PYTHONIOENCODING='utf-8'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OPENBLAS_NUM_THREADS=$env:MKL_NUM_THREADS=$env:OMP_NUM_THREADS='1'
$env:RUFF_CACHE_DIR="$root\tmp\ruff"
$env:MYPY_CACHE_DIR="$root\tmp\mypy-$tree"
$env:TEMP=$env:TMP="$root\tmp"
$py="$root\env\Scripts\python.exe"
Set-Location $tree
& $py -c "import cleverly,pathlib; p=pathlib.Path(cleverly.__file__).resolve(); assert p.parents[2]==pathlib.Path.cwd(); print('$tree',p.relative_to(pathlib.Path.cwd()))"
if ($LASTEXITCODE) {throw 'wrong import'}
if ($command[0] -eq 'pytest'){
 $command=@('-m','pytest','-q','-p','no:cacheprovider','--tb=short',"--basetemp=$root\tmp\$name")+$command[1..($command.Count - 1)]
}
$log="$root\tmp\$name.txt"
& $py @command *> $log
$code=$LASTEXITCODE
Get-Content $log -Tail 12
Set-Location $root
exit $code
