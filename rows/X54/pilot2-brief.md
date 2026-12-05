# Runner brief: X54 (l) S-l1 pilot (`few-cluster-point-estimands`, stream `pilot`)

Run-only. Do not change code, seeds, thresholds, tests or outputs; do not rerun to change a result.
Report back to the X54 row thread ("Continue X54 part (l)") when done or blocked.

**What:** the S-l1 pilot of plan 5.0 and 5.7: every draw key of the study at 400 draws on the
`pilot` stream, 16 shards packed by cost (about 3.3 CPU-h each, about 53 CPU-h in all). Each
shard fits whole keys and runs the registered summary on them.

**Runners:** two cloud runners, A takes shards 0 to 7 and B takes shards 8 to 15. Each runs four
shards at a time (one process each), so two waves of about 3.5 h. Use `nproc --all`; if it reports
fewer than 4, run that many at a time.

## Setup

```bash
git clone https://github.com/esbraun/cleverly-tmle && cd cleverly-tmle
git checkout ac51f076   # branch claude/project-thread-9wjk78 (57f774ee plus the unreported-estimate fix)
uv sync --extra dev
git clone https://github.com/esbraun/cleverly-beta-plans ../plans
cd ../plans && git checkout -B claude/x54-l-pilot2-<A or B> origin/main && cd ../cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=.
OUT=$(cd .. && pwd)/plans/rows/X54/diag/l-pilot2
SCRATCH=$HOME/x54-pilot2-scratch   # per-draw rows; never committed
export OUT SCRATCH
```

## Run (runner A: SHARDS="0 1 2 3 4 5 6 7"; runner B: SHARDS="8 9 10 11 12 13 14 15")

```bash
mkdir -p logs
for s in $SHARDS; do echo $s; done | xargs -P 4 -I{} sh -c \
  '.venv/bin/python -m tests.studies.few_cluster_point_estimands --stream pilot \
     --replicates 400 --shard {} --shards 16 --output "$OUT" --scratch "$SCRATCH" \
     > logs/shard-{}.log 2>&1'
```

Run it in the background (`nohup ... &`) and keep the session active the whole time: foreground
`sleep 240` and check loop (never end the turn mid-run). Cloud machines restart when a session
idles, killing background jobs.

## Checkpoints and resume

- A finished key is a directory `$OUT/<law>__<option>__j<J>/` holding a `done` file. A shard
  skips finished keys, and a key whose scratch rows exist is summarized without refitting.
  After any restart, re-run the same command: it resumes.
- Push finished keys at least hourly and at the end:
  `cd ../plans && git add rows/X54/diag/l-pilot2 && git commit -m "X54 (l) pilot2: runner <A|B> checkpoint" && git push -u origin claude/x54-l-pilot2-<A|B>`.
  Do not open a PR; the row thread merges both branches through its plans PR.

## Done when

- Every key of the runner's shards has a `done` file. Expected key directories: A plus B = 693.
  Check with `ls $OUT | wc -l` on each branch, and confirm that no shard log ends in a
  traceback.
- Report: total wall time, the sum of `cpu_seconds` over all `key.csv` files, the count of keys
  with `lost > 0`, the size of `$OUT` (`du -sh`), and the peak RSS of one process if you
  measured it. Then delete `$SCRATCH`.

## If something fails

- A traceback in a shard log: re-run that shard once (it resumes). If it fails again, push what
  is done and report the traceback; do not edit code.
- A full disk: delete `$SCRATCH` entries only for keys that have a `done` file, then resume.
