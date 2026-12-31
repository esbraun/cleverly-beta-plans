param($tree,$tag,[Parameter(ValueFromRemainingArguments=$true)][string[]]$arguments)
$root=(Get-Location).Path
$repo="$root\$tree"
$python="$root\env\Scripts\python.exe"
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONPATH="$repo\src;$repo"
$env:PYTHONUNBUFFERED='1'
$env:PYTHONUTF8='1'
$env:OMP_NUM_THREADS=$env:OPENBLAS_NUM_THREADS=$env:MKL_NUM_THREADS=$env:CLEVERLY_THREAD_LIMIT='1'
$env:RUFF_CACHE_DIR="$root\tmp\ruff"
$env:MYPY_CACHE_DIR="$root\tmp\mypy-$tree"
$env:TEMP=$env:TMP="$root\tmp"
$env:GIT_OPTIONAL_LOCKS='0'
$env:GIT_NO_LAZY_FETCH='1'
Set-Location $repo
& $python -c "import cleverly,pathlib; p=pathlib.Path(cleverly.__file__).relative_to(pathlib.Path.cwd()); assert p.parts[:2]==('src','cleverly');print('$tree',p)"
if ($LASTEXITCODE) {throw 'wrong import'}
if ($arguments[0] -eq 'pytest') {
 $env:CLEVERLY_TEST_TIER=""
 if ($tag -like 'static*') {$env:CLEVERLY_TEST_TIER='static'}
 $arguments+=@('-q','-p','no:cacheprovider',"--basetemp=$root\tmp\$tag",'--tb=short','--disable-warnings')
}
if ($arguments[0] -in 'pytest','ruff','mypy','tests.docs_impact','tests.prose','sphinx','nox') {$arguments=@('-m')+$arguments}
$writer=[IO.StreamWriter]::new("$root\tmp\$tag.log")
$writer.AutoFlush=$true
$writer.NewLine="`n"
try {
& $python @arguments 2>&1 | ForEach-Object { $writer.WriteLine($_.ToString().Replace($root+'\','').Replace($root.Replace('\','/')+'/','')) }
} finally { $writer.Close() }
Get-Content "$root\tmp\$tag.log" -Tail 12
Set-Location $root
