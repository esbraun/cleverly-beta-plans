# Runner brief: X11 (b2)(1) declared run of `learned-regimen-ltmle-three-node-adaptive`

Runner model and effort: Sonnet 5.5 (`claude-sonnet-5-5`), medium effort. Mechanical work only:
change no code, script, threshold, seed, test or artifact, and never rerun anything to change a
result.

**Placement: cloud, one runner on 4 cores.** Work: 9,600 fits at about 5.3 CPU-s each, harness
included, so about 14 CPU-h, about 3.5 to 4 hours wall on 4 cores, plus setup and push.

## What to run

- Code: cleverly-tmle branch `claude/project-thread-kw0z0u`, commit `13038353caf633a47216b0e0e72f1421c230369d` exactly, in a fresh
  checkout with its `.venv` (`uv venv --python 3.13 && uv pip install -e ".[dev]" "scikit-learn<1.10"`). Check that
  `git rev-parse HEAD` equals that commit, that it equals `git rev-parse @{u}`, and that
  `git status -s` is empty.
- Declaration, for reference only: cleverly-beta-plans `rows/X11/plan-b2.md` section 5b.

From the cleverly-tmle checkout:

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nproc --all
J=$(nproc --all)
mkdir -p $HOME/b2arun-logs
nohup env PYTHONPATH=src .venv/bin/python -m tests.canonical.learned_regimen_ltmle_three_node_adaptive.regenerate \
  --output $HOME/b2arun-1 --jobs $J > $HOME/b2arun-logs/run-1.log 2>&1 &
```

The driver refuses to start unless the tree is clean, HEAD equals its pushed upstream and every
thread variable is 1. If it refuses, fix only the environment (the exports, the checkout) and
start again. Its first lines print the scratch directory and the checkpoint directory: note both.

**Keep the session active for the whole run.** A cloud runner restarts when its session sits
idle, which kills background jobs. Never end your turn mid-run. Poll in the foreground with a
sleep-and-check loop every 3 to 5 minutes, and print one short status line per check: the
process alive or not, and the last log line.

**Budget stop.** The driver prints no running count of fits, so the guard is wall time. If the run
has not finished after 6 hours of run time on 4 cores (24 CPU-h; scale by 4 / `J` on another
size), stop it (`kill` the driver's process group) and report the elapsed time and the last log
lines to the row thread. Do not relaunch. Time spent before a restart counts.

**Relaunch after a crash or a machine restart.** The run writes primary artifacts into
`tests/canonical/learned_regimen_ltmle_three_node_adaptive/` before its property phase ends, and its run
key hashes the tree. So before relaunching:

1. Move every untracked file under `tests/canonical/learned_regimen_ltmle_three_node_adaptive/` out of the
   tree (for example to `$HOME/b2arun-moved-N/`).
2. Check that `git status -s` is empty.
3. Rerun the same command with a new empty `--output` (`$HOME/b2arun-2`, then `-3`) and a new log
   name. Never pass `--fresh`.
4. Confirm the new log says it reused the cached phases.

**Failures.** A fit that fails is recorded and counted, never refilled: do not rerun to recover
one. A `HarnessMismatch` (rule L4 or the exactness gate) stops the run: report the traceback to
the row thread and do not relaunch. If the run ends with a failed verdict, it still copies its
artifacts into the study directory before it stops with the driver's error; commit them as below
and report. A red verdict is the row thread's to read: the design gives a red cell a chance of
about 0.05, so a red is not by itself a reason to stop or rerun.

## When it finishes

1. Check `git status -s`: the new files are under
   `tests/canonical/learned_regimen_ltmle_three_node_adaptive/` only.
2. Commit every file the run copied there (`git add -f` for ignored files such as `.gz` and
   `.parquet`), with the message "learned-regimen-ltmle-three-node-adaptive: declared run" and these
   trailers:

   ```
   Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
   ```

   Push to `claude/project-thread-kw0z0u`. If the push fails with "commit_refs", push the same
   files with the GitHub `push_files` tool.
3. Report to the row thread: the commit, the median `weight_log_rmse_1` to `_3` of the primary rows (from `harness.csv.gz`), the summary and verdict table the driver prints, the
   failure count, the wall time and CPU-h, the restarts, `nproc --all`, and the scratch and
   checkpoint directories. Keep the scratch directory and the checkpoints. Do not open a pull
   request.
