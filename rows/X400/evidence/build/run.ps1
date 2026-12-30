param($tree,$task)
$more=$args
$root=$PWD.Path
$dir="$root\$tree"
$env:PYTHONPATH="$dir\src;$dir"
$env:PYTHONDONTWRITEBYTECODE="1"
$env:PYTHONUTF8="1"
$env:MYPY_CACHE_DIR="$root\tmp\mypy-$tree"
$env:RUFF_CACHE_DIR="$root\tmp\ruff-$tree"
$env:TEMP=$env:TMP="$root\tmp"
$py="$root\env\Scripts\python.exe"
Set-Location $dir
& $py -c "import cleverly,pathlib; p=pathlib.Path(cleverly.__file__); assert p.is_relative_to(pathlib.Path.cwd()/'src'); print(p.relative_to(pathlib.Path.cwd()))"
if ($LASTEXITCODE) {throw 'path'}
if ($task -eq 'probes'){
 Set-Location "$PSScriptRoot\..\.."
 foreach($item in 'probes/attack.py','probes/blip.py','probes/policies.py','probes/routes.py','review-probes/strata.py','review-probes/reads.py 1','review-probes/reads.py 2','review-probes/reads.py 3'){
 Write-Output $item
 $a=$item.Split(' ')
 & $py @a
 }
} elseif ($task -like 'test*'){
 if($task -like 'teststatic*'){$env:CLEVERLY_TEST_TIER="static"}
 & $py -m pytest -q --tb=short -p no:cacheprovider --basetemp "$root\tmp\$tree-$task" @more
} else { & $py @more }
Set-Location $root
