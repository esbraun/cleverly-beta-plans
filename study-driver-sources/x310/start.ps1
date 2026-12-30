# start.ps1 <vm> <shard> [go args]: wait for boot, copy the scripts, start the shard.
param([string]$Vm, [int]$Shard, [string]$Rest = "")
. "$PSScriptRoot/ops.ps1"
for ($k = 0; $k -lt 24; $k++) { gcloud @f storage ls "$($c.artifacts)/$Vm/ready.txt" *> $null; if ($LASTEXITCODE -eq 0) { break }; Start-Sleep 15 }
"$Vm ready=$($LASTEXITCODE -eq 0)"
Send-Vm $Vm @('vmrun.sh', 'runloop.sh', 'go.sh', 'check.sh', 'share.sh', 'pin.sh'); Invoke-Vm $Vm "bash go.sh $Shard $Rest"
