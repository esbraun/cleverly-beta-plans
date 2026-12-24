# X311 verification brief

Run only the existing regression checks and documentation build at cleverly-tmle `codex/x311-band` @ 6205f72bc7d3ac1fb6a65d47f5323d8a828afdf5. No study, regeneration, changed seeds, artifacts or thresholds. This is the expensive part of pre-PR verification. Expected under an hour plus setup, one Spot VM for at most two hours, estimated reservation $0.26. No splitting. No local fallback.

Follow guide/study-vm.md. Check running VMs first, wait if three slots occupied. Preview `python tools/study_vm.py x311-check-a --hours 2` then add `--launch` only with a slot and sufficient budget. Never bypass the cap or lock, or touch another run. Keep identifiers and raw logs private. On the ready VM use the public branch, depth 1, verify exact SHA, clean status and LF. Set OMP_NUM_THREADS, MKL_NUM_THREADS, OPENBLAS_NUM_THREADS, BLIS_NUM_THREADS and NUMEXPR_NUM_THREADS to 1. Run from checkout root.

```sh
uv sync --locked --python 3.13 --extra dev --extra docs
. .venv/bin/activate
python -m pytest -q --tb=short tests/unit/test_targeting_curves.py tests/unit/test_targeting_curve_memory.py tests/unit/test_targeting_curves_design.py tests/unit/test_serialization.py tests/unit/test_sweep_coverage.py tests/unit/test_plotting_result_matrix.py::test_the_module_table_lists_every_plot
python -m pytest -q --tb=short tests/unit/test_summary_contract.py -k 'vocabulary or note_codes'
nox -s docs
deactivate
UV_PROJECT_ENVIRONMENT=.venv312 uv run --locked --python 3.12 --extra dev mypy
```

Record each exit, counts, failures and a check of the built conditional-effects pages for the band text. Keep session active in foreground with sleep-and-check polling every few minutes until done, never end mid-run. Send sanitized partial results to the coordinator after each step to commit and push on plans codex/x311-gates. No generated files belong in git. Keep logs private. After interruption verify the handle and confirmed terminal status before resuming only unfinished checks from the last reported step on a newly previewed attempt. Do not rerun to change results. Delete only this VM and check its disk and instance are gone after results are secured. Report elapsed time and cost estimate.
