# X70 part (c) pilot runner brief (hazard-mtp)

FEATURE study (not a fix row): fix-row runs keep priority for compute. Run-only thread on Sonnet
medium. Report to the X70 thread (cmsg_01SGEzGjUnRawkmyRzYxJfL96S1QKuLsCCn7Y8a98nXquC). Change no
code.

## What

The pilots of the `hazard-mtp` study, on the pilot's own seed streams (no declared cell reads
them): five calibration pilots of 8,000 draws at n = 2,000 and eight small labels of 200 draws.
The pilots fix the calibration and primary replicate counts by declared rules; the row thread
computes those. Design review and re-review: `rows/X70/design-review-c.md` ("run the pilots").
`ic_gap` is already committed: do not run it.

Estimated cost: about 16 CPU-h in all, so about 4 to 5 hours of wall time on 4 cores
[estimate from the reviewer's per-fit timings]. The pilot has no checkpoints. Run one label at a
time and commit after each, so a restart loses at most one label. A label's stream is
deterministic, so a rerun of that label gives the same rows, and a run replaces only its own
label's rows in the file.

## Steps

1. Clone `esbraun/cleverly-tmle` and check out branch `claude/x70-part-c` at commit **953fe59**.
   Stop and report if HEAD differs.
2. Set up the environment as `README.md` describes (uv, the `dev` extra). Then:
   `export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`
3. Smoke run (about a minute). It must exit 0 and write rows with an empty `refusal`:
   `python -m tests.studies.hazard_mtp_pilot --jobs $(nproc --all) --labels calibration_levels --draws 4 --output /tmp/hazard-mtp-smoke.csv.gz`
4. Create branch `x70/hazard-mtp-pilot` from 953fe59. Run each label in this order, small labels
   first:
   `wrong_learner_levels`, `wrong_learner_gaussian_density`, `wrong_learner_gaussian_classifier`,
   `wrong_learner_gaussian_crossfit`, `wrong_learner_vector`, `fits_differ_levels`,
   `fits_differ_gaussian_density`, `fits_differ_mechanism_correct`, `calibration_vector`,
   `calibration_gaussian_classifier`, `calibration_gaussian_crossfit`, `calibration_levels`,
   `calibration_gaussian_density`.
   For each label:
   - `python -m tests.studies.hazard_mtp_pilot --jobs $(nproc --all) --labels <label> 2>&1 | tee pilot-<label>.log`
   - It rewrites `tests/canonical/hazard_mtp/pilot.csv.gz`, keeping the other labels' rows.
   - Commit that file plus the log under `tests/canonical/hazard_mtp/pilot-logs/`, with the
     message `hazard-mtp pilot: <label>`, and push with `git push -u origin x70/hazard-mtp-pilot`.
     If the push fails with "commit_refs", use the GitHub tool push_files. You may batch the
     eight small labels into one commit.
   - If the container restarted mid-label, check out the branch tip and rerun only that label.
5. Report to the X70 thread:
   - the pushed commit;
   - for each label: the number of rows, the number with a non-empty `refusal` (and their classes),
     the number with `converged` false, and for the calibration labels per estimand the coverage
     and the mean `std_error` over the SD of `estimate` (a pandas groupby over `label, estimand`);
   - wall time per label;
   - any error, verbatim.

## Keep alive

The container restarts when idle. While a label runs, poll in the foreground with sleep and check,
at intervals of 10 minutes or less, and tail the log each time.

## Do not

- Edit code, compute replicate counts, change any constant, or start the declared study. The row
  thread does those after reading the pilot.
- Run `ic_gap`, open a PR, or run the fast test suite.
