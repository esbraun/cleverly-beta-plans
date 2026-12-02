# Runner brief: X5 PR 2 IPSI engine pilots (seed root `ipsi-1`)

Run-only. Do not change code, thresholds, seeds, tests or artifacts, and do not rerun to change a
result. Report back to the X5 thread ("Continue X5 PR 2 incremental interventions").

## Where

- Repo: esbraun/cleverly-tmle, branch `x5-ipsi-1-pilot` at commit `f6a91cc9` (check out that
  commit; push results to the same branch).
- Raw lines also go to esbraun/cleverly-beta-plans branch `x5-ipsi-1-pilot-raw`
  (`rows/X5/pilots/ipsi-1/`, gzipped, `git add -f`, since `*.gz` is ignored). No PR; the X5
  thread opens the plans PR.
- Cloud. About 7 CPU-h in all: engine pilot ~4.7, slow-g ~1.4, calibration ~0.8.

## Setup

```
cd cleverly-tmle && git fetch origin x5-ipsi-1-pilot && git checkout f6a91cc9
uv sync --extra dev   # or the repo's usual setup; use .venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
J=$(nproc --all)
```

## Commands (in order; each resumes from its raw directory if restarted)

```
python -m tests.studies.mediation_incremental_pilot calibration --raw /tmp/ipsi1/cal --jobs $J
python -m tests.studies.mediation_incremental_pilot run         --raw /tmp/ipsi1/pilot --jobs $J
python -m tests.studies.mediation_incremental_pilot gslow       --raw /tmp/ipsi1/gslow --jobs $J
python -m tests.studies.mediation_incremental_pilot summarize   --raw /tmp/ipsi1/pilot /tmp/ipsi1/gslow
python -m tests.studies.mediation_incremental_pilot summarize-calibration --raw /tmp/ipsi1/cal
```

Expected line counts when complete: cal 8,000; pilot 2,000; gslow 3,000.

Do not run `calibration-followup`, `extended`, `replay` or `classify`: the X5 thread decides
those from the summaries.

## Keep the session alive and checkpoint

- Cloud machines restart when a session sits idle, which kills background jobs. Keep this session
  active for the whole run: run each command in the background and poll it in the foreground
  with sleep-and-check every few minutes (`wc -l /tmp/ipsi1/*/*.jsonl`). Never end the turn
  mid-run.
- After a restart, re-run the same command: completed lines are skipped.
- Every ~30 minutes, and at the end, push checkpoints: copy each raw directory as
  `gzip -c <file>.jsonl > rows/X5/pilots/ipsi-1/<dir>-<file>.jsonl.gz` into the plans branch
  `x5-ipsi-1-pilot-raw`, commit and push.

## Results

- Commit to cleverly-tmle `x5-ipsi-1-pilot` the CSVs the summaries write in `tests/studies/`:
  `mediation_incremental_pilot.csv`, `_pilot_fits.csv`, `_pilot_calibration.csv`,
  `_pilot_calibration_extended.csv`, `_pilot_gslow.csv`. Push.
- Push the final raw gz files to the plans branch.
- Report: line counts, wall time and CPU time, any line with `"reason": "crash"` (stop and report
  if a crash appears: it is a bug), counts of `cap` / `nonfinite` refusals from
  `_pilot_fits.csv`, and the commit SHAs of both pushes.
