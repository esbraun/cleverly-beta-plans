# Runner brief: `correlated-contrast-interval` (row X334)

- Placement: one cloud session with 4 cores. About 90 CPU-minutes, so 25 to 35 minutes of running. Setup about 15 minutes.
- Commit: cleverly-tmle `d68f6ab26cbd288c25bdb884354463b739e87d5e` (branch `codex/x334`, PR 1361).
- Your authority: run exactly this, commit the files the run writes, push them to your own branch and report. Never change code, thresholds, seeds, tests or artifacts. Never rerun to change a result. Open no PR.
- Reviews: [implementation](implementation-review.md) and [design](design-review.md), both closed.

## Steps

1. Put your session's own branch of cleverly-tmle on the commit and push it. The run refuses to start unless HEAD equals its pushed upstream and the tree is clean.

   ```bash
   cd /home/user/cleverly-tmle
   git fetch origin codex/x334
   B=$(git branch --show-current)          # your session branch, never codex/x334 or main
   git checkout -B "$B" d68f6ab26cbd288c25bdb884354463b739e87d5e
   git push -u origin "$B"
   git status --short                       # must print nothing
   ```

2. Python 3.11 or newer with `pip install -e ".[dev]"` in a virtual environment outside the repository.

3. Write the env file and source it at the start of every command block.

   ```bash
   cat > /tmp/x334.env <<'EOF'
   export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
   export O=/tmp/x334-study
   EOF
   ```

4. Start the run. `$O` must not exist or must be empty, and the log stays outside it.

   ```bash
   . /tmp/x334.env; cd /home/user/cleverly-tmle
   nohup python -m tests.canonical.correlated_contrast_interval.regenerate --output "$O" --jobs $(nproc --all) > "$O.stdout.log" 2>&1 &
   echo $! > /tmp/x334.pid
   ```

5. Wait with one call, Bash timeout `3300000`. Never end your turn while the run goes.

   ```bash
   python /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat /tmp/x334.pid) --log /tmp/x334-study.stdout.log --done-file /tmp/x334-study/manifest.json --max-minutes 50
   ```

   If the long timeout is refused, use `--max-minutes 9` with timeout `600000`.

6. If the process stops without a manifest (a restart of the machine), move any untracked files under `tests/canonical/correlated_contrast_interval/` out of the tree, check that `git status --short` prints nothing, and start step 4 again with a new empty `O`. It resumes from its checkpoints: confirm that the log says so. Do not pass `--fresh`.

7. The driver copies the artifacts into `tests/canonical/correlated_contrast_interval/`, also when a gate is red. It then stops with an error that names the gates. A red gate is a result: do not rerun.

8. Commit every file under `tests/canonical/correlated_contrast_interval/` in one commit ("X334: record the correlated contrast interval study"; use `git add -f` for ignored file types) and push it to your branch.

9. Report once to the row's thread, "Review near-equal contrast repair [X334]": the commit, the branch, the exit status, the last 20 lines of the log, `properties.csv` (columns cell, coverage, failed_replicates, passed and every column that ends in `_passed`), `primary-gates.csv`, and the scratch and checkpoint paths that the driver prints. Report a crash the same way, with the traceback.

10. Keep the scratch and the checkpoints. Then end your turn.

Scratch: `/tmp/x334-study`, `/tmp/x334-study.stdout.log`, `/tmp/x334.env`, `/tmp/x334.pid`, and the checkpoint folder that the driver prints. They go with the machine.
