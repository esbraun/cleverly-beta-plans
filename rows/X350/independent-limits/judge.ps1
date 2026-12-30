$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS='1'; $env:PYTHONPATH=(Resolve-Path tmle/src).Path+';'+(Resolve-Path tmle).Path; function Check-Probe { Write-Output "OPENBLAS_NUM_THREADS=$env:OPENBLAS_NUM_THREADS OMP_NUM_THREADS=$env:OMP_NUM_THREADS MKL_NUM_THREADS=$env:MKL_NUM_THREADS $args"; ./env/Scripts/python.exe @args }; 
foreach($x in 'clean','record12','flip12','bias12'){
if((Test-Path "scratch/$x") -and (Get-Content "scratch/$x").Count -eq 12){
Check-Probe scratch/limit_b1.py hazard scratch/e12 scratch/f12 "scratch/$x"
Check-Probe scratch/compare.py scratch/e12 "scratch/$x" | Select-String 'cases:|L[234]'
}}
