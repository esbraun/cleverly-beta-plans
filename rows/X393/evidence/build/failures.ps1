param($tag)
$failed = @(Get-Content "tmp/$tag-tmle.log" | Where-Object { $_.StartsWith('FAILED ') -or $_.StartsWith('ERROR tests/') } | ForEach-Object { (($_ -split ' - ',2)[0] -replace '^(FAILED|ERROR) ','').Trim() } | Sort-Object -Unique)
if (-not $failed.Count) {throw 'no failures to compare'}
$dir="plans/rows/X393/evidence/build"
[IO.File]::WriteAllText("$dir/$tag-failed.txt",($failed -join "`n")+"`n")
& "./$dir/run.ps1" base "$tag-base" pytest "@../$dir/$tag-failed.txt"
$other=@(Get-Content "tmp/$tag-base.log" | Where-Object { $_.StartsWith('FAILED ') -or $_.StartsWith('ERROR tests/') } | ForEach-Object { (($_ -split ' - ',2)[0] -replace '^(FAILED|ERROR) ','').Trim() } | Sort-Object -Unique)
Compare-Object $failed $other
Write-Output "build $($failed.Count) base $($other.Count)"
