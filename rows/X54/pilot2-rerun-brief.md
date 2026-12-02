# Runner brief: X54 (l) S-l1 pilot rerun of the ratio-bearing keys

Run-only. Do not change code, seeds, thresholds, tests or outputs; do not rerun to change a result.
Report back to the X54 row thread ("Continue X54 part (l)") when done or blocked.

**Why:** the pilot read `rr` and `or` on the wrong scale (fixed in cleverly-tmle `a9bfc9ca`). The
117 keys of the options `plain`, `three_arm`, `stratum_row` and `stratum_cluster` were removed from
the pilot directory; this run refits only them (every other key has a `done` file and is skipped).
About 14.5 CPU-h.

**Runners:** two cloud runners, A takes shards 0 to 7 and B takes shards 8 to 15, four at a time.

## Setup

```bash
git clone https://github.com/esbraun/cleverly-tmle && cd cleverly-tmle
git checkout a9bfc9ca   # branch claude/project-thread-9wjk78
uv sync --extra dev
git clone https://github.com/esbraun/cleverly-beta-plans ../plans
cd ../plans && git checkout -B claude/x54-l-pilot2-rerun-<A or B> origin/claude/project-thread-9k5z58 && cd ../cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=.
OUT=$(cd .. && pwd)/plans/rows/X54/diag/l-pilot2
SCRATCH=$HOME/x54-pilot2-scratch
export OUT SCRATCH
ls $OUT | wc -l    # expect 576 before the run
```

## Run (runner A: SHARDS="0 1 2 3 4 5 6 7"; runner B: SHARDS="8 9 10 11 12 13 14 15")

```bash
mkdir -p logs
for s in $SHARDS; do echo $s; done | xargs -P 4 -I{} sh -c \
  '.venv/bin/python -m tests.studies.few_cluster_point_estimands --stream pilot \
     --replicates 400 --shard {} --shards 16 --output "$OUT" --scratch "$SCRATCH" \
     > logs/shard-{}.log 2>&1'
```

Run it in the background (`nohup ... &`) and keep the session active the whole time with a
foreground `sleep 240` and check loop. Never end the turn mid-run.

## Checkpoints, push and done

- Re-running the same command resumes; finished keys hold a `done` file.
- Push at least hourly and at the end. **Parquet files are git-ignored in plans: always add them
  with `-f`**:
  `cd ../plans && git add -f rows/X54/diag/l-pilot2 && git commit -m "X54 (l) pilot2 rerun: runner <A|B>" && git push -u origin claude/x54-l-pilot2-rerun-<A|B>`.
  No PR.
- Done when every key of your shards has `done` (A and B together restore 693 directories), no
  log ends in a traceback, and `git ls-files rows/X54/diag/l-pilot2 | grep -c parquet` on your
  branch counts two parquet files per key directory. Report the wall time, the summed
  `cpu_seconds` of the new keys' `key.csv`, and the count with `lost > 0`. Then delete `$SCRATCH`.
