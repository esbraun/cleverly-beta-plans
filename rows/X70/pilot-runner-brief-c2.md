# X70 part (c) pilot extension runner brief (hazard-mtp, wrong learner)

FEATURE study (not a fix row): fix-row runs keep priority for compute. Run-only thread on Sonnet
medium. Report to the X70 thread (cmsg_01SGEzGjUnRawkmyRzYxJfL96S1QKuLsCCn7Y8a98nXquC). Change no
code.

## What

Plan X70 rev 2.7 (design re-review 2 in `rows/X70/design-review-c.md`): rerun the five
wrong-learner pilot labels at 800 draws each, and run the new label
`wrong_learner_gaussian_density_n8000` (400 draws at n = 8,000). The pilot's own seed streams;
no declared cell reads them. About 3 CPU-hours, so about 1 hour on 4 cores. Fits take about 2 s
at n = 2,000 and about 8 s at n = 8,000. The pilot has no checkpoints and writes when a label
finishes; a label's stream is deterministic, so a rerun of a label after a restart gives the same
rows. A run replaces only its own label's rows.

## Steps

1. Clone `esbraun/cleverly-tmle` and check out branch `claude/x70-part-c` at commit **5e8e33f**.
   Stop and report if HEAD differs.
2. Set up the environment as `README.md` describes (uv, the `dev` extra). Then:
   `export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`
3. Smoke run (about a minute). It must exit 0 and write rows with an empty `refusal`:
   `python -m tests.studies.hazard_mtp_pilot --jobs $(nproc --all) --labels wrong_learner_levels wrong_learner_gaussian_density_n8000 --draws 2 --output /tmp/hazard-mtp-smoke.csv.gz`
4. Create branch `x70/hazard-mtp-pilot-2` from 5e8e33f. Run each label in this order:
   `wrong_learner_vector`, `wrong_learner_levels`, `wrong_learner_gaussian_density`,
   `wrong_learner_gaussian_classifier`, `wrong_learner_gaussian_crossfit`,
   `wrong_learner_gaussian_density_n8000`.
   For each label:
   - `python -m tests.studies.hazard_mtp_pilot --jobs $(nproc --all) --labels <label> 2>&1 | tee tests/canonical/hazard_mtp/pilot-logs/pilot-<label>.log`
   - It rewrites `tests/canonical/hazard_mtp/pilot.csv.gz`, keeping the other labels' rows.
   - Commit that file plus the log, with the message `hazard-mtp pilot: <label> (rev 2.7)`, and
     push with `git push -u origin x70/hazard-mtp-pilot-2`. If the push fails with
     "commit_refs", use the GitHub tool push_files.
   - If the container restarted mid-label, check out the branch tip and rerun only that label.
5. Report to the X70 thread:
   - the pushed commit;
   - for each label: rows, rows with a non-empty `refusal` (and their classes), rows with
     `converged` 0, and wall time;
   - any error, verbatim.

## Keep alive

The container restarts when idle. While a label runs, poll in the foreground with sleep and check,
at intervals of 10 minutes or less, and tail the log each time.

## Do not

- Edit code, compute replicate counts, change any constant, read the biases against any rule, or
  start the declared study. The row thread does those after reading the pilot.
- Run any other pilot label, open a PR, or run the fast test suite.
