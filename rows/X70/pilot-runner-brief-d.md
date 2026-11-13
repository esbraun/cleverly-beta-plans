# X70 part (d) calibration pilot runner brief (hazard-msm)

FEATURE study (not a fix row): fix-row runs keep priority for compute. Run-only thread on Sonnet
medium. Report to the X70 thread (cmsg_01SGEzGjUnRawkmyRzYxJfL96S1QKuLsCCn7Y8a98nXquC). Change no
code.

## What

The calibration pilot of the `hazard-msm` study: 8,000 draws at n = 2,000 for each of three fit
labels, on the pilot's own seed streams (no declared cell reads them). The pilot fixes the
calibration and primary replicate counts by declared rules. The row thread computes those; the
runner only runs and commits the readings. Design review: `rows/X70/design-review-d.md`.

Estimated cost: about 3.7 CPU-h in all (timed on one core by the design reviewer), so about 1 to
1.5 hours of wall time on 4 cores. The pilot has no checkpoints. Run one label at a time and commit
after each, so a restart loses at most one label. A label's stream is deterministic, so a rerun of
that label gives the same rows, and a run replaces only its own label's rows in the file.

## Steps

1. Clone `esbraun/cleverly-tmle` and check out branch `claude/project-thread-tkiwcw` at commit
   **0e614cf**. Stop and report if HEAD differs.
2. Set up the environment as `README.md` describes (uv, the `dev` extra). Then:
   `export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`
3. Smoke run (about a minute). It must exit 0 and write 8 rows per coefficient:
   `python -m tests.studies.hazard_msm_pilot --jobs $(nproc --all) --labels calibration_survival_logit --draws 8 --output /tmp/hazard-msm-smoke.csv.gz`
4. Create branch `x70/hazard-msm-pilot` from 0e614cf. For each label, in this order:
   `calibration_survival_logit`, `calibration_survival_identity`, `calibration_competing_logit`:
   - `python -m tests.studies.hazard_msm_pilot --jobs $(nproc --all) --labels <label> 2>&1 | tee pilot-<label>.log`
   - It rewrites `tests/canonical/hazard_msm/pilot.csv.gz`, keeping the other labels' rows.
   - Commit that file plus the log under `tests/canonical/hazard_msm/pilot-logs/`, with the message
     `hazard-msm calibration pilot: <label>`, and push with
     `git push -u origin x70/hazard-msm-pilot`. If the push fails with "commit_refs", use the
     GitHub tool push_files.
   - If the container restarted mid-label, check out the branch tip and rerun only that label.
5. Report to the X70 thread:
   - the pushed commit;
   - for each label: the number of rows, the number with a non-empty `refusal` (and their classes),
     and per coefficient the coverage and the mean `std_error` over the SD of `estimate`
     (a pandas groupby over `label, estimand` is enough);
   - wall time per label;
   - any error, verbatim.

## Keep alive

The container restarts when idle. While a label runs, poll in the foreground with sleep and check,
at intervals of 10 minutes or less, and tail the log each time.

## Do not

- Edit code, compute replicate counts, change `PRIMARY_REPLICATES`, or start the declared study.
  The row thread does those after reading the pilot.
- Open a PR or run the fast test suite.
