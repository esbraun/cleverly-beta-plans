$ErrorActionPreference='Stop'
$env:GIT_NO_LAZY_FETCH='1'
$files=@(git -C plans ls-files -- rows/X408)
$hits=@()
$counts=@{}
foreach($f in $files){
    $abs=Join-Path "$pwd/plans" $f
    if(!(Test-Path -LiteralPath $abs)){throw $f}
    $ext=[IO.Path]::GetExtension($f)
    $counts[$ext]+=1
    $s=[IO.File]::ReadAllText($abs)
    $matchesInFile=[regex]::Matches($s,'(?<!\d)4_?0_?8_?2_?7_?0_?3_?1(?:_?[01])?(?!\d)')
    if($matchesInFile.Count){
        $hits+=$f
        if($ext -ne '.md' -and $f -ne 'rows/X408/evidence/harness/schedule.py'){throw $f}
    }
}
Write-Output "Tracked files checked $($files.Count)"
$counts
$hits
$sched=Get-Content -LiteralPath plans/rows/X408/evidence/harness/schedule.py
$sched[60..83]
if(!(Select-String -Quiet -SimpleMatch -Pattern 'Harness commit pending' -Path plans/rows/X408/plan.md)){throw 'unexpected plan'}
git -C tmle rev-parse HEAD HEAD^1 HEAD^2
git -C tmle merge-base 145084bb HEAD^2
git -C tmle show --cc --format= --name-only HEAD
git -C tmle show --cc --format= HEAD -- docs src
git -C tmle diff --name-only 145084bb HEAD^2 -- src tests/unit
git -C plans rev-parse HEAD HEAD^
git -C plans diff HEAD^ HEAD -- rows/X408/evidence/harness/schedule.py rows/X408/evidence/harness/dependencies.txt
