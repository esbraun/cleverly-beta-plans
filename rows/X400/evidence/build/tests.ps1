# Run at the workspace root. Only the failures go back to BASE for a selection over 150.
$ev=$PSScriptRoot
$env:PYTHONDONTWRITEBYTECODE=1
$root=$PWD.Path
$remaining=Get-Content "$ev/selected.txt" | Where-Object {$_ -notmatch '(test_estimand_floors|test_clustered_leverage|test_arm_leverage_compositions|_sites)\.py$'}
$env:PYTHONPATH="$root\tmle\src;$root\tmle"
Set-Location tmle
$batch= & ../env/Scripts/python.exe -c "import sys,cleverly; from pathlib import Path; from tests.tiers import tier_of; assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src'); print(*(p for p in sys.argv[1:] if tier_of(Path(p))!='static'),sep='\n')" @remaining
if ($LASTEXITCODE){throw 'selection'}
Set-Location $root
[IO.File]::WriteAllText("$ev/batch.txt",($batch -join "`n")+"`n")
& "$ev/run.ps1" tmle teststatic tests/unit --ignore=tests/unit/test_method_evidence.py -n 2 --dist loadgroup --disable-warnings *> "$ev/tmle-teststatic.txt"
Get-Content "$ev/tmle-teststatic.txt" -Tail 3
Remove-Item Env:CLEVERLY_TEST_TIER
& "$ev/run.ps1" tmle testnear @batch -n 2 --dist loadgroup --disable-warnings *> "$ev/tmle-testnear.txt"
Get-Content "$ev/tmle-testnear.txt" -Tail 5
