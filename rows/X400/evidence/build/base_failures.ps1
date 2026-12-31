$ev=$PSScriptRoot
$ids=Get-Content "$ev/tmle-teststatic.txt","$ev/tmle-testnear.txt" | Where-Object {$_ -match '^FAILED '} | ForEach-Object {($_ -replace '^FAILED ','') -replace '@mediation_incremental_design\]?$',''}
[IO.File]::WriteAllText("$ev/base-list.txt",($ids -join "`n")+"`n")
& "$ev/run.ps1" base testfailed @ids --disable-warnings *> "$ev/base-testfailed.txt"
Get-Content "$ev/base-testfailed.txt" -Tail 5
