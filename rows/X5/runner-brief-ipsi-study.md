# Runner brief: X5 PR 2 IPSI studies (`mediation-incremental`, `mediation-incremental-slow-g`)

Run-only. Do not change code, thresholds, seeds, tests or artifacts, and do not rerun to change a
result. Report back to the X5 thread ("Continue X5 PR 2 incremental interventions").

## Where

- Repo: esbraun/cleverly-tmle, branch `x5-ipsi-study` at commit `84741ebc63a1de1be062fc54eafdb983ccffd304` (check out the branch, so
  `HEAD` equals its upstream: the declared run refuses otherwise). Push results to the same branch.
- Checkpoint backups go to esbraun/cleverly-beta-plans, branch `x5-ipsi-study-raw`, under
  `rows/X5/runs/` (gzipped tarballs, `git add -f`). No PR on either repo.
- Cloud, `nproc --all` cores. Cost at the pilots' rate (about 0.35 to 0.5 CPU-s a n = 2000 fit):
  - main study: about 185,000 n = 2000 fit equivalents plus 4,000 fits at n = 8000 (about 1 CPU-s
    each), 19 to 27 CPU-h;
  - slow-g study: about 3 CPU-h.

## Setup

```
cd cleverly-tmle && git fetch origin x5-ipsi-study && git checkout x5-ipsi-study && git status
pip install -e ".[all]" pyarrow   # as the pilot runners needed
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
J=$(nproc --all)
mkdir -p /tmp/x5run/main /tmp/x5run/slowg
```

The tree must be clean (no stray files) and `HEAD` must equal `origin/x5-ipsi-study`.

## Commands (in order)

```
python -m tests.canonical.mediation_incremental_slow_g.regenerate --output /tmp/x5run/slowg --jobs $J
python -m tests.canonical.mediation_incremental.regenerate --output /tmp/x5run/main --jobs $J
```

The slow-g study runs first because it is short. Each declared run writes its artifacts, manifest
and `run.log` to its `--output`, then copies them into `tests/canonical/<study>/`. The slow-g
study is `reporting`: red rungs are expected (the n = 500 rung is predicted red) and do not stop
the run. The main study is `gated`: if a verdict fails, the driver still copies the run and then
exits with an error. That is a result, not a crash: commit it and report it. Do not rerun.

## Keep the session alive, resume and checkpoint

- Cloud machines restart when a session sits idle, which kills background jobs. Keep this session
  active for the whole run: start each command in the background (`nohup ... > /tmp/x5run/<name>.log 2>&1 &`)
  and poll it in the foreground with sleep-and-check every few minutes (`tail -3` of the log, and
  the checkpoint count below). Never end the turn mid-run.
- Checkpoints: each replicate is checkpointed under `~/.cache/cleverly/runs/<slug>/<key>/checkpoints`
  (the driver prints the path at start). After a restart, re-run the same command with a NEW
  empty `--output` (for example `/tmp/x5run/main2`): `run.log` records what it reused. Never pass
  `--fresh`.
- Every ~30 minutes, and at the end of each study, tar that study's
  `~/.cache/cleverly/runs/<slug>/` into `rows/X5/runs/<slug>-checkpoints.tar.gz` and push it to the
  plans branch `x5-ipsi-study-raw` (overwrite the previous tarball). If the container is replaced,
  restore the tarball into `~/.cache/cleverly/runs/` before re-running.

## Results

- After each study, commit everything the declared run wrote under
  `tests/canonical/mediation_incremental_slow_g/` or `tests/canonical/mediation_incremental/`
  (artifacts, `manifest.json`, `run.log`, any property-failure files), and push to `x5-ipsi-study`.
- Report:
  - both commit SHAs;
  - wall time and CPU time per study;
  - the driver's final lines (pass, or the failing verdicts it names);
  - the `--output` and checkpoint paths;
  - any crash traceback (stop and report if a run raises anything other than a failed verdict).
