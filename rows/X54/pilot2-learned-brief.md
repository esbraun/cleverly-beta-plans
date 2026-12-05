# Runner brief: X54 (l) S-l1 pilot rerun of the learned-rule keys

Run-only. Do not change code, seeds, thresholds, tests or outputs; do not rerun to change a result.
Report back to the X54 row thread ("Continue X54 part (l)") when done or blocked.

**Why:** the learned-rule witness of design test 13 reads the learned rule's treated share on the
fit's rows, which the first pilot did not record (added in cleverly-tmle `87a754c3`). The 54
`learned_rule` keys were removed from the pilot directory; this run refits only them (every other
key has a `done` file and is skipped). About 6.3 CPU-h. Independent of the ratio-key rerun (runners
A and B), which writes other key directories.

**Runner:** one cloud runner (C), all 16 shards.

## Setup

```bash
git clone https://github.com/esbraun/cleverly-tmle && cd cleverly-tmle
git checkout 87a754c3   # branch claude/project-thread-9wjk78
uv sync --extra dev
git clone https://github.com/esbraun/cleverly-beta-plans ../plans
cd ../plans && git checkout -B claude/x54-l-pilot2-learned-C origin/claude/project-thread-9k5z58 && cd ../cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=.
OUT=$(cd .. && pwd)/plans/rows/X54/diag/l-pilot2
SCRATCH=$HOME/x54-pilot2-scratch
export OUT SCRATCH
ls $OUT | wc -l    # expect 522 before the run
```

## Run

```bash
mkdir -p logs
seq 0 15 | xargs -P "$(nproc --all)" -I{} sh -c \
  '.venv/bin/python -m tests.studies.few_cluster_point_estimands --stream pilot \
     --replicates 400 --shard {} --shards 16 --output "$OUT" --scratch "$SCRATCH" \
     > logs/shard-{}.log 2>&1'
```

Run it in the background (`nohup ... &`) and keep the session active the whole time with a
foreground `sleep 240` and check loop. Never end the turn mid-run. If the machine restarts, run the
same command again: it resumes.

## Checkpoints, push and done

- Re-running the same command resumes; finished keys hold a `done` file.
- Push at least every 30 minutes and at the end. **Parquet files are git-ignored in plans: always
  add them with `-f`**:
  `cd ../plans && git add -f rows/X54/diag/l-pilot2 && git commit -m "X54 (l) pilot2 learned-rule rerun: runner C" && git push -u origin claude/x54-l-pilot2-learned-C`.
  No PR.
- Done when the directory holds 576 key directories, each with `done`, no log ends in a
  traceback, and every `*__learned_rule__*/pilot-draws.parquet` has a `treated_share` column
  (`.venv/bin/python -c "import pandas as pd,glob; print(all('treated_share' in pd.read_parquet(f).columns for f in glob.glob('$OUT/*__learned_rule__*/pilot-draws.parquet')))"`
  prints `True`). Report the wall time, the summed `cpu_seconds` of the 54 keys' `key.csv`, and
  the count with `lost > 0`. Then delete `$SCRATCH`.
