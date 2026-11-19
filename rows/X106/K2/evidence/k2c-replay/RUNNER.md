# Runner brief: X106 K2c-2 margin pass and replay

Run-only. Do not edit code or harness files. Owner: the "Speed up C-TMLE candidate search" thread.

## Setup

1. cleverly-tmle at branch `claude/project-thread-dowgzn`, commit `69d4eff` (later commits on that
   branch are fine only if `src/cleverly/learners/` and `src/cleverly/estimators/ctmle.py` are
   unchanged since `69d4eff`; record the HEAD you ran).
2. `uv sync --locked --extra all --extra dev --extra glmstar` (glmstar 0.7.1 or later).
3. cleverly-beta-plans at branch `claude/project-thread-dowgzn`, commit `55ac7470` or later, for
   `rows/X106/K2/evidence/k2c-replay/`.
4. `export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
   NUMEXPR_NUM_THREADS=1 PYTHONPATH=.` and run every command from the cleverly-tmle root.
5. `OUT=<scratch>/k2c-replay-out; mkdir -p $OUT; cp <plans>/rows/X106/K2/evidence/k2c-replay/pilot/{project.json,tolerances.json} $OUT/`

## Runs (each resumes from its .jsonl if restarted)

```bash
H=<plans>/rows/X106/K2/evidence/k2c-replay
python $H/replay.py margins --jobs $(nproc --all) --out $OUT   # about 34 CPU-hours
git -C <plans> pull --ff-only; cp $H/pilot/tolerances.json $OUT/   # review fixes; delta now includes the fixtures
python $H/selftest.py           # must print "judge controls: ok" and "fallback: ok"
python $H/judge.py near-ties $OUT
python $H/replay.py replay --jobs $(nproc --all) --out $OUT    # about 0.5 to 1 CPU-hour
python $H/judge.py replay $OUT
```

Foreground polling, no sleeps longer than a few minutes between checks. If `margins` fails on a
key, the error is recorded in the line and the run continues; report the count of lines with a
non-null `error`.

## Deliver

Commit `margins.jsonl` (gzip it if over 50 MB: `margins.jsonl.gz`), `margins-environment.json`,
`near-ties.json`, `replay.jsonl`, `replay-environment.json` and `replay-verdict.json` under
`rows/X106/K2/evidence/k2c-replay/run/` on a new plans branch, push it, and report: the branch and
commit, the HEADs used, `nproc --all`, wall time per stage, the `near-ties.json` header, and the
`replay-verdict.json` outcome tally. Do not open a PR.
