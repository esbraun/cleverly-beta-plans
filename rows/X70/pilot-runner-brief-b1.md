# X70 part (b1) pilot runner brief (hazard-time-varying)

This is a FEATURE study, not a fix row, so fix-row runs keep compute priority. Use a run-only
thread on Sonnet medium and report to the X70 thread
(cmsg_01SGEzGjUnRawkmyRzYxJfL96S1QKuLsCCn7Y8a98nXquC). Do not change any code.

## What

Run the 12 pilot labels of study `hazard-time-varying`
(`tests/studies/hazard_time_varying_pilot.py`). The design is reviewed in
`rows/X70/design-review-b1.md` and its re-review. The pilot uses its own seed streams, and no
declared cell reads them. It costs about 25 CPU-hours, so about 6 to 7 hours on 4 cores. Fits
take about 2 to 3 s at n = 2,000.

The pilot has no checkpoints and writes only when a label finishes. Each label's stream is
deterministic, so rerunning a label after a restart gives the same rows. A run replaces only its
own label's rows in `tests/canonical/hazard_time_varying/pilot.csv.gz`.

## Steps

1. Clone `esbraun/cleverly-tmle` and check out branch `claude/x70-part-b1` at commit
   **e72e6d8**. Stop and report if HEAD differs.
2. Set up the environment as `README.md` describes (uv, the `dev` extra). Then run:
   `export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`
3. Run a smoke test (about a minute). It must exit 0 and write rows with an empty `refusal`:
   `python -m tests.studies.hazard_time_varying_pilot --jobs $(nproc --all) --labels calibration_competing wrong_learner_continuation --draws 2 --output /tmp/htv-smoke.csv.gz`
4. Create branch `x70/hazard-time-varying-pilot` from e72e6d8. Run the labels one at a time, in
   this order. Each line gives the draws and approximate CPU-hours.
   - `calibration_one_cause` (8,000 draws, about 4.5 h)
   - `calibration_competing` (8,000, about 6.7 h)
   - `calibration_three_arm` (8,000, about 5 h)
   - `calibration_crossfit` (8,000, about 5.3 h)
   - `wrong_learner_one_cause` (800)
   - `wrong_learner_continuation` (800)
   - `wrong_learner_competing` (800)
   - `wrong_learner_three_arm` (800)
   - `fits_differ_one_cause` (200)
   - `fits_differ_competing` (200)
   - `fits_differ_mechanism_correct` (200)
   - `ic_gap` (28 fits, including n = 20,000 and 40,000)

   For each label:
   - `mkdir -p tests/canonical/hazard_time_varying/pilot-logs`
   - `python -m tests.studies.hazard_time_varying_pilot --jobs $(nproc --all) --labels <label> 2>&1 | tee tests/canonical/hazard_time_varying/pilot-logs/pilot-<label>.log`
   - Commit `tests/canonical/hazard_time_varying/pilot.csv.gz` plus the log, with the message
     `hazard-time-varying pilot: <label>`. Push with
     `git push -u origin x70/hazard-time-varying-pilot`. If the push fails with "commit_refs",
     use the GitHub tool push_files.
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
  or start the declared study. The row thread does all of that after reading the pilot. The
  design tests fail on purpose while a pilot group is only partly committed, so do not run them
  as a check.
- Run any other label, open a PR, or run the fast test suite.
