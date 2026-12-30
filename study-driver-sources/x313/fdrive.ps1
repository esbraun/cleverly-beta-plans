# fdrive.ps1: run VMs 1 to 15 of the point-estimands study. state.json: {active:[{vm,v,tries,pushed}], queue:[v or {v,from,tries}]}.
# Keeps two VMs; a third when that slot is idle at two looks 12 minutes apart. Pushes finished keys hourly, restores a reclaimed VM once,
# deletes a finished VM only after its final push. Exits on a problem, when done, or after 112 minutes.
. "$PSScriptRoot/ops.ps1"
$sf = "$PSScriptRoot/state.json"; $S = Get-Content -Raw $sf | ConvertFrom-Json -AsHashtable
$git = $env:GIT_BASH; $here = $PSScriptRoot -replace '\\', '/'
function Save { $S | ConvertTo-Json -Depth 5 | Set-Content $sf }
function Say($m) { "$((Get-Date).ToUniversalTime().ToString('MM-dd HH:mm'))Z $m" }
function Get-Up { $u = @(gcloud @f compute instances list --format="value(name)" --filter="status!=TERMINATED AND status!=STOPPING" 2>$null); if ($LASTEXITCODE -ne 0) { return $null }; , $u }
function Get-Snap($vm) {   # newest snapshot with its checksum file
  $x = @(gcloud @f storage ls "$($c.artifacts)/$vm/*/sums.sha256" 2>$null | ForEach-Object { ($_ -split '/')[-2] } | Where-Object { $_ -match '\d{4}T\d{6}' } | Sort-Object { [regex]::Match($_, '\d{4}T\d{6}').Value })
  if ($x.Count) { $x[-1] }
}
function Push-Keys($a, $snap) { (& $git -l "$here/fpush.sh" $a.v $a.vm $snap 2>&1) -join "`n" }
function Start-Next {
  $q = $S.queue[0]; $from = ""; $snap = ""; $tries = 0; $hours = 12; $bad = 0
  if ($q -is [System.Collections.IDictionary]) { $v = [int]$q.v; $tries = [int]$q.tries; if ($q.hours) { $hours = [int]$q.hours }; if ($q.from) { $snap = Get-Snap $q.from; if ($snap) { $from = $q.from } } } else { $v = [int]$q }
  foreach ($l in @('x313-fcpe') + @(1..9 | ForEach-Object { "x313-fcpe-r$_" })) {
    $u = Get-Up; if ($null -eq $u -or $u.Count -ge 3) { Say 'slot taken by another run, waiting'; return }
    $vm = "study-$l-s$v-of-15"
    Push-Location $env:PLANS_CLONE
    # the launcher counts every running VM at its reserved hours; keep 3.5 VM-hours more for each of mine, which run past 12 hours
    $o = python tools/study_vm.py $l --shards 15 --indices $v --hours $hours 2>&1 | Out-String
    if ($q -isnot [System.Collections.IDictionary] -and $o -match '\$(-?[\d.]+) left this month' -and [double]$Matches[1] -lt 0.46 * (@($S.active).Count + 1)) { Pop-Location; $script:halt = "cost limit: $($Matches[1]) left after VM $v"; return }
    $o = python tools/study_vm.py $l --shards 15 --indices $v --hours $hours --launch 2>&1 | Out-String; Pop-Location; Start-Sleep 15
    $u = Get-Up
    if ($null -ne $u -and $vm -in $u) {
      $S.queue = @($S.queue | Select-Object -Skip 1); $S.active = @($S.active) + @(@{ vm = $vm; v = $v; tries = $tries; pushed = ""; hours = $hours; at = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds() }); Save
      for ($k = 0; $k -lt 30; $k++) { gcloud @f storage ls "$($c.artifacts)/$vm/ready.txt" *> $null; if ($LASTEXITCODE -eq 0) { break }; Start-Sleep 10 }
      $null = Send-Vm $vm @('f.sh'); $g = (Invoke-Vm $vm "bash f.sh setup $v '' $from $snap") -join ' '
      for ($k = 0; $k -lt 45; $k++) { Start-Sleep 20; $t = (Invoke-Vm $vm 'bash f.sh log setup') -join "`n"; if ($t -match 'SETUP COMPLETE') { break } }
      if ($t -notmatch 'SETUP COMPLETE') { $script:halt = "SETUP FAILED on ${vm}: $t"; return }
      Say "started $vm $from $snap : $((Invoke-Vm $vm 'bash f.sh start') -join ' ') | $(($o -split "`n" | Select-String 'left this month') -join '')"; return
    }
    Say "launch of $vm failed: $($o.Trim() -replace '\s+',' ')"
    if ($o -match 'Already reserved') { continue }
    if (++$bad -ge 3) { $script:halt = "three launches failed for VM $v"; return }
    if ($o -match '\bcap\b|Budget|Wait for next month') { $script:halt = "cost limit"; return }
    Start-Sleep 30
  }
  $script:halt = "no launch worked for VM $v"
}
$end = (Get-Date).AddMinutes(105); $halt = $null; $idle = 0; $look = [datetime]::MinValue; $checked = @{}; $lastPush = @{}
while (-not $halt -and (Get-Date) -lt $end -and ($S.active.Count -or $S.queue.Count)) {
  $up = Get-Up
  if ($null -ne $up) {
    foreach ($a in @($S.active)) {
      if ($a.vm -notin $up) {
        $n = Get-Snap $a.vm
        if ($n -like 'final-*') {
          $o = Push-Keys $a $n; Say "VM $($a.v) gone after its final snapshot: $o"; if ($o -notmatch '(?m)^PUSHED [1-9]') { $halt = "PUSH FAILED"; break }
          $S.active = @($S.active | Where-Object { $_.vm -ne $a.vm }); Save; continue }
        Say "RECLAIMED $($a.vm), newest snapshot $n"; $checked.Remove($a.vm)
        $S.active = @($S.active | Where-Object { $_.vm -ne $a.vm }); $age = ([DateTimeOffset]::UtcNow.ToUnixTimeSeconds() - [long]$a.at) / 3600; $limit = $age -ge [int]$a.hours - 0.05
        if ($limit) { Say "it had reached its $($a.hours)-hour limit" }
        $S.queue = @(@{ v = $a.v; from = $a.vm; tries = [int]$a.tries + ($limit ? 0 : 1); hours = $limit ? 5 : [int][math]::Max(3, [math]::Min(12, [math]::Ceiling([int]$a.hours + 5 - $age))) }) + @($S.queue); Save
        if (-not $limit -and [int]$a.tries -ge 1) { $halt = "VM $($a.v) was reclaimed twice: report before a third try" }
        continue }
      $t = (Invoke-Vm $a.vm 'bash f.sh status') -join "`n"; $checked[$a.vm] = $t
      if ($t -match 'shard-\d+\.log') { $halt = "FAILED TWICE on $($a.vm): $t"; break }
      if ($t -notmatch 'finished rc' -and (($t -match 'no good snapshot yet' -and $t -match 'FAILED to') -or ($t -match 'last good snapshot (\d+) minutes' -and [int]$Matches[1] -gt 45))) {
        $h = (Invoke-Vm $a.vm "bash f.sh snap hand-$((Get-Date).ToUniversalTime().ToString('MMddTHHmmss'))") -join ' '; Say "hand snapshot on $($a.vm): $h"; if ($h -notmatch ' ok') { $halt = "SNAPSHOT FAILED"; break } }
      if (-not $a.near -and $t -notmatch 'finished rc' -and ([DateTimeOffset]::UtcNow.ToUnixTimeSeconds() - [long]$a.at) / 3600 -ge [int]$a.hours - 0.3) {
        $h = (Invoke-Vm $a.vm "bash f.sh snap limit-$((Get-Date).ToUniversalTime().ToString('MMddTHHmmss'))") -join ' '; Say "near its time limit, snapshot: $h"; if ($h -match ' ok') { $a.near = $true; Save } }
      if ($t -match 'finished rc=(\d+)' ) {
        if ($Matches[1] -ne '0') { $halt = "FINISHED WITH AN ERROR on $($a.vm): $t"; break }
        if ($t -match '(final-\S+) ok') {
          $o = Push-Keys $a $Matches[1]; Say "VM $($a.v) finished: $o"; if ($o -notmatch '(?m)^PUSHED [1-9]') { $halt = "PUSH FAILED"; break }
          gcloud @f compute instances delete $a.vm --zone=$($c.zone) --quiet 2>&1 | Out-Null; Say "deleted $($a.vm) rc $LASTEXITCODE"
          $S.active = @($S.active | Where-Object { $_.vm -ne $a.vm }); Save; $checked.Remove($a.vm); $up = Get-Up }
      } elseif (-not $lastPush[$a.vm] -or ((Get-Date) - $lastPush[$a.vm]).TotalMinutes -ge 55) {
        $n = Get-Snap $a.vm
        if ($n -and $n -ne $a.pushed) { $o = Push-Keys $a $n; $lastPush[$a.vm] = Get-Date; Say "VM $($a.v) $n : $(($o -split "`n")[-1])"; if ($o -notmatch '(?m)^PUSHED') { $halt = "PUSH FAILED $o"; break }; $a.pushed = $n; Save }
      }
    }
    if (-not $halt -and $S.queue.Count -and (-not $S.hold -or $S.queue[0] -is [System.Collections.IDictionary]) -and $null -ne $up -and $up.Count -lt 3) {
      if ($S.active.Count -lt 2 -or $S.queue[0] -is [System.Collections.IDictionary]) { Start-Next; $idle = 0 }
      elseif (((Get-Date) - $look).TotalMinutes -ge 12) { $look = Get-Date; $idle++; if ($idle -ge 2) { Start-Next; $idle = 0 } }
    } elseif ($null -ne $up -and $up.Count -ge 3) { $idle = 0 }
  }
  if (-not $halt) { Start-Sleep 240 }
}
if ($halt) { Say "HALT $halt" }
foreach ($k in $checked.Keys) { "== $k"; $checked[$k] }
"active: $(($S.active | ForEach-Object { $_.vm }) -join ', ') | queue: $(($S.queue | ForEach-Object { $_ -is [System.Collections.IDictionary] ? $_.v : $_ }) -join ',')"
