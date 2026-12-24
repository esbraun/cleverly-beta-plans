# X317 tutorial execution

This is one documentation build and its tests, with no study, new simulation design, study artifact or statistical decision. Use the reviewed plan and the unmodified tutorial, including its original draws, seeds and refits. The first handoff that says ready to execute pins the exact pushed library commit on `codex/x317-targets`. Never start from a moving branch tip.

## Operator and runner

Use guide/study-vm.md from a configured operator. Check the live inventory first. With fewer than three VMs, preview `python tools/study_vm.py x317-tutorial-a --shards 1 --hours 2` (up to USD 0.26 including setup), recheck slots and launch with the same command plus `--launch` only if permitted. A replacement after verified preemption uses a fresh suffix, preview and slot check. No other VM or disk may be touched. Wait for the ready marker. Use the attached identity, no GitHub credentials on the VM. Keep the runner session active with foreground sleep-and-check polling every few minutes until verified deletion. Never end mid-run. Check the live process and snapshots before resuming after any interruption. No duplicate launch.

On the VM use the pinned SHA as SHA, and run in a fresh directory. Keep logs outside the output.

```bash
set -eu
git clone --depth 32 --branch codex/x317-targets --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-tmle.git lib
cd lib
git show "$SHA":.lean-checkout | git sparse-checkout set --no-cone --stdin
git checkout --detach "$SHA"
test "$(git rev-parse HEAD)" = "$SHA"
test -z "$(git status --porcelain)"
git ls-files --eol docs/examples/model-based-over-time.ipynb
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
uv sync --locked --python 3.13 --extra dev --extra docs
source .venv/bin/activate
python scripts/execute_notebook.py docs/examples/model-based-over-time.ipynb
mkdir "$HOME/out"
cp docs/examples/model-based-over-time.ipynb "$HOME/out/"
```

Check for LF input before execution. Immediately snapshot the single notebook as final using the guide, download, verify SHA256 and the archive member list, and push that notebook alone on the operator side to `codex/x317-targets` with X317 in the subject. This is the only generated output. There are no intermediate outputs or resumable cells. Push any available checkpoints or partial results during the run to the same branch. Never invent a stamp, edit code, alter thresholds or seeds, or rerun to change a result. After a restart resume from the verified snapshot if present.

Run the two targeted checks in the same environment, reporting both exit codes and counts.

```bash
python -m pytest -q tests/unit/test_documentation_runtime.py -k model-based-over-time
python -m pytest -q tests/unit/test_documentation_runtime.py -k model-based-over-time -m slow
```

Delete the owned VM immediately after checks and verified backup. Verify both instance and disk absence. Report sanitized timing, cost estimate, checks and push SHA. No raw cloud details in public files.

