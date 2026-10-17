Set-Location C:\x46\repo
$env:OMP_NUM_THREADS = "1"
$env:OPENBLAS_NUM_THREADS = "1"
$env:MKL_NUM_THREADS = "1"
$env:VECLIB_MAXIMUM_THREADS = "1"
$env:NUMEXPR_NUM_THREADS = "1"
$env:LOCALAPPDATA = "C:\x46\localappdata"
if (Test-Path C:\x46\out-3) { "refused: C:\x46\out-3 exists" | Out-File -Encoding ascii C:\x46\declared-3.log; exit 1 }
"start $(Get-Date -AsUTC -Format o)" | Out-File -Encoding ascii C:\x46\times-3.txt
C:\x46\venv\Scripts\python.exe -m tests.canonical.longitudinal_repeated_crossfit.regenerate --jobs 14 --output C:\x46\out-3 *> C:\x46\declared-3.log
"EXIT $LASTEXITCODE" | Out-File -Append -Encoding ascii C:\x46\declared-3.log
"end $(Get-Date -AsUTC -Format o)" | Out-File -Append -Encoding ascii C:\x46\times-3.txt
