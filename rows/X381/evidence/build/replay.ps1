$root=(Get-Location).Path
$env:PYTHONPATH="$root\tmle\src;$root\tmle"
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS='1'
$env:PYTHONUTF8='1'
$env:TEMP=$env:TMP="$root\tmp"
$py="$root\env\Scripts\python.exe"
$dir='plans/rows/X381/evidence/build'
$jobs=foreach ($i in 0,1) {
 Start-Process -FilePath $py -ArgumentList '-u',"../$dir/replay.py",$i -WorkingDirectory "$root\tmle" -WindowStyle Hidden -PassThru -RedirectStandardOutput "$root\tmp\worker$i.log" -RedirectStandardError "$root\tmp\worker$i.err"
}
foreach($j in $jobs) {$j.WaitForExit()}
foreach($j in $jobs) {if ($j.ExitCode -ne 0) {throw 'worker failed'}}
Set-Location tmle
& $py -c "import cleverly,pathlib; p=pathlib.Path(cleverly.__file__).resolve();assert p.is_relative_to(pathlib.Path('src').resolve()); print(p.relative_to(pathlib.Path.cwd()))"
if ($LASTEXITCODE) {throw 'import failed'}
& $py -u ../plans/rows/X381/probes/fourth/replay_gates.py ../scratch/refits 1000 gates *> ../tmp/gates.log
if ($LASTEXITCODE -or !(Select-String -Path ../tmp/gates.log -Pattern 'changed verdicts 0$')) {throw 'gate check failed'}
Get-Content ../tmp/gates.log -Tail 6
