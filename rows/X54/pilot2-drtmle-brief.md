# Runner brief: X54 (l) S-l1 `DRTMLE` pilot rerun (re-review finding 1)

Run-only. Do not change code, seeds, thresholds, tests or outputs; do not rerun to change a result.
Report back to the X54 row thread ("Continue X54 part (l)") when done or blocked.

**Why:** the re-review found that loosening `DRTMLE`'s propensity bounds to 0.001 on the V laws
inflated its standard errors. The code now keeps 0.01 and replaces a draw whose exact propensity
leaves the bounds for the `DRTMLE` fits only. The pilot and step-pilot keys where `DRTMLE` fits a
V law (share, three-arm and strata laws) were removed from `diag/l-pilot2` and `diag/l-steps` and
are rerun here. Code: cleverly-tmle `c8e486096` (branch `claude/project-thread-9wjk78`).

Two cloud runners:
- **Runner H**: the 84 pilot keys (`rows/X54/pilot2-drtmle-keys.csv`), about 17 CPU-h.
- **Runner I**: the 42 step-pilot keys (`rows/X54/pilot2-drtmle-step-keys.csv`), about 8 CPU-h.

## Setup (both)

```bash
git clone https://github.com/esbraun/cleverly-tmle && cd cleverly-tmle
git checkout c8e486096
uv sync --extra dev
git clone https://github.com/esbraun/cleverly-beta-plans ../plans
cd ../plans && git checkout -B claude/x54-l-drtmle-<H or I> origin/claude/project-thread-9k5z58 && cd ../cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=.
PLANS=$(cd .. && pwd)/plans
export PLANS
mkdir -p logs
```

## Runner H

```bash
ls $PLANS/rows/X54/diag/l-pilot2 | wc -l    # expect 609 before the run
seq 0 15 | xargs -P "$(nproc --all)" -I{} sh -c \
  '.venv/bin/python -m tests.studies.few_cluster_point_estimands --stream pilot \
     --replicates 400 --shard {} --shards 16 --keys "$PLANS/rows/X54/pilot2-drtmle-keys.csv" \
     --output "$PLANS/rows/X54/diag/l-pilot2" --scratch "$HOME/x54-drtmle-scratch" \
     > logs/drtmle-{}.log 2>&1'
```

Done when `diag/l-pilot2` holds 693 key directories, each with `done`. Commit **only** the 84
listed key directories (parquet is git-ignored in plans: `git add -f`).

## Runner I

```bash
ls $PLANS/rows/X54/diag/l-steps | wc -l    # expect 120 before the run
seq 0 15 | xargs -P "$(nproc --all)" -I{} sh -c \
  '.venv/bin/python -m tests.studies.few_cluster_point_estimands --steps \
     --replicates 400 --shard {} --shards 16 --keys "$PLANS/rows/X54/pilot2-drtmle-step-keys.csv" \
     --output "$PLANS/rows/X54/diag/l-steps" > logs/steps-{}.log 2>&1'
```

Done when `diag/l-steps` holds 162 key directories, each with `done`, `key.csv`,
`step-cells.csv` and `replacements.csv`. Commit only the 42 listed key directories.

## Both

Run each command in the background (`nohup ... &`) and keep the session active the whole time
with a foreground `sleep 240` and check loop; never end the turn mid-run. Cloud machines restart
when a session idles, killing background jobs. After a restart run the same command again:
finished keys hold a `done` file and are skipped. Push at least every 30 minutes and at the end:
`cd $PLANS && git add -f <your outputs> && git commit -m "X54 (l) drtmle rerun: runner <H|I>" && git push -u origin claude/x54-l-drtmle-<H|I>`.
No PR. If `git push` fails on `commit_refs`, push the files with the GitHub contents API.
Report the wall time, the summed `cpu_seconds` of your new `key.csv` files, the count with
`lost > 0`, and the total number of replacement rows (`property-replacements.csv` for H,
`replacements.csv` for I). Delete scratch at the end. No log may end in a traceback.
