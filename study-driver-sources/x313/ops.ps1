$c = Get-Content -Raw "$HOME/.config/tmle-studies/settings.json" | ConvertFrom-Json
$f = @("--configuration=$($c.configuration)", "--project=$($c.project)")
function Invoke-Vm([string]$Vm, [string]$Cmd, [string]$Zone = $c.zone) {
  echo y | gcloud @f compute ssh $Vm --zone=$Zone --tunnel-through-iap --command="$Cmd" 2>&1 | ForEach-Object { "$_" } |
    Where-Object { $_ -notmatch "host key|cache|fingerprint|Store key|guarantee|server's|trust this|carry on|connection\.|abandon|the key to|^ssh-|NumPy|IAP|increase the performance|^\s*$|WARNING" }
}
function Send-Vm([string]$Vm, [string[]]$Files, [string]$Zone = $c.zone) {
  Push-Location $PSScriptRoot; echo y | gcloud @f compute scp @Files "${Vm}:" --zone=$Zone --tunnel-through-iap 2>&1 | Out-Null; $ok = $LASTEXITCODE; Pop-Location; "scp rc $ok"
}
$status = 'export HOME=/srv/study; cd ~; hostname -s; tail -2 state.log; ls x310-out/chunks/*.parquet 2>/dev/null | wc -l; grep -c UNEXPECTED x310.log; grep -m2 -E \"UNEXPECTED|^refused|Traceback\" x310.log; tail -1 x310.log; cat done.rc 2>/dev/null'
