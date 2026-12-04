# Runner brief: X5 PR 2 IPSI owed pilots (seed root `ipsi-1`, second batch)

Run-only. Do not change code, thresholds, seeds, tests or artifacts, and do not rerun to change a
result. Report back to the X5 thread ("Continue X5 PR 2 incremental interventions").

## Where

- Repo: esbraun/cleverly-tmle, branch `x5-ipsi-1-pilot` at commit `9903ade2` (check it out; push
  results to the same branch).
- Raw lines to esbraun/cleverly-beta-plans branch `x5-ipsi-1-pilot-raw` under
  `rows/X5/pilots/ipsi-1/` (gzipped, `git add -f`). No PR.
- Cloud. About 2.5 CPU-h: the S calibration follow-up (12,000 truth fits, ~1.2 CPU-h) and three
  extended pilots (4,000 draws each, ~1.3 CPU-h).

## Setup

```
cd cleverly-tmle && git fetch origin x5-ipsi-1-pilot && git checkout 9903ade2
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
J=$(nproc --all)
```

Restore the first batch's calibration lines first, so stage 1 and 2 are summarised together:
`git -C <plans> show origin/x5-ipsi-1-pilot-raw:rows/X5/pilots/ipsi-1/cal-calibration-shard0of1.jsonl.gz | gunzip > /tmp/ipsi1/cal/calibration-shard0of1.jsonl`
(create `/tmp/ipsi1/cal` first).

## Commands (in order; each resumes from its raw directory if restarted)

```
python -m tests.studies.mediation_incremental_pilot calibration-followup --raw /tmp/ipsi1/cal --jobs $J --laws S
python -m tests.studies.mediation_incremental_pilot extended --raw /tmp/ipsi1/ext --jobs $J --cells S:q2,S:q1+h1,S:q1
python -m tests.studies.mediation_incremental_pilot summarize-calibration --raw /tmp/ipsi1/cal
```

Expected line counts when complete: `/tmp/ipsi1/cal` 20,000 in all (8,000 restored + 12,000);
`/tmp/ipsi1/ext` 12,000.

Do not run `replay` or `classify`; the X5 thread does.

## Keep the session alive and checkpoint

- Cloud machines restart when a session sits idle, which kills background jobs. Keep this session
  active for the whole run: run each command in the background and poll it in the foreground with
  sleep-and-check every few minutes (`wc -l /tmp/ipsi1/*/*.jsonl`). Never end the turn mid-run.
- After a restart, re-run the same command: completed lines are skipped.
- Every ~30 minutes, and at the end, push checkpoints to the plans branch as
  `rows/X5/pilots/ipsi-1/<dir>-<file>.jsonl.gz` (the follow-up file is
  `calibration-followup-shard0of1.jsonl`; do not overwrite the first batch's
  `cal-calibration-shard0of1.jsonl.gz`).

## Results

- Commit `tests/studies/mediation_incremental_pilot_calibration_extended.csv` (now with stage 2
  rows for S) to cleverly-tmle `x5-ipsi-1-pilot` and push.
- Push the final raw gz files to the plans branch.
- Report: line counts, wall and CPU time, any `"reason": "crash"` line (stop and report if one
  appears), counts of `cap` / `nonfinite` refusals in the extended lines, and both commit SHAs.
