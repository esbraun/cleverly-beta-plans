# Fix-2 main run brief (band-t-reference and band-t-reference-held-out)

PRIORITY: fix study. Run-only thread. Report to the Fix-2 thread
(cmsg_01SGEzGjUnRawkmyRzYxJfL9U7s9FBHmjdbd7DZtZZUUvu). Change no code.

## What

The declared runs of both Fix-2 studies (plan `rows/Fix-2/plan.md` rev 3.3) at R = 5,600 per
cell, on run branch **`fix2/run`** of cleverly-tmle, pinned at **a11bcf62** (RUN_COMMIT). The
gates are coverage only (Eric, 2026-11-13 03:28Z).

Estimated cost: about 13 CPU-h for the main study and under 1 CPU-h for the held-out study. On a
4-core runner that is about 3.5 h of wall time [estimate, scaled from the pilot's 30 min for
800 replicates]. Both runs checkpoint and resume (`tests/canonical/declared_run.py`).

RUN_COMMIT = `a11bcf62`, the head of `fix2/run`. The design review of a11bcf62 reads "ready for
the main run".

## Steps

1. Clone `esbraun/cleverly-tmle` and check out `fix2/run`. Verify that `git rev-parse HEAD`
   equals RUN_COMMIT and equals `origin/fix2/run`. Stop and report if not. The declared-run
   guard needs a clean tree with HEAD equal to its upstream.
2. Set up the environment as `README.md` describes (uv, the `dev` extra). Then:
   `export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`
3. Smoke both studies. Each must exit 0:
   - `python -m tests.studies.band_t_reference_properties --smoke`
   - `python -m tests.studies.band_t_reference_held_out_properties --smoke`
4. Main declared run:
   `python -m tests.canonical.band_t_reference.regenerate --output /tmp/fix2-run-main --jobs $(nproc --all) 2>&1 | tee /tmp/fix2-run-main.log`
   If the container restarts, rerun the same command with a NEW empty `--output` (for example
   `/tmp/fix2-run-main-2`). It resumes from its checkpoints, and `run.log` records what it
   reused. Never pass `--fresh` or `--replicates`.
5. Held-out declared run, the same way:
   `python -m tests.canonical.band_t_reference_held_out.regenerate --output /tmp/fix2-run-held-out --jobs $(nproc --all) 2>&1 | tee /tmp/fix2-run-held-out.log`
6. Each run copies its artifacts, `manifest.json` and `run.log` into
   `tests/canonical/band_t_reference/` and `tests/canonical/band_t_reference_held_out/`. Commit
   everything each run wrote (`git status` must be clean afterwards, apart from nothing). Use one
   commit per study, on a new branch `fix2/run-results` made from `fix2/run`. Push with
   `git push -u origin fix2/run-results`. If push fails with "commit_refs", use the GitHub tool
   push_files. Open no PR.
7. Report to the Fix-2 thread:
   - the pushed commit;
   - each study's exit status and its last 30 log lines;
   - every property row whose verdict is not "pass", verbatim;
   - wall time and the scratch and checkpoint paths the driver printed.

A gated study whose verdict fails still publishes its run, and the driver then exits non-zero.
That is a result, not a runner error: commit and report it all the same.

## Keep alive

The container restarts when idle. While a run is going, poll in the foreground with sleep and
check, at intervals of 10 minutes or less, and tail the log each time.

## Do not

- Edit code, rerun after a verdict, or change any replicate count, seed or cell.
- Run the fast test suite.
