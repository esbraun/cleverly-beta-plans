# PRIORITY: fix study

# Fix-16 declared run brief (`known-mechanism-sample-weights`)

Run-only thread. Report to the Fix-16 row thread ("Fix weighted TMLE with known propensity").
Change no code, threshold, seed, test or artifact. The declaration is
`rows/Fix-16/study-declaration.md` (plans repo); you do not need to read it to run this.

## What

The declared run of `known-mechanism-sample-weights` on branch **`claude/project-thread-jl10mo`**
of `esbraun/cleverly-tmle`, pinned at **RUN_COMMIT = `26b53828`**. Python only: no
container, no R.

Cells (fixed in code; listed so you can check the output), all 26 gated: 4 calibration positives
(`interval_calibration/sw_n1000`, `sw_n4000`, `sw_n16000` `__correctly_specified`, and
`lw_n4000__correctly_specified`) with 8 derived controls, 4 `sample_bias` positives, 4
`target_reading_control` controls, 4 `sample_misspecified` positives, and at `sw_n4000` one
`tilt_misspecified` positive and one `both_misspecified` control; 4,000 replications per
cell, and a primary phase of 2,000 replications at n = 4,000.

Estimated cost: 0.65 CPU-hours of fits, about 1.3 CPU-hours with the harness, so about 30 to 45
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
   python tests/canonical/known_sample_weights/regenerate.py --replicates 4 --output ~/ksw-smoke --jobs $JOBS
   ```

   It ends with `RuntimeError: independent performance gates failed` because 4 replicates cannot
   pass the gates. That is expected. Any other error: stop and report it. Then confirm
   `git status -s` is empty (the smoke writes outside the tree).
5. Declared run, in the background. The job writes its own exit status as the last line of its
   log, because a later shell cannot `wait` on it:

   ```bash
   mkdir -p ~/ksw-logs
   nohup sh -c 'python tests/canonical/known_sample_weights/regenerate.py --output ~/ksw-run --jobs '"$JOBS"'; echo "EXIT=$?"' > ~/ksw-logs/ksw-run.log 2>&1 &
   echo $! > ~/ksw-logs/ksw-run.pid
   ```

   Never pass `--fresh` or `--replicates` to the declared run.
6. Keep alive and watch (below) until the log's last line is `EXIT=<status>`. Report that status.
   A finished run also prints the paths it copied and, if a verdict failed, the driver's error.

## Keep alive

Cloud runner machines restart when a session sits idle, which kills background jobs. Keep the
session active for the whole run: poll in the **foreground** at most every 5 minutes, and never
end your turn while the run is going. A bare foreground `sleep` is blocked in the harness; use a
command that waits by reading instead, for example

```bash
timeout 240 tail -n 5 -f ~/ksw-logs/ksw-run.log; ps -p $(cat ~/ksw-logs/ksw-run.pid)
```

(`timeout` exits 124 after 240 s, which is expected), or a Monitor until-loop on
`grep -q '^EXIT=' ~/ksw-logs/ksw-run.log`. Repeat until the `EXIT=` line appears.

## If the machine restarted (relaunch)

Checkpoints live in `~/.cache/cleverly/runs/known-mechanism-sample-weights/<key>/`
(`tests/canonical/regenerate.py`), where the key hashes the tree; the log and scratch output are
under `~/ksw-logs/` and `~/ksw-run`. The declared form writes into the scratch `--output` and
copies into `tests/canonical/known_sample_weights/` only after the driver ends, so untracked files
there appear only after a completed run. Before relaunching:

1. Check `git status -s`. If any untracked file sits under
   `tests/canonical/known_sample_weights/`, move it out of the tree (for example to
   `~/ksw-moved/`) so the key stays the same; the tree must be clean.
2. Re-export the thread variables (step 2) and relaunch step 5 with a **new, empty** `--output`
   (`~/ksw-run-2`, then `-3`, ...) and a new log name.
3. If the checkpoint directory survived, the new log says it reused the cached phase(s). If it
   did not (or `~` did not survive), the relaunch simply fits from the start, about 40 minutes;
   that is fine. In both cases never pass `--fresh`.

## Where the results go

The run copies its artifacts, `manifest.json` and `run.log` into
`tests/canonical/known_sample_weights/`. Commit everything the run wrote there in one commit on
`claude/project-thread-jl10mo` (no new branch), with the message
`known-mechanism-sample-weights: declared run at RUN_COMMIT`, ending with the attribution
trailers your own session's harness gives you (not another thread's session link).

`git status -s` must be empty afterwards. Then `git pull --rebase origin claude/project-thread-jl10mo`
(other threads may have pushed; the run's files do not conflict with theirs) and
`git push origin HEAD:claude/project-thread-jl10mo`. If the push fails server-side
("commit_refs"), push the same files with the GitHub `push_files` tool to that branch. Open no PR.

A gated study whose verdict fails still publishes its run, and the driver then exits non-zero.
That is a result, not a runner error: commit, push and report it all the same.

## Report to the Fix-16 row thread

- the pushed commit hash;
- the exit status and the last 30 lines of the run log;
- every **gated** row whose `passed` is not `True`, verbatim, and separately any row that is not
  gated (none is expected: every property cell of this study is gated):

  ```bash
  python -c "import pandas as pd; d=pd.read_csv('tests/canonical/known_sample_weights/properties.csv'); g=d.role.isin(['positive','control']); print('GATED, NOT PASSED'); print(d[g & (d.passed!=True)].to_string()); print('NOT GATED'); print(d[~g].to_string())"
  python -c "import pandas as pd; d=pd.read_csv('tests/canonical/known_sample_weights/performance-tests.csv'); print(d[d.passed!=True].to_string())"
  ```

  (every `performance-tests.csv` row is a gated primary row);
- whether `property-failures.csv` exists, and its rows if so;
- the wall time, the scratch and checkpoint paths the driver printed, and any relaunch.

## Do not

- Edit code, rerun after a verdict, or change any replicate count, seed, cell or margin.
- Run the fast test suite or any other study.
- Pass `--fresh`, `--replicates`, `--cache` or `--reference-jobs` to the declared run.
