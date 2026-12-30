# smoke.ps1: the brief's resume smoke on two one-hour VMs, one after the other. Deletes both. Prints SMOKE PASS or the logs.
param([string]$L = "x313-fcpe")
. "$PSScriptRoot/ops.ps1"
function Launch($label, $n) {
  Push-Location $env:PLANS_CLONE; python tools/study_vm.py $label --shards 15 --indices $n --hours 1 --launch 2>&1 | Select-Object -Last 3; Pop-Location
  $script:vm = "study-$label-s$n-of-15"
  for ($k = 0; $k -lt 30; $k++) { gcloud @f storage ls "$($c.artifacts)/$script:vm/ready.txt" *> $null; if ($LASTEXITCODE -eq 0) { break }; Start-Sleep 10 }
  "$script:vm ready=$($LASTEXITCODE -eq 0)"; Send-Vm $script:vm @('f.sh')
}
function Wait-Log($name, $re, $min) { $e = (Get-Date).AddMinutes($min); do { Start-Sleep 20; $script:t = (Invoke-Vm $script:vm "bash f.sh log $name") -join "`n" } until ($script:t -match $re -or (Get-Date) -gt $e); $script:t }
function Remove-Vm { gcloud @f compute instances delete $script:vm --zone=$($c.zone) --quiet 2>&1 | Out-Null; "deleted $script:vm rc $LASTEXITCODE" }
Launch "$L-sm-a" 1; $a = $vm
Invoke-Vm $vm 'bash f.sh setup 1 1'; Wait-Log setup 'SETUP COMPLETE|rror|stop and report' 15
Invoke-Vm $vm 'bash f.sh smoke1'; Wait-Log smoke1 'SMOKE1' 25
$ok = $t -match 'smoke-1 ok'; Remove-Vm
if (-not $ok) { "SMOKE STOPPED at the first VM"; exit 0 }
Launch "$L-sm-b" 1
Invoke-Vm $vm 'bash f.sh setup 1 1'; Wait-Log setup 'SETUP COMPLETE|rror|stop and report' 15
Invoke-Vm $vm "bash f.sh smoke2 $a"; Wait-Log smoke2 'SMOKE2' 25; Remove-Vm
if ($t -match '(?m)^reused' -and $t -match '(?m)^identical' -and $t -match 'END rc=0') { "SMOKE PASS" } else { "SMOKE FAIL" }
