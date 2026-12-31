# Run in either checkout using the selected environment, with a fresh temporary directory.
param(
    [Parameter(Mandatory)] [string]$Python,
    [Parameter(Mandatory)] [string]$Temp,
    [ValidateSet('baseline','readers')] [string]$Side = 'readers'
)
$Python = (Resolve-Path $Python).Path
$Temp = (Resolve-Path $Temp).Path
$env:TMP = $env:TEMP = $Temp
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:OPENBLAS_NUM_THREADS = $env:OMP_NUM_THREADS = '1'
$env:PYTHONPATH = (Resolve-Path src).Path + [IO.Path]::PathSeparator + (Get-Location).Path
$env:RUFF_CACHE_DIR = Join-Path $Temp ruff
$env:MYPY_CACHE_DIR = Join-Path $Temp mypy
Remove-Item Env:CLEVERLY_TEST_TIER,Env:PROBE -ErrorAction SilentlyContinue
& $Python -c "import cleverly,pathlib; print(cleverly.__file__); assert pathlib.Path(cleverly.__file__).is_relative_to(pathlib.Path.cwd()/'src')"
if ($LASTEXITCODE) { throw "Wrong checkout" }

$files = @(Get-ChildItem tests/unit/test_*.py |
    Where-Object Name -Match '^test_(sdr_repeated|thin_node_supplement|learned_rule_(in_sample|strata|optimal_value|ovb_limits))' |
    ForEach-Object { "tests/unit/" + $_.Name })
$options = @('-q','--tb=short','--disable-warnings','-p','no:cacheprovider')
function Invoke-StudyCheck([string]$Label,[string[]]$Selection,[string]$Script = '') {
    $dir = Join-Path $Temp ([guid]::NewGuid().ToString())
    $runner = if ($Script) { Join-Path $PSScriptRoot $Script } else { '-m','pytest' }
    $log = Join-Path $Temp ($Label+'.txt')
    & $Python @runner @options "--basetemp=$dir" @Selection > $log
    Get-Content $log -Tail 1
}

if ($Side -eq 'baseline') {
    Invoke-StudyCheck b1 $files
    $env:PROBE = '1'
    $env:COUNTS = 'probe.txt'
    $red = @(Get-Content (Join-Path $Temp b1.txt) | Where-Object { $_ -match '^FAILED ' } | ForEach-Object { ($_ -split ' ')[1] })
    Invoke-StudyCheck probe $red count.py
    Remove-Item Env:PROBE
    & $Python "$PSScriptRoot/pilot.py"
    $env:CLEVERLY_TEST_TIER = 'static'
    $bad = @(Get-Content "$PSScriptRoot/checks.txt" | Where-Object { $_ -match '^FAILED tests/unit/test_(ci_scope_sites|red_cell_ledger)' } |
        ForEach-Object { ($_ -split ' ',2)[1] } | Sort-Object -Unique)
    Invoke-StudyCheck bs $bad
} else {
    $red = @(Get-Content "$PSScriptRoot/checks.txt" -First 34 | Where-Object { $_ -match '^FAILED ' } |
        ForEach-Object { ($_ -split ' ')[1] -replace '(test_the_primary_row_is_the_shipped_interval_of_the_primary_cell)$','$1[0]' })
    Invoke-StudyCheck reds $red
    $cases = @($red | ForEach-Object { $_.Split(':')[0] } | Sort-Object -Unique)
    $cases += @('-k','test_withheld_ or shown_tree or primary_row_is_the_shipped or committed_in_sample_verdicts or a_draw_whose_rule_treats_few or the_control_fits_report_the_declared')
    Invoke-StudyCheck n2 $cases
    Invoke-StudyCheck m1 $cases mutations.py
    $env:SKIP_FINITE = '1'
    Invoke-StudyCheck finite @('tests/unit/test_learned_rule_in_sample_harness.py','-k','withheld_guard') mutations.py
    Remove-Item Env:SKIP_FINITE
    Invoke-StudyCheck six $files
    $env:COUNTS = 'all-fits.txt'
    Invoke-StudyCheck allfits $files count.py
    & $Python "$PSScriptRoot/smoke.py"
    & $Python "$PSScriptRoot/ledger.py"
    Invoke-StudyCheck prov @('tests/unit/test_study_provenance.py')
    $env:CLEVERLY_TEST_TIER = 'static'
    $static = @(& $Python -c "from tests.tiers import tier_of; from pathlib import Path; print(*(p.as_posix() for p in sorted(Path('tests/unit').glob('test_*.py')) if tier_of(p)=='static'),sep=chr(10))")
    if ($static.Count -gt 150 -or !$static.Count) { throw 'Check tier scope' }
    Invoke-StudyCheck static $static
}
Remove-Item Env:CLEVERLY_TEST_TIER
& $Python "$PSScriptRoot/verdicts.py"
& $Python -m ruff check .
& $Python -m ruff format --check .
& $Python -m mypy
