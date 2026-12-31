param([string]$Tree,[string[]]$Jobs)
$root=(Get-Location).Path
$ev="$root/plans/rows/X385/evidence/readers"
$py="$root/env/Scripts/python.exe"
$env:TMP=$env:TEMP="$root/tmp"
$env:OMP_NUM_THREADS=$env:OPENBLAS_NUM_THREADS=$env:MKL_NUM_THREADS='1'
$env:RUFF_CACHE_DIR="$root/tmp/ruff"
$env:MYPY_CACHE_DIR="$root/tmp/mypy"
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONUTF8='1'
function Select-Tree($tree) {
 Set-Location "$root/$tree"
 $env:PYTHONPATH="$root/$tree/src;$root/$tree"
 & $py -c "import cleverly,pathlib; p=pathlib.Path(cleverly.__file__);print(p.relative_to(pathlib.Path.cwd()/'src'))"
 if($LASTEXITCODE){throw 'Wrong tree'}
}
Select-Tree $Tree

$files = @(Get-ChildItem tests/unit/test_*.py |
 Where-Object Name -Match '^test_(sdr_repeated|thin_node_supplement|learned_rule_(in_sample|strata|optimal_value|ovb_limits))' |
 ForEach-Object { "tests/unit/" + $_.Name })
$red = @(Get-Content "$ev/checks.txt" -First 34 | Where-Object { $_ -match '^FAILED ' } |
 ForEach-Object { ($_ -split ' ')[1] -replace '(test_the_primary_row_is_the_shipped_interval_of_the_primary_cell)$','$1[0]' })
if ($red.Count -ne 33 -or $files.Count -ne 13) {throw 'selection'}
foreach($job in $Jobs){
 $log="$root/tmp/$Tree-$job.txt"
 $selection=@()
 $cmd=@()
 Remove-Item Env:CLEVERLY_TEST_TIER -ErrorAction SilentlyContinue
 switch($job) {
  inventory {$cmd=@("$ev/inventory.py","--update")}
  diagnostics {$cmd=@("$ev/diagnostics.py")}
  bands {$cmd=@("$ev/bands.py")}
  fast {$selection=@('tests/unit/test_learned_rule_in_sample_harness.py','tests/unit/test_simultaneous_cells.py','tests/unit/test_thin_node_supplement_design.py','-k','withheld_value or declared_diagnostics or constant_draws or constant_primary or constant_nodes_cost or interpolating_gate')}
  prose1 {$cmd=@('-m','tests.prose','--path','docs/technical-reference/method-evidence/learned-rule-in-sample.md')}
  prose2 {$cmd=@('-m','tests.prose','--path','docs/technical-reference/method-evidence/thin-node-supplement.md')}
  mutations {$selection=@('tests/unit/test_learned_rule_in_sample_harness.py','tests/unit/test_thin_node_supplement_design.py','tests/unit/test_simultaneous_cells.py','tests/unit/test_sdr_repeated_method_study.py')}
  adjacent {$selection=@('tests/unit/test_fold_evaluated_strata_harness.py','tests/unit/test_small_sample_scale.py','-k','constant_stratum_arm or withheld_estimate_reports')}
  studies {$selection=$files}
  red {$selection=$red}
  prov {$selection=@('tests/unit/test_study_provenance.py')}
  band {$selection=@('tests/unit/test_simultaneous_cells.py','tests/unit/test_band_scale.py')}
  static {
   $env:CLEVERLY_TEST_TIER='static'
   $selection=@(& $py -c "from tests.tiers import tier_of; from pathlib import Path; print(*(p.as_posix() for p in sorted(Path('tests/unit').glob('test_*.py')) if tier_of(p)=='static'),sep=chr(10))")
  }
  verdicts {$cmd=@("$ev/verdicts.py")}
  check {$cmd=@('-m','ruff','check','.')}
  format {$cmd=@('-m','ruff','format','--check','.')}
  mypy {$cmd=@('-m','mypy')}
 }
 if($selection.Count){
  if($selection.Count -gt 150){throw 'selection'}
  $cmd=@('-m','pytest','-q','--tb=short','--disable-warnings','-p','no:cacheprovider',("--basetemp=$root/tmp/"+[guid]::NewGuid().ToString()))+$selection
 }
 if($job -eq 'mutations'){$cmd=@("$ev/second_mutations.py")+$cmd[2..($cmd.Count-1)]}
 if(!$cmd.Count){throw 'job'}
 & $py @cmd *> $log
 "$Tree $job exit $LASTEXITCODE"
 Get-Content $log -Tail 1
}
