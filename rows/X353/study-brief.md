# X353 runner brief: the study `thin-node-supplement`

PRIORITY: fix study. Do not start it before the commit below is filled in: the independent review of the change and of this design comes first.

Read only this brief. The run decides nothing, and you read no verdict.

| item | value |
| --- | --- |
| code | cleverly-tmle, commit `COMMIT` (filled in after the independent review) |
| fits | 28,600: 26,200 for the property cells and 2,400 for the primary row |
| cost | 0.39 CPU-seconds a fit in the smoke of 2026-12-30 (520 fits), so about 3.1 CPU-hours and 50 minutes on 4 cores |
| machine | one cloud runner with 4 cores and 16 GB. No shards: setup and merge would cost more than they save |
| time to a pushed result | about 1.5 hours with the setup |
| Scratch | `/tmp/x353-out`, `/tmp/x353-out.stdout.log`, `/tmp/x353.env`, and the run folder that the driver prints |

## Steps

1. Get the code in one lean worktree. Make your own branch at the commit and push it, because the run asks for a clean tree whose head is on GitHub:

   ```bash
   git fetch origin claude/project-thread-qe7h19
   git checkout -B YOUR_BRANCH COMMIT
   git push -u origin YOUR_BRANCH
   python3.13 -m venv .venv && .venv/bin/pip install -e '.[dev]'
   ```

2. Write the settings that every later command block reads first with `source /tmp/x353.env`:

   ```bash
   cat > /tmp/x353.env <<'EOF'
   export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
   export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONPATH=.
   export O=/tmp/x353-out
   EOF
   ```

3. Run it. The log stays outside `$O`, which must be empty at the start:

   ```bash
   source /tmp/x353.env
   git status --short   # must print nothing
   nohup .venv/bin/python tests/canonical/thin_node_supplement/regenerate.py --output $O --jobs $(nproc --all) > $O.stdout.log 2>&1 &
   echo $! > /tmp/x353.pid
   ```

4. Keep the session active until the run has ended, and never end your turn before. One check is one call, with the Bash timeout at `3300000`:

   ```bash
   python PLANS/tools/wait_run.py --pid $(cat /tmp/x353.pid) --log /tmp/x353-out.stdout.log --max-minutes 50
   ```

   If that timeout is refused, use `--max-minutes 9` with the timeout `600000` and say so in your report.
5. The run ends with an error when a gate is red. That is a result and not a failure of the run, as long as `manifest.json` was written. Commit in either case what the run wrote into `tests/canonical/thin_node_supplement/`, and nothing else, and push it to your branch. Files that `.gitignore` drops need `git add -f`.
6. Report to the row's thread: the branch, the commit, the runtime, the last 5 lines of the log, and whether the run ended with an error. Open no pull request.
7. Delete everything on the `Scratch` line.

## If the run stops

Start the same command again. The driver keeps its finished fits in its own run folder and reads them back. Before that, move files that the run already wrote into `tests/canonical/thin_node_supplement/` out of the tree, and check that `git status --short` prints nothing, because the key of the run holds the tree. The run is shorter than an hour, so no checkpoint is pushed: after the loss of the machine, start again from step 1.

You may commit the files that the run writes and push them to your branch. You never change code, thresholds, seeds, tests or artifacts, and you never run it again to change a result.
