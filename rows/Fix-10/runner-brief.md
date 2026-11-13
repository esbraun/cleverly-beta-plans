# Fix-10 runner brief: option-stopping-point regeneration

Run-only thread, on the runner model of the project instructions. Report to the row thread
"Fix hazard step-search false nonconvergence" (Fix-10). You may commit and push the files this
declared run writes to the branch below; you may not change code, thresholds, seeds, tests or
artifacts, and you may not rerun to change a result. Never run the full test suite.

Keepalive: cloud runner machines restart when a session sits idle, killing background jobs. Keep
the session active for the whole run with foreground sleep-and-check polling every few minutes,
never end the turn mid-run, and after a restart relaunch as the checkpoint section says.

Both repos are cloned under /home/user. Run every cleverly-tmle command from its root.

Shell variables and exports do not persist between tool calls. Save `$OUT` once with
`echo $OUT > /tmp/fix10-osp.path` and start later commands with `OUT=$(cat /tmp/fix10-osp.path)`;
put the thread exports and `JOBS` in the same command as the background run. If a plain
foreground `sleep` is blocked, poll with an until-loop (`until test -f $OUT.exit; do sleep 30;
done` under a timeout below 10 minutes) and repeat it.

```text
PRIORITY: fix study
Study: option-stopping-point, complete declared regeneration (Fix-10).
Branch: claude/project-thread-sln0rg   Commit: 3f6ece666c99f1a3bc75e56d98705bdee173e0c4  (pushed; HEAD must equal its upstream)
Baseline (committed artifacts): 7833316a48167b5330bf8fa3718682f8b204a0a6
Checker: /home/user/cleverly-beta-plans/rows/Fix-10/check_osp_regeneration.py at plans commit 608b7670311c239f16fc26545c5f9254c3908b83

Setup
  cd /home/user/cleverly-beta-plans && git fetch && git checkout 608b7670311c239f16fc26545c5f9254c3908b83   # holds the checker
  test -f rows/Fix-10/check_osp_regeneration.py
  cd /home/user/cleverly-tmle
  git fetch && git checkout claude/project-thread-sln0rg && git reset --hard 3f6ece666c99f1a3bc75e56d98705bdee173e0c4   # only on a fresh clone
  git status -s                      # must print nothing
  git rev-parse HEAD @{u}            # both 3f6ece666c99f1a3bc75e56d98705bdee173e0c4
  # venv (the run must use the locked stack: Python 3.13.14, numpy 2.5.4, scipy 1.18.1,
  # pandas 3.1.1, scikit-learn 1.9.1, joblib 1.6.0; the check fails on any other)
  uv venv -q --python 3.13 && uv sync --locked --extra dev
  .venv/bin/python -c "import sys,numpy,scipy,pandas,sklearn,joblib;print(sys.version.split()[0],numpy.__version__,scipy.__version__,pandas.__version__,sklearn.__version__,joblib.__version__)"
  JOBS=$(nproc --all)
  export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
         VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
  OUT=$(mktemp -d /tmp/fix10-osp-XXXX)          # new, empty, outside the repository

Run (the command of the committed run.log, with this machine's job count), in the background
with its exit code captured:
  ( .venv/bin/python tests/canonical/option_stopping_point/regenerate.py --output $OUT \
        --jobs $JOBS > $OUT.console 2>&1; echo $? > $OUT.exit ) &
Poll in the foreground until $OUT.exit exists (one command per poll):
  sleep 240; tail -n 3 $OUT.console; cat $OUT.exit 2>/dev/null
  Do not end the turn mid-run: an idle cloud session is reclaimed and kills the job.
  Expected wall time: about 20 minutes at 4 cores (the committed run took 1,168 s). If the run
  has not finished after 2 hours, stop and report the console tail.
  The run succeeded only if $OUT.exit holds 0.

Checkpoints and relaunch
  The declared run keeps its scratch directory and its checkpoints, and prints both paths.
  Record them in the report. After a stop:
    1. git checkout -- tests/canonical/option_stopping_point   # undo a partial copy into the tree
    2. Move every untracked file under tests/canonical/option_stopping_point/ out of the tree.
    3. Check that `git status -s` is empty.
    4. Rerun the same background command with a NEW empty --output (never --fresh).
    5. Confirm that run.log says it reused the checkpoints.

Acceptance (by code; exit status 0 required)
  PYTHONPATH=. .venv/bin/python /home/user/cleverly-beta-plans/rows/Fix-10/check_osp_regeneration.py \
      check --baseline 7833316a48167b5330bf8fa3718682f8b204a0a6 \
      --study-dir tests/canonical/option_stopping_point --commit 3f6ece666c99f1a3bc75e56d98705bdee173e0c4 > $OUT.check 2>&1
  echo "check exit $?"; cat $OUT.check

Commit (only when $OUT.exit holds 0 and the check exits 0), to claude/project-thread-sln0rg:
  every file the declared run copied into tests/canonical/option_stopping_point/
  (property-replicates.parquet, properties.csv, replicates.parquet, summary.csv,
  performance-tests.csv, equivalence.csv, manifest.json, run.log, and any property-failure
  file it wrote), in one commit "Regenerate option-stopping-point at 3f6ece666c99f1a3bc75e56d98705bdee173e0c4 (Fix-10)".
  `git status -s` must then be empty. Push it. If git push fails server-side ("commit_refs"),
  push the same files with the GitHub push_files tool.
  Change no code, threshold, seed, test or artifact by hand. Do not rerun to change a result.
If the run or the check fails: commit nothing, and run step 1 of the relaunch list so the tree is
clean. Report the console tail, run.log and the check output to the row thread, and stop.
Report: the exit codes, the scratch and checkpoint paths, wall time, and the check's summary lines.
```
