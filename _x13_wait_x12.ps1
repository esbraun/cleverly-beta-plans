$deadline = (Get-Date).AddMinutes(45)
function Total-Cpu {
    $sum = 0.0
    $procs = Get-CimInstance Win32_Process -Filter "Name like 'python%'" | Where-Object { $_.CommandLine -like '*beta-x12*' }
    foreach ($p in $procs) {
        $g = Get-Process -Id $p.ProcessId -ErrorAction SilentlyContinue
        if ($g) { $sum += $g.CPU }
    }
    return @($sum, @($procs).Count)
}
$last = (Total-Cpu)[0]
$idle = 0
while ((Get-Date) -lt $deadline) {
    Start-Sleep -Seconds 120
    $now, $count = Total-Cpu
    $delta = $now - $last
    $last = $now
    "$(Get-Date -Format HH:mm:ss) processes=$count cpu_delta=$([Math]::Round($delta,2))"
    if ($delta -lt 1.0) { $idle += 1 } else { $idle = 0 }
    if ($idle -ge 2) { "IDLE: X12 probe finished"; exit 0 }
}
"TIMEOUT: X12 probe still busy after 45 min"
exit 1
