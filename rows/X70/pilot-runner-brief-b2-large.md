# X70 part (b2) pilot runner brief: the n = 8,000 untargeted label (hazard-time-varying-multinode)

This is a FEATURE study, not a fix row, so fix-row runs keep compute priority. Run it on the local
study queue (16 cores) and report to the X70 thread
(cmsg_01SGEzGjUnRawkmyRzYxJfL96S1QKuLsCCn7Y8a98nXquC). Do not change any code.

## What

Run one pilot label of the study `hazard-time-varying-multinode`,
`untargeted_outcome_correct_n8000` (`tests/studies/hazard_time_varying_multinode_pilot.py`). Plan
X70 rev 3.8 added it after the first eight labels were committed: 800 draws at n = 8,000 of the
untargeted backward pass of `outcome_correct`. It uses its own seed stream, and no declared cell
reads it. One draw takes about 0.4 core-seconds, so the label costs about 0.1 CPU-hours, a minute or
two on 16 cores.

The pilot has no checkpoints. It writes only when the label finishes, and the stream is
deterministic, so a rerun after a restart gives the same rows. A run replaces only this label's rows
in `tests/canonical/hazard_time_varying_multinode/pilot.csv.gz` and keeps the eight committed
labels.

## Steps

1. Fetch `esbraun/cleverly-tmle` and check out branch `claude/x70-part-b2` at commit
   **9846ee9b**. If HEAD differs, stop and report.
2. Use the `dev` environment as `README.md` describes, then:
   `export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`
3. Smoke test, under a minute. It must exit 0 and write rows whose `refusal` is empty and whose
   `n` is 8000:
   `python -m tests.studies.hazard_time_varying_multinode_pilot --jobs $(nproc --all) --labels untargeted_outcome_correct_n8000 --draws 2 --output /tmp/htvm-large-smoke.csv.gz`
4. Move the pilot branch onto the new head. `x70/hazard-time-varying-multinode-pilot` is at
   c4203c79, an ancestor of 9846ee9b, and 9846ee9b carries the same `pilot.csv.gz`, so a
   fast-forward keeps the committed pilot identical to the one the design test reads:
   - `git checkout -B x70/hazard-time-varying-multinode-pilot origin/x70/hazard-time-varying-multinode-pilot`
   - check that HEAD is c4203c79; if not, stop and report
   - `git merge --ff-only 9846ee9b` (it must fast-forward; if it refuses, stop and report)
5. Run the label:
   - `python -m tests.studies.hazard_time_varying_multinode_pilot --jobs $(nproc --all) --labels untargeted_outcome_correct_n8000 2>&1 | tee tests/canonical/hazard_time_varying_multinode/pilot-logs/pilot-untargeted_outcome_correct_n8000.log`
   - Commit `tests/canonical/hazard_time_varying_multinode/pilot.csv.gz` and the log with the
     message `hazard-time-varying-multinode pilot: untargeted_outcome_correct_n8000`, then push
     with `git push origin x70/hazard-time-varying-multinode-pilot`.
6. Report to the X70 thread:
   - the pushed commit;
   - the label's number of rows (expect 16,800), rows with `held` 1, rows with a non-empty
     `refusal` (with their classes), rows with `converged` 0, rows with `unexpected_warnings`
     above 0, and the wall time;
   - that the eight earlier labels' rows are unchanged (row counts per label as before: 184,000,
     168,000, 4 × 16,800, 4,400 and 56);
   - any error, verbatim.

## Do not

- Edit code, compute replicate counts, change any constant, read the results against any rule,
  or start the declared study. The row thread does all of that after reading the pilot.
- Run any other label, open a PR, or run the fast test suite.
