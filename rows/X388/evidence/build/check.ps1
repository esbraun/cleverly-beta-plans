param([string]$Tree="tmle",[string]$Name="static",[string[]]$Checks=@())
$root=(Get-Location).Path
$e=$PSScriptRoot
$env:PYTHONDONTWRITEBYTECODE="1"
$env:PYTHONUTF8="1"
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS="1"
$env:PATH="$root/env/Scripts;$env:PATH"
$env:PYTHONPATH="$root/$Tree/src;$root/$Tree"
$env:TMP=$env:TEMP="$root/tmp"
$env:RUFF_CACHE_DIR="$root/tmp/ruff"
$env:MYPY_CACHE_DIR="$root/tmp/mypy-$Tree"
$env:MPLCONFIGDIR="$root/tmp/mpl"
$env:CLEVERLY_TEST_TIER=$null
$py="$root/env/Scripts/python.exe"
Set-Location $Tree
& $py -c "import cleverly,pathlib; print(cleverly.__file__); assert pathlib.Path(cleverly.__file__).is_relative_to(pathlib.Path.cwd())"
if($LASTEXITCODE){exit 1}
$tag="$Tree-$Name"
$work=[guid]::NewGuid().ToString("N")
$common=@("-m","pytest","-q","-n","2","--dist","loadgroup","-p","no:cacheprovider","--basetemp=../tmp/$work","--tb=short","--disable-warnings")
switch($Name){
 "failedstatic" {$env:CLEVERLY_TEST_TIER="static";$cmd=$common+@(Get-Content "$e/tmle-static.txt" | Where-Object {$_ -match '^FAILED '} | ForEach-Object {($_ -replace '^FAILED ','') -split ' - ',2 | Select-Object -First 1})}
 "static" {$env:CLEVERLY_TEST_TIER="static"; $cmd=$common+@("tests/unit")}
 "failednear" {$cmd=$common+@(Get-Content "$e/tmle-near.txt" | Where-Object {$_ -match '^FAILED '} | ForEach-Object {($_ -replace '^FAILED ','') -replace '@[^ ]+$',''})}
 "near" {$cmd=$common+@(Get-Content "$e/selected.txt")}
 "lint" {$cmd=@("-m","ruff","check",".")}
 "format" {$cmd=@("-m","ruff","format","--check",".")}
 "types" {$cmd=@("-m","mypy")}
 "guard" {$cmd=@("$e/guard.py")}
 "jk1" {$cmd=@("$e/jk1.py")}
 "public" {$cmd=@("$e/public.py")}
 "siblings" {$cmd=@("$e/siblings.py")}
 "impact" {$cmd=@("$e/impact.py")}
 "docs" {$cmd=@("$e/docs.py")}
 default {$cmd=$common+$Checks}
}
$log="$root/tmp/$tag-$work.log"
& $py @cmd *> $log
$code=$LASTEXITCODE
$out=[IO.File]::ReadAllText($log).Replace("`r","").Replace("$root\","").Replace("$root/","").Replace($work,"run")
if($out.Length -gt 650000){$out=$out.Substring(0,160000)+"`n[shortened]`n"+$out.Substring($out.Length-420000)}
[IO.File]::WriteAllText("$e/$tag.txt",$out)
$out.Split("`n") | Select-Object -Last 12
exit $code
