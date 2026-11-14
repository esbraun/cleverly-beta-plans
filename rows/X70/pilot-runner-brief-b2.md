# X70 part (b2) pilot runner brief (hazard-time-varying-multinode)

This is a FEATURE study, not a fix row, so fix-row runs keep compute priority. Run it on the local
study queue (16 cores) and report to the X70 thread
(cmsg_01SGEzGjUnRawkmyRzYxJfL96S1QKuLsCCn7Y8a98nXquC). Do not change any code.

## What

Run the 8 pilot labels of the study `hazard-time-varying-multinode`
(`tests/studies/hazard_time_varying_multinode_pilot.py`). The implementation review and its
re-check are in `rows/X70/impl-review-b2.md`, and the design is plan X70 rev 3.7. The pilot uses
its own seed streams, and no declared cell reads them. It costs roughly 10 to 14 CPU-hours, which
is about an hour on 16 cores. A fit takes about 1 to 2.5 s at n = 2,000, and the `ic_gap` label
includes one fit per fit label at n = 40,000.

The pilot has no checkpoints. It writes only when a label finishes. Each label's stream is
deterministic, so rerunning a label after a restart gives the same rows. A run replaces only its
own label's rows in `tests/canonical/hazard_time_varying_multinode/pilot.csv.gz`.

## Steps

1. Fetch `esbraun/cleverly-tmle` and check out branch `claude/x70-part-b2` at commit
   **9af5076a**. If HEAD differs, stop and report.
2. Use the `dev` environment as `README.md` describes, then:
   `export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`
3. Smoke test, about a minute. It must exit 0 and write rows whose `refusal` is empty:
   `python -m tests.studies.hazard_time_varying_multinode_pilot --jobs $(nproc --all) --labels calibration_crossfit wrong_learner_continuation_wrong --draws 2 --output /tmp/htvm-smoke.csv.gz`
4. Create the branch `x70/hazard-time-varying-multinode-pilot` from 9af5076a. Run the labels one
   at a time, in this order:
   - `calibration_multinode` (8,000 draws)
   - `calibration_crossfit` (8,000)
   - `wrong_learner_outcome_correct` (800)
   - `wrong_learner_mechanism_correct` (800)
   - `wrong_learner_continuation_wrong` (800)
   - `wrong_learner_both_wrong` (800)
   - `fits_differ_multinode` (200)
   - `ic_gap`

   For each label:
   - `mkdir -p tests/canonical/hazard_time_varying_multinode/pilot-logs`
   - `python -m tests.studies.hazard_time_varying_multinode_pilot --jobs $(nproc --all) --labels <label> 2>&1 | tee tests/canonical/hazard_time_varying_multinode/pilot-logs/pilot-<label>.log`
   - Commit `tests/canonical/hazard_time_varying_multinode/pilot.csv.gz` and the log with the
     message `hazard-time-varying-multinode pilot: <label>`, then push with
     `git push -u origin x70/hazard-time-varying-multinode-pilot`.
5. Report to the X70 thread:
   - the pushed commit;
   - for each label: the number of rows, rows with `held` 1, rows with a non-empty `refusal`
     (with their classes), rows with `converged` 0, and the wall time;
   - any error, verbatim.

## Do not

- Edit code, compute replicate counts, change any constant, read the results against any rule,
  or start the declared study. The row thread does all of that after reading the pilot. The
  design tests fail on purpose while a pilot group is only partly committed, so do not run them
  as a check.
- Run any other label, open a PR, or run the fast test suite.
