# Runner brief: X54 (l) S-l1 pilot rerun of the learned-rule keys (fold-weighted truth)

Run-only. Do not change code, seeds, thresholds, tests or outputs; do not rerun to change a result.
Report back to the X54 row thread ("Continue X54 part (l)") when done or blocked.

**Why:** the design review (m2) found the stacked learned-rule truth averaged fold values
unweighted, while the package's stacked target weights each fold by its share of the weight
mass. Fixed in cleverly-tmle `88e6b5c00` (branch `claude/project-thread-9wjk78`). The 54
`learned_rule` keys (`rows/X54/pilot2-learned-keys.csv`) were removed from `diag/l-pilot2`; this
run refits **only them** (the `--keys` file restricts the shards to those keys). About 8.6
CPU-h. Independent of runners E and F, which write other directories.

**Runner:** one cloud runner (G).

## Setup

```bash
git clone https://github.com/esbraun/cleverly-tmle && cd cleverly-tmle
git checkout 88e6b5c00
uv sync --extra dev
git clone https://github.com/esbraun/cleverly-beta-plans ../plans
cd ../plans && git checkout -B claude/x54-l-learned-G origin/claude/project-thread-9k5z58 && cd ../cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=.
PLANS=$(cd .. && pwd)/plans
export PLANS
mkdir -p logs
```

## Run

```bash
seq 0 15 | xargs -P "$(nproc --all)" -I{} sh -c \
  '.venv/bin/python -m tests.studies.few_cluster_point_estimands --stream pilot \
     --replicates 400 --shard {} --shards 16 --keys "$PLANS/rows/X54/pilot2-learned-keys.csv" \
     --output "$PLANS/rows/X54/diag/l-pilot2" --scratch "$HOME/x54-learned-scratch" \
     > logs/learned-{}.log 2>&1'
```

Run it in the background (`nohup ... &`) and keep the session active the whole time with a
foreground `sleep 240` and check loop; never end the turn mid-run. After a restart run the same
command again: it resumes.

## Push and done

Commit **only** the 54 `*__learned_rule__*` key directories (parquet is git-ignored in plans:
`git add -f rows/X54/diag/l-pilot2/*__learned_rule__*`), at least every 30 minutes and at the end:
`git commit -m "X54 (l) learned-rule pilot rerun: runner G" && git push -u origin claude/x54-l-learned-G`.
No PR. Done when all 54 hold `done` and no log ends in a traceback. Report the wall time, the
summed `cpu_seconds` of the 54 `key.csv` files, and the count with `lost > 0`. Delete scratch.
