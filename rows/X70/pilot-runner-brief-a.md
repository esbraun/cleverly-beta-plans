# X70 part (a) pilot runner brief (hazard-multinode)

This is a FEATURE study, not a fix row, so fix-row runs keep compute priority. Use a run-only
thread on Sonnet medium and report to the X70 thread
(cmsg_01SGEzGjUnRawkmyRzYxJfL96S1QKuLsCCn7Y8a98nXquC). Do not change any code.

## What

Run the 11 pilot labels of study `hazard-multinode` (`tests/studies/hazard_multinode_pilot.py`),
following `rows/X70/design-review-a.md` and its re-review. The pilot uses its own seed streams,
and no declared cell reads them. It costs about 12 CPU-hours, so about 3 to 4 hours on 4 cores.

The pilot has no checkpoints and writes only when a label finishes. Each label's stream is
deterministic, so rerunning a label after a restart gives the same rows. A run replaces only its
own label's rows in `tests/canonical/hazard_multinode/pilot.csv.gz`.

## Steps

1. Clone `esbraun/cleverly-tmle` and check out branch `claude/x70-part-a` at commit **fcc2751** (it changes only a design test after 8b05c2e, so the pilot rows are the same).
   Stop and report if HEAD differs.
2. Set up the environment as `README.md` describes (uv, the `dev` extra). Then run:
   `export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`
3. Run a smoke test (about a minute). It must exit 0 and write rows with an empty `refusal`:
   `python -m tests.studies.hazard_multinode_pilot --jobs $(nproc --all) --labels calibration_four wrong_learner_node --draws 2 --output /tmp/hazard-multinode-smoke.csv.gz`
4. Create branch `x70/hazard-multinode-pilot` from fcc2751. Run the labels one at a time, in
   this order. Each line gives the draws and approximate CPU-hours.
   - `calibration_base` (8,000 draws, about 3.3 h)
   - `calibration_four` (8,000 draws, about 4.5 h)
   - `calibration_msm` (8,000 draws, about 2 h)
   - `wrong_learner_base` (800)
   - `wrong_learner_four` (800)
   - `wrong_learner_msm` (800)
   - `wrong_learner_node` (800)
   - `both_wrong_base` (20)
   - `fits_differ_base` (200)
   - `fits_differ_four` (200)
   - `fits_differ_mechanism_correct` (200)

   For each label:
   - `mkdir -p tests/canonical/hazard_multinode/pilot-logs`
   - `python -m tests.studies.hazard_multinode_pilot --jobs $(nproc --all) --labels <label> 2>&1 | tee tests/canonical/hazard_multinode/pilot-logs/pilot-<label>.log`
   - Commit `tests/canonical/hazard_multinode/pilot.csv.gz` plus the log, with the message
     `hazard-multinode pilot: <label>`. Push with
     `git push -u origin x70/hazard-multinode-pilot`. If the push fails with "commit_refs", use
     the GitHub tool push_files.
   - If the container restarted mid-label, check out the branch tip and rerun only that label.
5. Report to the X70 thread:
   - the pushed commit;
   - for each label: rows, rows with `held` 1, rows with a non-empty `refusal` (and their
     classes), rows with `converged` 0, and wall time;
   - any error, verbatim.

## Keep alive

The container restarts when idle. While a label runs, poll in the foreground with sleep and
check, at intervals of 10 minutes or less, and tail the log each time.

## Do not

- Edit code, compute replicate counts, change any constant, read the results against any rule,
  or start the declared study. The row thread does all of that after reading the pilot. Some
  design tests stay silent until all three calibration labels are committed, so do not run
  them as a check.
- Run any other label, open a PR, or run the fast test suite.
