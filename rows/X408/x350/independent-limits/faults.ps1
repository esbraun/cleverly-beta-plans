. ./scratch/audit.ps1
$env:TREE='88003'
Audit-Probe tmle ref 12
Audit-Probe patched clean 12
Audit-Probe scratch/record record12 12
Audit-Probe scratch/flip flip12 12
Audit-Probe scratch/bias bias12 12
