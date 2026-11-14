# X70 part (a) declared run brief (hazard-multinode)

FEATURE study (not a fix row): fix-row runs keep priority for compute. Run-only thread on Sonnet
medium. Report to the X70 thread (cmsg_01SGEzGjUnRawkmyRzYxJfL96S1QKuLsCCn7Y8a98nXquC). Change no
code.

## What

The declared run of `hazard-multinode` (plan `rows/X70/plan.md` rev 3.4; design review and
re-review in `rows/X70/design-review-a.md`; replicate counts set from the committed calibration
and wrong-learner pilots), on branch **`claude/x70-part-a`** of cleverly-tmle, pinned at
**5ba870d** (RUN_COMMIT).

Estimated cost: about 35,800 fits, about 20 CPU-h (25 with margin), from the pilot's per-fit
timings. The 200-draw one-step cell (about 100 s a draw) is the slowest part. That is about
1.5 h on the 16-core local machine, or 5 to 6 h on a 4-core cloud container. The run
checkpoints and resumes (`tests/canonical/declared_run.py`).

## Steps

1. Clone `esbraun/cleverly-tmle` and check out `claude/x70-part-a`. Verify that
   `git rev-parse --short HEAD` equals RUN_COMMIT and equals `origin/claude/x70-part-a`.
   Stop and report if not. The declared-run guard needs a clean tree with HEAD equal to its
   upstream.
2. Set up the environment as `README.md` describes (uv, the `dev` extra). Then:
   `export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`
3. Smoke (about a minute), which must exit 0:
   `python -m tests.canonical.hazard_multinode.regenerate --replicates 4 --output /tmp/hazard-multinode-smoke --jobs $(nproc --all)`
   (performance gates fail at 4 replicates; that is expected and not an error.)
4. Declared run:
   `python -m tests.canonical.hazard_multinode.regenerate --output /tmp/hazard-multinode-run --jobs $(nproc --all) 2>&1 | tee /tmp/hazard-multinode-run.log`
   If the container restarts, rerun the same command with a NEW empty `--output` (for example
   `/tmp/hazard-multinode-run-2`). It resumes from its checkpoints, and `run.log` records what it
   reused. Never pass `--fresh` or `--replicates`.
5. The run copies its artifacts, `manifest.json` and `run.log` into `tests/canonical/hazard_multinode/`.
   Make branch `x70/hazard-multinode-run` from RUN_COMMIT and commit everything the run wrote in one
   commit (`git status` clean afterwards). Push with `git push -u origin x70/hazard-multinode-run`. If
   the push fails with "commit_refs", use the GitHub tool push_files. Open no PR.
6. Report to the X70 thread:
   - the pushed commit;
   - the exit status and the last 30 log lines;
   - every property or performance row whose verdict is not "pass", verbatim;
   - wall time and the scratch and checkpoint paths the driver printed.

A gated study whose verdict fails still publishes its run, and the driver then exits non-zero.
That is a result, not a runner error: commit and report it all the same.

## Keep alive

The container restarts when idle. While the run is going, poll in the foreground with sleep and
check, at intervals of 10 minutes or less, and tail the log each time.

## Do not

- Edit code, rerun after a verdict, or change any replicate count, seed or cell.
- Run the fast test suite.
