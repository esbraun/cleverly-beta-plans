$diff = git -C tmle diff -U0 fcae02df9 0a4e337e2 -- src/cleverly/estimators/tmle.py src/cleverly/inference/bootstrap.py src/cleverly/inference/results.py
[IO.File]::WriteAllText("$PSScriptRoot/x366.txt", (($diff | Select-String '^@@|^diff --git|^\+    def ' | ForEach-Object { $_.Line }) -join "`n") + "`n")
Get-Content "$PSScriptRoot/x366.txt" -Tail 1
