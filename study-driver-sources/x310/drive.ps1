# drive.ps1: run the X310 shards to the end. Reads state.json {active:[{vm,shard}], queue:[...]}. Finished shard: finish.sh, then delete its VM only
# after PUSHED, then start the next one. Keeps two VMs; a third only when the slot is idle at two looks 12 minutes apart (bug-fix VMs go first).
# Exits on any problem, on an ended queue, or after 112 minutes.
. "$PSScriptRoot/ops.ps1"
$sf = "$PSScriptRoot/state.json"; $S = Get-Content -Raw $sf | ConvertFrom-Json -AsHashtable
function Save { $S | ConvertTo-Json -Depth 5 | Set-Content $sf }
function Say($m) { "$((Get-Date).ToUniversalTime().ToString('HH:mm:ss'))Z $m" }
function Get-Up { $u = @(gcloud @f compute instances list --format="value(name)" --filter="status!=TERMINATED AND status!=STOPPING" 2>$null); if ($LASTEXITCODE -ne 0) { return $null }; , $u }
function Get-Snap($vm) {
  $x = @(gcloud @f storage ls "$($c.artifacts)/$vm/*/*.state" 2>$null | ForEach-Object { ($_ -split '/')[-2] } | Where-Object { $_ -match '^m\d+$' } | Sort-Object)
  if ($x.Count) { $x[-1] }
}
function Start-Next {
  $q = $S.queue[0]; $rest = ""   # an entry is a shard number, or {shard, from} to restore a reclaimed VM's newest checked snapshot
  if ($q -is [System.Collections.IDictionary]) {
    $n = [int]$q.shard; $snap = Get-Snap $q.from
    if ($snap) { $rest = "$($q.from) $snap" } elseif ($q.before) { $rest = $q.before } } else { $n = [int]$q }
  foreach ($l in 'x310-c', 'x310-d', 'x310-e', 'x310-f') {
    $vm = "study-$l-s$n-of-15"
    Push-Location $env:PLANS_CLONE
    $o = python tools/study_vm.py $l --shards 15 --indices $n --hours 9 --launch 2>&1 | Out-String; Pop-Location; Start-Sleep 15
    $u = Get-Up
    if ($null -ne $u -and $vm -in $u) {
      $S.queue = @($S.queue | Select-Object -Skip 1); $S.active = @($S.active) + @(@{ vm = $vm; shard = $n; rest = $rest }); Save
      $g = (& "$PSScriptRoot/start.ps1" $vm $n $rest) -join ' '; Say "started $vm $rest : $g"; return
    }
    Say "launch of $vm failed: $($o.Trim() -replace '\s+',' ')"
    if ($o -match '\bcap\b|Budget|Wait for next month') { $script:halt = "cost limit"; return }
    Start-Sleep 30
  }
  $script:halt = "no launch worked for shard $n"
}
$end = (Get-Date).AddMinutes(112); $halt = $null; $idle = 0; $look = [datetime]::MinValue; $checked = @{}
while (-not $halt -and (Get-Date) -lt $end -and ($S.active.Count -or $S.queue.Count)) {
  $up = Get-Up
  if ($null -ne $up) {
    foreach ($a in @($S.active)) {
      if ($a.vm -notin $up) {   # its VM is gone: a finished shard still has its "final" snapshot in the bucket
        gcloud @f storage ls "$($c.artifacts)/$($a.vm)/final/final.state" *> $null
        if ($LASTEXITCODE -eq 0) {
          $o = (& $env:GIT_BASH -l "$($PSScriptRoot -replace '\\','/')/finish.sh" $a.shard $a.vm 2>&1) -join "`n"
          if ($o -notmatch "PUSHED shard $($a.shard) ") { $halt = "FINISH FAILED $o"; break }
          Say (($o -split "`n" | Select-String 'PUSHED|CPU-h') -join ' | ')
          $S.active = @($S.active | Where-Object { $_.vm -ne $a.vm }); Save; $checked.Remove($a.vm); continue }
        Say "RECLAIMED $($a.vm)"; $checked.Remove($a.vm)
        $S.active = @($S.active | Where-Object { $_.vm -ne $a.vm }); $S.queue = @(@{ shard = $a.shard; from = $a.vm; before = $a.rest }) + @($S.queue); Save; continue }
      $t = (Invoke-Vm $a.vm 'bash check.sh') -join "`n"; $checked[$a.vm] = $t
      if ($t -match 'UNEXPECTED|refused:|Traceback|STOP|SNAPFAIL|DONE rc=[^0]') { $halt = "PROBLEM $t"; break }
      if ($t -match 'DONE rc=0') {
        $o = (& $env:GIT_BASH -l "$($PSScriptRoot -replace '\\','/')/finish.sh" $a.shard $a.vm 2>&1) -join "`n"
        if ($o -notmatch "PUSHED shard $($a.shard) ") { $halt = "FINISH FAILED $o"; break }
        Say (($o -split "`n" | Select-String 'PUSHED|CPU-h') -join ' | ')
        gcloud @f compute instances delete $a.vm --zone=$($c.zone) --quiet 2>&1 | Out-Null; Say "deleted $($a.vm) rc $LASTEXITCODE"
        $S.active = @($S.active | Where-Object { $_.vm -ne $a.vm }); Save; $checked.Remove($a.vm)
        $up = Get-Up
      }
    }
    $fc = Get-Content -Raw $env:OTHER_RUN_STATE | ConvertFrom-Json   # X313 goes first: its running and waiting VMs keep their slots
    $held = @($fc.active).Where({ $_ }).Count + @($fc.queue).Where({ $_ }).Count
    if (-not $halt -and $S.queue.Count -and $null -ne $up -and $up.Count -lt 3 -and ($held + $S.active.Count) -lt 3) {
      if ($S.active.Count -lt 2) { Start-Next; $idle = 0 }
      elseif (((Get-Date) - $look).TotalMinutes -ge 12) { $look = Get-Date; $idle++; if ($idle -ge 2) { Start-Next; $idle = 0 } }
    } elseif ($null -ne $up -and $up.Count -ge 3) { $idle = 0 }
  }
  if (-not $halt) { Start-Sleep 180 }
}
if ($halt) { Say "HALT $halt" }
$checked.Values; "active: $(($S.active | ForEach-Object { $_.vm }) -join ', ') | queue: $(($S.queue | ForEach-Object { $_ -is [System.Collections.IDictionary] ? $_.shard : $_ }) -join ',')"
