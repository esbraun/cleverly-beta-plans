# From the workspace root. Default reads the saved development triples.
param([switch]$Rebuild,[switch]$Tests)
$ErrorActionPreference='Stop'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONPATH="$pwd\tmle\src;$pwd\tmle"
$env:TMP="$pwd\tmp"
$env:TEMP=$env:TMP
$env:MPLCONFIGDIR=$env:TMP
$env:MPLBACKEND='Agg'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
$env:LOKY_MAX_CPU_COUNT='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
$env:NUMEXPR_NUM_THREADS='1'
$env:PYTHONHASHSEED='88001'
$env:OPENBLAS_CORETYPE='Haswell'
$env:GIT_NO_LAZY_FETCH='1'
$p='env/Scripts/python.exe'
$h='plans/rows/X408/evidence/harness'
& ./scratch/audit.ps1
if($Rebuild){ & ./scratch/parent.ps1 }
function Invoke-ReviewPython {
    & $p @args
    if($LASTEXITCODE -ne 0){throw "Review failed for $args"}
}
Invoke-ReviewPython scratch/mutations.py
Invoke-ReviewPython scratch/infinite.py
Invoke-ReviewPython scratch/infinite_parent.py main1
Invoke-ReviewPython scratch/merge.py
Invoke-ReviewPython scratch/metadata_check.py
Invoke-ReviewPython "$h/break_comparator.py" scratch/controls
Invoke-ReviewPython "$h/break_worker.py"
Invoke-ReviewPython "$h/break_closed.py"
if($Tests){
    Invoke-ReviewPython -m pytest -p no:cacheprovider -p xdist.plugin --tb=short --disable-warnings -q tmle/tests/unit/test_longitudinal_incidence_total.py tmle/tests/unit/test_hidden_flag.py -k "not flag_repeated_contrast and not flag_replay and not flag_one_decision"
    Invoke-ReviewPython -m pytest -p no:cacheprovider -p xdist.plugin --tb=short --disable-warnings -q tmle/tests/unit/test_hidden_flag.py::test_flag_one_decision tmle/tests/unit/test_hidden_flag.py::test_flag_repeated_contrast tmle/tests/unit/test_hidden_flag.py::test_flag_replay tmle/tests/unit/test_longitudinal_repeats.py::test_mixed_incidence_table_shows_the_sparse_arms_interval_spread
}
