# X395 runner brief: the rest of the replay of registered studies

PRIORITY: fix study. Read only this brief. The run decides nothing, and you judge nothing.

It refits draws of 28 registered studies from their own seeds and notes which risk-ratio intervals X395's rule would move.

| item | value |
| --- | --- |
| runners | two, each a cloud machine with 4 cores and 16 GB. **Runner A takes parts 0 to 3 (`FIRST=0`), runner B parts 4 to 7 (`FIRST=4`)** |
| code | cleverly-tmle, commit `fcae02df915bfdb07c1e94d8c87d6d709453331f`. Nothing is committed there |
| script | this repo, commit `6a4e89c91a4daebf1ef1670d3d6b9b66c3942ab7` or any later main, `rows/X395/audit-run/audit_shard.py` |
| cost | 76,274 keys, 27 to 42 CPU-hours in all: 3.5 to 5.5 hours for each runner, plus the setup |
| results | `rows/X395/audit-run/part0.jsonl` to `part7.jsonl`, pushed to your own thread's branch of this repo |
| Scratch | `/home/user/x395-lib`, `/tmp/x395*` |

## Steps

1. The library, in a worktree of the machine's clone, with its environment (about 5 minutes):

   ```bash
   cd /home/user/cleverly-tmle
   git cat-file -e fcae02df915bfdb07c1e94d8c87d6d709453331f || git fetch origin fcae02df915bfdb07c1e94d8c87d6d709453331f
   git worktree add --detach /home/user/x395-lib fcae02df915bfdb07c1e94d8c87d6d709453331f
   cd /home/user/x395-lib && uv sync --locked --extra dev --python 3.13
   uv pip install --python .venv/bin/python pyarrow threadpoolctl
   ```

2. This repo: `cd /home/user/cleverly-beta-plans && git fetch origin main && git checkout -B YOUR_BRANCH origin/main && git push -u origin YOUR_BRANCH`.
3. The settings. Every later command block starts with `source /tmp/x395.env`:

   ```bash
   cat > /tmp/x395.env <<'EOF'
   export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
   export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
   export PYTHONPATH=/home/user/x395-lib/src:/home/user/x395-lib
   export PY=/home/user/x395-lib/.venv/bin/python
   export R=/home/user/cleverly-beta-plans/rows/X395/audit-run
   export FIRST=0   # runner B: 4
   EOF
   ```

4. Start. Each part is one process:

   ```bash
   source /tmp/x395.env
   nohup bash $R/run4.sh $FIRST > /tmp/x395-run.log 2>&1 &
   echo $! > /tmp/x395.pid
   ```

   After two minutes each `/tmp/x395-partK.log` holds a line `study 0 done`, and no log holds a traceback. If one does, stop and report it.
5. Keep the session active until the run has ended, and never end your turn before. One check is one call, with the Bash timeout at `3300000`. It also pushes the saved batches:

   ```bash
   source /tmp/x395.env
   python /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat /tmp/x395.pid) --log /tmp/x395-run.log --done-file /tmp/x395.done --progress-cmd "wc -l $R/part*.jsonl | tail -1" --checkpoint-cmd "bash $R/checkpoint.sh" --max-minutes 50
   ```

   If that timeout is refused, use `--max-minutes 9` with the timeout `600000` and say so in your report.
6. A line `switch` in a part's log is an expected result: go on. If its `label` is `supported`, send the line to the row's thread at once and go on. A line `error` is one key that failed: go on, and list it in the report.
7. At the end run `bash $R/checkpoint.sh` once more and check that your four files are on GitHub. Open no pull request.
8. Report to the row's thread, "Review high-risk ratio interval plan [X395]": your branch and commit, the runtime, `/tmp/x395-summary.txt` (its "missing keys" also counts the other runner's parts), and all `switch` and `error` lines.
9. Delete everything on the `Scratch` line (`git worktree remove --force /home/user/x395-lib` in the library clone).

## If the run stops

Start step 4 again. Each part goes on after its last saved batch of 10 keys. On a new machine do steps 1 to 3 first, with the branch that holds the saved batches in place of `origin/main`.

You may commit the files `part*.jsonl` and push them to your branch. You never change the scripts, the seeds or the library, and you never run a part again to change a result.
