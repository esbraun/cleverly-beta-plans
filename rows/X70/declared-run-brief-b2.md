# X70 part (b2) declared run brief (hazard-time-varying-multinode)

This is a FEATURE study, not a fix row, so fix-row runs keep compute priority. Run it on the local
study queue (16 cores, preferred). Report to the X70 thread
(cmsg_01SGEzGjUnRawkmyRzYxJfL96S1QKuLsCCn7Y8a98nXquC). Change no code.

## What

The declared run of `hazard-time-varying-multinode` (plan `rows/X70/plan.md` rev 3.8 and its
addendum; reviews `impl-review-b2.md` and `review-rev-3.8.md`). Every replicate count is set from
the committed pilot, and the design test skips nothing. It runs on branch
**`claude/x70-part-b2`** of cleverly-tmle, pinned at **10d19ab9** (RUN_COMMIT).

Counts: primary 2,400; calibration 15,600 on each of `multinode` and `crossfit`; robustness 1,200
per configuration and 2,800 for `outcome_correct` at n = 2,000; the untargeted `outcome_correct`
arms 1,200 at n = 8,000; the ladder 800 at n = 1,000, 2,000 and 8,000; `iterated_mean_difference`
800. All at n = 2,000 unless stated.

Estimated cost: about 61,000 core-seconds, or 17 core-hours (25 with a 1.5x margin), from the
pilot's per-draw timings. That is about 1.1 hours on 16 cores (about 1.6 with the margin), or about
4.5 to 6.5 hours on a 4-core cloud container. There is no comparator, so no container starts.

The run checkpoints each fit set as it goes (`tests/canonical/declared_run.py`) and keeps its
scratch directory and checkpoints until the PR merges. A crashed run resumes from them when it is
started again with a new empty `--output`, and `run.log` records what it reused.

## Steps

1. Fetch `esbraun/cleverly-tmle` and check out `claude/x70-part-b2`. Check that
   `git rev-parse --short HEAD` equals RUN_COMMIT and equals `origin/claude/x70-part-b2`. Stop and
   report if not. The declared-run guard needs a clean tree with HEAD equal to its upstream.
2. Set up the environment as `README.md` describes (uv, the `dev` extra), then:
   `export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`
   The guard refuses to start if any thread variable is not 1.
3. Smoke, about a minute; it must exit 0:
   `python -m tests.canonical.hazard_time_varying_multinode.regenerate --replicates 4 --output /tmp/htvm-run-smoke --jobs $(nproc --all)`
   Performance gates fail at 4 replicates. That is expected and is not an error.
4. Declared run:
   `python -m tests.canonical.hazard_time_varying_multinode.regenerate --output /tmp/htvm-run --jobs $(nproc --all) 2>&1 | tee /tmp/htvm-run.log`
   If the machine or container restarts, run the same command again with a NEW empty `--output`,
   for example `/tmp/htvm-run-2`. It resumes from its checkpoints. Never pass `--fresh` or
   `--replicates`.
5. The run copies its artifacts, `manifest.json` and `run.log` into
   `tests/canonical/hazard_time_varying_multinode/`. Those include `summary.csv`,
   `performance-tests.csv`, `equivalence.csv`, `replicates.parquet`, `properties.csv`,
   `property-replicates.parquet`, and `property-failure-accounting.csv` and
   `property-failure-witnesses.parquet` if the run writes them. Make branch
   `x70/hazard-time-varying-multinode-run` from RUN_COMMIT and commit everything the run wrote, in
   one commit with the message `hazard-time-varying-multinode: declared run`. `git status` must be
   clean afterwards. Push with `git push -u origin x70/hazard-time-varying-multinode-run`. If the
   push fails with "commit_refs", use the GitHub tool `push_files`. Open no PR.
6. Report to the X70 thread:
   - the pushed commit;
   - the exit status and the last 30 log lines;
   - every property or performance row whose verdict is not "pass", verbatim;
   - the wall time, and the scratch and checkpoint paths the driver printed.

A gated study whose verdict fails still publishes its run, and the driver then exits non-zero.
That is a result, not a runner error: commit and report it all the same.

## Keep alive

The container restarts when idle. While the run is going, poll in the foreground with sleep and a
check at intervals of 10 minutes or less, and tail the log each time.

## Do not

- Edit code, rerun after a verdict, or change any replicate count, seed or cell.
- Run the fast test suite or any other label.
