# Fix-2 pilot runner brief (band-t-reference and band-t-reference-held-out)

PRIORITY: fix study. Run-only thread. Report to the Fix-2 thread
(cmsg_01SGEzGjUnRawkmyRzYxJfL9U7s9FBHmjdbd7DZtZZUUvu). Change no code.

## What

The two declared salted pilots of the Fix-2 plan (`rows/Fix-2/plan.md`, rev 3.1 and rev 3.2,
section 5.1): 800 replicates per positive cell on each study's salted pilot stream. The pilots
fix R and the control-clause thresholds by declared formulas. The row thread computes those; the
runner only runs and commits the readings.

Estimated cost: about 3 to 4 CPU-h for both [estimate]. The pilots have no checkpoints. If the
container restarts mid-pilot, rerun that pilot from the start. Its stream is deterministic, so a
rerun gives the same readings.

## Steps

1. Clone `esbraun/cleverly-tmle` and check out branch `claude/project-thread-obrtl5` at commit
   **2ae81881**. Stop and report if HEAD differs.
2. Set up the environment as `README.md` describes (uv, the `dev` extra). Then:
   `export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`
3. Smoke both studies (a minute or two each). Both must exit 0:
   - `python -m tests.studies.band_t_reference_properties --smoke`
   - `python -m tests.studies.band_t_reference_held_out_properties --smoke`
4. Main pilot:
   `python -m tests.studies.band_t_reference_properties --pilot --jobs $(nproc --all) 2>&1 | tee pilot-main.log`
   It writes `tests/studies/band_t_reference_pilot.csv`.
5. Held-out pilot:
   `python -m tests.studies.band_t_reference_held_out_properties --pilot --jobs $(nproc --all) 2>&1 | tee pilot-held-out.log`
   It writes `tests/studies/band_t_reference_held_out_pilot.csv`.
6. Create branch `fix2/pilot` from 2ae81881 and commit the two CSVs, plus the two logs under
   `tests/studies/band_t_reference_pilot_logs/`. Push with `git push -u origin fix2/pilot`. If
   push fails with "commit_refs", use the GitHub tool push_files. Open no PR.
7. Report to the Fix-2 thread:
   - the pushed commit;
   - each cell's pilot row (coverage, gain, gain SD, median lowest df, constant-cell share);
   - wall time;
   - any error, verbatim.

## Keep alive

The container restarts when idle. While a pilot runs, poll in the foreground with sleep and
check, at intervals of 10 minutes or less, and tail the log each time.

## Do not

- Edit code, compute R, commit `DECLARED_REPLICATES`, or start the main run. The row thread does
  those after reading the pilot.
- Run the fast test suite.
