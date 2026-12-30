# X381 build checks

Use PowerShell in the parent of `tmle`, `base` and `plans`. The commands below describe the successful invocations and the known failures. Output files in this directory use UTF-8 and LF. The large checkpoints stay in scratch. `run.ps1` sets the import order, checks the imported path and allocates fresh pytest temporary directories. It chooses the worktree as the working directory. For the trial it uses the frozen source with the library's tests on the search path. The test copies for the frozen comparison live outside the checkout.

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$py='env/Scripts/python.exe'
$b='plans/rows/X381/evidence/build'
$r="$b/run.ps1"
& $py "$b/freeze.py"
& $r tmle -m pytest -q --tb=short tests/unit/test_score_assessment_tmle.py tests/unit/test_score_silent_cells.py tests/unit/test_projection_fold_rank.py tests/unit/test_projection_pull_factors.py
& $r scratch/trial "../$b/trial.py"
& $r tmle -u "../$b/mutations.py"
foreach ($t in 'base','scratch/trial','tmle') { & $r $t "../$b/controls.py" }
foreach ($t in 'base','tmle') {
    foreach ($s in 'shared','target_fields','bits','zero') { & $r $t -u "../$b/$s.py" }
}
foreach ($s in 'guards','weighted') { & $r tmle -u "../$b/$s.py" }
& "$b/replay.ps1"
foreach ($t in 'base','tmle') { & $r $t -u "../$b/comparison.py" fits }
& $r tmle -u "../$b/comparison.py" compare
& $r scratch/trial -u "../$b/trial_sweep.py"
foreach ($t in 'base','scratch/trial','tmle') { & $r $t "../$b/labels.py" }
foreach ($t in 'base','tmle') { & $r $t -u "../$b/witness.py" }
& $r tmle "../$b/selection.py"
$env:CLEVERLY_TEST_TIER='static'
& $r tmle -m pytest -q -n 2 --dist loadgroup --tb=short tests/unit
$env:CLEVERLY_TEST_TIER=$null
$files=Get-Content "$b/near.txt" | Where-Object {$_ -notmatch 'test_(score_assessment_tmle|score_silent_cells|projection_fold_rank|projection_pull_factors|cluster_centring_sites|learned_rule_fold_covariance_sites)\.py$'}
& $r tmle -m pytest -q -n 2 --dist loadgroup --tb=short --disable-warnings @files
$ids=Get-Content "$b/failed.txt"
& $r base -m pytest -q --disable-warnings --tb=short @ids
& $r tmle -m pytest -q --tb=short tests/unit/test_cluster_centring_sites.py tests/unit/test_learned_rule_fold_covariance_sites.py tests/unit/test_recorded_before.py tests/unit/test_score_assessment_tmle.py tests/unit/test_score_silent_cells.py
& $r tmle -m pytest -q --disable-warnings --tb=short tests/unit/test_conditional_contrast.py
& $r tmle -m pytest -q --tb=short tests/unit/test_recorded_before.py
& $r tmle -u "../$b/quality.py"
& $r tmle "../$b/docs.py"
$env:PIP_NO_INDEX='1'
$env:UV_OFFLINE='1'
& $r tmle -m nox -s docs --no-install --no-venv '--' -c ../scratch/offline -q
```

The first replay preceded the weighted cluster repair. The final replay used fresh checkpoints and repeated the comparison and witnesses against the same BASE. The first static run and the selected test run are recorded before repairs. The reruns cover the failed checks and affected files. `collect.py` reads this run's saved logs under `tmp` and checks the exported results. It expects those logs, including earlier runs. For the 62-case selection in the library checkout use the expression following `-k` in `trial.py` and the two score test files. The final separate-loss mutation ran with `mutations.py separate` after the other 31. Each mutation temporarily replaces one or more Python definitions in memory.

The comparison runs the existing probe designs serially per tree, adds the row status to the sweep and retains the original numeric fields for the original comparison script. The review harness substitutes the new private helper and reads the current error ratio. The old equation ratio has no direct counterpart in rev 4. The two review scripts that used a scratch copy of a law read the corresponding checked-in law. The configuration for the offline documentation build imports the checked-in settings and disables remote inventories. The impact command limits Git diffs to the edited areas.
