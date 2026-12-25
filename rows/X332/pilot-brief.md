# X332: runner brief, the sizing pilot of `learned-rule-fold-covariance`

**Placement.** Cloud, four runners, one shard each, 4 cores. Measured rate: about 63 CPU-hours in
all, 16 per shard, so about 4 to 5 hours per runner with setup. It is a pilot, not the study: it sizes the
study's cells. The study itself stays on hold for the independent review and gets its own brief.

**You are a runner.** Follow this page. Never change code, seeds or counts, and never rerun to change a
result. Send the row's thread one message when your shard finishes or fails, and nothing before.

1. cleverly-tmle, detached at `db494c32df4501502de7cc6e630c843962ab5963` (branch `claude/project-thread-pzqu72`), in a worktree
   `~/x332-pilot` of the machine's clone: `git fetch origin claude/project-thread-pzqu72`, then
   `git worktree add --detach ~/x332-pilot db494c32df4501502de7cc6e630c843962ab5963`. Install as `docs/development/contributing.md` says
   (Python 3.13, the `dev` extra). Check `git status --short` is empty.
2. Env file `~/x332-env.sh`, sourced by every command block:

   ```bash
   cd ~/x332-pilot && . .venv/bin/activate
   export PYTHONPATH=. SHARD=<i>   # your shard, 1 to 4
   export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
   export PARTS=~/x332-parts
   ```
3. Launch in the background:
   `nohup python -W ignore -m tests.studies.learned_rule_fold_covariance_pilot --parts $PARTS --jobs $(nproc --all) --shard $SHARD/4 > ~/x332-pilot.log 2>&1 & echo $! > ~/x332.pid`.
   The log prints `done/total part seconds` per part of 25 draws. A part on disk is complete, so
   the same command resumes after a stop.
4. Wait with `python <plans>/tools/wait_run.py --pid $(cat ~/x332.pid) --log ~/x332-pilot.log --max-minutes 50`
   (Bash timeout 3300000; if refused, `--max-minutes 9` with 600000). Never end your turn mid-run.
5. At least hourly and at the end, copy `$PARTS/*.parquet` into `x332-pilot-parts/` of a second
   checkout of your own branch in cleverly-tmle, `git add -f`, commit, push. This branch is never
   merged and gets no pull request.
6. Compare your rate at the first hour with 16 CPU-hours per shard. If it is on track to take 50%
   longer, say so once to the row's thread.
7. Your last message gives: the shard, the parts written of the total, the branch and commit, the
   wall time, and the number of rows with a non-empty `error` column.

Scratch: `~/x332-parts`, `~/x332-pilot`, `~/x332-pilot.log`, `~/x332-env.sh`, `~/x332.pid`. Delete them
once the row's thread confirms receipt.

**The row's thread** then collects the four branches' parts in one folder, runs the module with
`--summarize`, commits the CSV, and deletes the runner branches.
