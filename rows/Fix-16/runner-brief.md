# PRIORITY: fix study

# Fix-16 declared run brief (`known-mechanism-sample-weights`)

Run-only thread. Report to the Fix-16 row thread ("Fix weighted TMLE with known propensity").
Change no code, threshold, seed, test or artifact. The declaration is
`rows/Fix-16/study-declaration.md` (plans repo); you do not need to read it to run this.

## What

The declared run of `known-mechanism-sample-weights` on branch **`claude/project-thread-jl10mo`**
of `esbraun/cleverly-tmle`, pinned at **RUN_COMMIT = `3e18049a`**. Python only: no
container, no R.

Cells (fixed in code; listed so you can check the output): 4 gated calibration positives
(`interval_calibration/sw_n1000`, `sw_n4000`, `sw_n16000` `__correctly_specified`, and
`lw_n4000__correctly_specified`) with 8 derived controls, 4 `sample_bias` positives, 3
`target_reading_control` controls, 3 reported `sample_misspecified` cells; 4,000 replications per
cell, and a primary phase of 2,000 replications at n = 4,000.

Estimated cost: 0.43 CPU-hours of fits, about 1 CPU-hour with the harness, so about 20 to 30
minutes of wall time on 4 cores. The run checkpoints and resumes
(`tests/canonical/declared_run.py`).

## Steps

1. Clone `esbraun/cleverly-tmle` (or reuse a clone) and check out `claude/project-thread-jl10mo`.
   Run `git fetch origin && git status -s && git rev-parse --short HEAD origin/claude/project-thread-jl10mo`.
   The tree must be clean and both hashes must equal RUN_COMMIT. If the branch tip has moved past
   RUN_COMMIT, do not check out RUN_COMMIT detached (the run guard needs HEAD equal to its pushed
   upstream): stop and report both hashes.
2. Set up the environment as `README.md` describes (uv, the `dev` extra). Then, in every shell you
   use for the steps below:

   ```bash
   export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
   export JOBS=$(nproc --all)
   ```

3. Smoke gate (about a minute). It must print `smoke gate: passed` and exit 0; otherwise stop and
   report its whole output:

   ```bash
   python -m tests.studies.known_sample_weights_properties smoke --draws 2
   ```

4. Primary-phase smoke (about a minute):

   ```bash
   python tests/canonical/known_sample_weights/regenerate.py --replicates 4 --output /tmp/ksw-smoke --jobs $JOBS
   ```

   It ends with `RuntimeError: independent performance gates failed` because 4 replicates cannot
   pass the gates. That is expected. Any other error: stop and report it. Then confirm
   `git status -s` is empty (the smoke writes outside the tree).
5. Declared run, in the background, writing a log:

   ```bash
   nohup python tests/canonical/known_sample_weights/regenerate.py --output /tmp/ksw-run --jobs $JOBS > /tmp/ksw-run.log 2>&1 &
   echo $! > /tmp/ksw-run.pid
   ```

   Never pass `--fresh` or `--replicates` to the declared run.
6. Keep alive and watch (below) until the process exits. Then record its exit status:
   `wait $(cat /tmp/ksw-run.pid); echo $?` if the shell still owns it, else read the last lines of
   `/tmp/ksw-run.log`: a finished run prints the paths it copied and, if a verdict failed, the
   driver's error.

## Keep alive

Cloud runner machines restart when a session sits idle, which kills background jobs. Keep the
session active for the whole run: poll in the **foreground** with a sleep-and-check loop at most
every 5 minutes (for example `sleep 240; tail -5 /tmp/ksw-run.log; ps -p $(cat /tmp/ksw-run.pid)`),
and never end your turn while the run is going.

## If the machine restarted (relaunch)

A regenerate run writes primary artifacts into `tests/canonical/known_sample_weights/` before
its property phase ends, and the run key hashes the tree. Before relaunching:

1. Move every untracked file under `tests/canonical/known_sample_weights/` out of the tree (for
   example to `/tmp/ksw-moved/`), and check that `git status -s` is empty.
2. Re-export the thread variables (step 2) and relaunch step 5 with a **new, empty** `--output`
   (`/tmp/ksw-run-2`, then `-3`, ...) and a new log name.
3. Confirm that the new log says it reused the cached phase(s) from the checkpoints printed by
   the first run. Never pass `--fresh`.

## Where the results go

The run copies its artifacts, `manifest.json` and `run.log` into
`tests/canonical/known_sample_weights/`. Commit everything the run wrote there in one commit on
`claude/project-thread-jl10mo` (no new branch), with the message
`known-mechanism-sample-weights: declared run at RUN_COMMIT` and these trailers:

```
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_015s36CkbNC9dYBh5cizZmNU
```

`git status -s` must be empty afterwards. Then `git pull --rebase origin claude/project-thread-jl10mo`
(other threads may have pushed; the run's files do not conflict with theirs) and
`git push origin HEAD:claude/project-thread-jl10mo`. If the push fails server-side
("commit_refs"), push the same files with the GitHub `push_files` tool to that branch. Open no PR.

A gated study whose verdict fails still publishes its run, and the driver then exits non-zero.
That is a result, not a runner error: commit, push and report it all the same.

## Report to the Fix-16 row thread

- the pushed commit hash;
- the exit status and the last 30 lines of the run log;
- every row of `properties.csv` and `performance-tests.csv` whose `passed` is not `True`,
  verbatim (`python -c "import pandas as pd; d=pd.read_csv('tests/canonical/known_sample_weights/properties.csv'); print(d[d.passed!=True].to_string())"`, and the same for `performance-tests.csv`);
- whether `property-failures.csv` exists, and its rows if so;
- the wall time, the scratch and checkpoint paths the driver printed, and any relaunch.

## Do not

- Edit code, rerun after a verdict, or change any replicate count, seed, cell or margin.
- Run the fast test suite or any other study.
- Pass `--fresh`, `--replicates`, `--cache` or `--reference-jobs` to the declared run.
