# X210 verification brief

Codex X210 owns the merge. This is a verification job only. No study, registration, evidence regeneration or change to tracked files. Run on one Spot VM for at most one hour under the user instruction to reserve local compute for light checks. No shards or study outputs.

Use guide/study-vm.md operator steps from the plans worktree. Confirm the pin, row owner and overlap first. Use the private configuration and check all active instances immediately before preview and launch. Wait at three. Preview `python tools/study_vm.py x210-check-a --hours 1`, then the identical command with `--launch` only after a successful preview within budget and another slot check. Never bypass the lock. Wait for the VM's own ready marker. Use IAP and no GitHub credentials. Privately verify the requested instance and disk. Keep stdout and logs private outside the checkout.

On the VM run the following on the pinned upstream revision.

```bash
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nproc --all
git clone --depth 1 --branch codex/x210-coverage --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-tmle.git x210
cd x210
git show HEAD:.lean-checkout | git sparse-checkout set --no-cone --stdin
git sparse-checkout add 'tests/canonical/ltmle_survival/**' 'tests/canonical/tmle_mar_arm_indexed_cvtmle/**'
git checkout
test "$(git rev-parse HEAD)" = 016e63cc159a4e22e1f668caf10b109662ee2f9b
test "$(git rev-parse HEAD)" = "$(git rev-parse '@{upstream}')"
test -z "$(git status --porcelain)"
git ls-files --eol tests/canonical/ltmle_survival/properties.csv
uv sync --locked --python 3.13 --extra dev --extra docs
source .venv/bin/activate
set +e
ruff check .
ruff format --check .
mypy
python -m tests.prose
python -m pytest -q tests/unit/test_sweep_coverage.py tests/unit/test_plotting_result_matrix.py tests/unit/test_simultaneous_cells.py
python -m pytest -q tests/unit/test_arm_indexed_cvtmle_method_study.py -k 'study_bands_use_the_draws or tolerance_clears_the_offset or band_critical_values_match or diagonal_covariance_band_fails'
nox -s docs
git status --short
```

Check LF before continuing. Run independent gates even if one fails, report each status separately. A clean nox environment may use the uv backend. Keep the runner turn active, using foreground sleep and checks every few minutes through completion. Report completed gates and partial results promptly to the coordinator for a plans checkpoint push. There are no study files to push. Keep a private checkpoint of command exit codes outside the checkout on each gate. Resume only the unfinished gates after interruption, first checking live handles and private snapshots per guide/study-vm.md. Use a fresh label and repeat preview and capacity checks for a replacement VM. Never rerun to obtain a different outcome. Return only sanitized results to the coordinator. Verify receipt, delete only this VM and confirm no matching disks or instances remain.
