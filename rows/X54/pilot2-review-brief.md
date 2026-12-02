# Runner brief: X54 (l) S-l1 pilot fixes from the design review

Run-only. Do not change code, seeds, thresholds, tests or outputs; do not rerun to change a result.
Report back to the X54 row thread ("Continue X54 part (l)") when done or blocked.

**Why:** the S-l1 design review (`rows/X54/design-review-s-l1.md`) found two harness defects that
lost pilot draws (B1: a zero standard error on one estimate dropped the whole fit; B2: `DRTMLE`
refused draws whose declared propensity left [0.01, 0.99]), asked for clause-1 latent step pilots
(point 2) and a pipeline-level witness mutation (point 5). Code: cleverly-tmle `9b276411d`
(branch `claude/project-thread-9wjk78`).

Two cloud runners:
- **Runner E**: part 1, the 92 affected pilot keys (`rows/X54/pilot2-review-keys.csv`, removed
  from `diag/l-pilot2`), about 17 CPU-h.
- **Runner F**: part 2, the step laws (126 new keys; the 36 dose-step keys already in
  `diag/l-steps` are skipped), about 16 CPU-h; then part 3, the witness mutation (400 draws, two
  fits each), under 1 CPU-h.

## Setup (both)

```bash
git clone https://github.com/esbraun/cleverly-tmle && cd cleverly-tmle
git checkout 9b276411d
uv sync --extra dev
git clone https://github.com/esbraun/cleverly-beta-plans ../plans
cd ../plans && git checkout -B claude/x54-l-review-<E or F> origin/claude/project-thread-9k5z58 && cd ../cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=.
PLANS=$(cd .. && pwd)/plans
export PLANS
mkdir -p logs
```

## Part 1 (runner E)

```bash
ls $PLANS/rows/X54/diag/l-pilot2 | wc -l    # expect 601 before the run
seq 0 15 | xargs -P "$(nproc --all)" -I{} sh -c \
  '.venv/bin/python -m tests.studies.few_cluster_point_estimands --stream pilot \
     --replicates 400 --shard {} --shards 16 --keys "$PLANS/rows/X54/pilot2-review-keys.csv" \
     --output "$PLANS/rows/X54/diag/l-pilot2" --scratch "$HOME/x54-review-scratch" \
     > logs/review-{}.log 2>&1'
```

Done when `diag/l-pilot2` holds 693 key directories, each with `done`. Commit **only** the 92
listed key directories (parquet is git-ignored in plans: `git add -f`).

## Part 2, then part 3 (runner F)

```bash
seq 0 15 | xargs -P "$(nproc --all)" -I{} sh -c \
  '.venv/bin/python -m tests.studies.few_cluster_point_estimands --steps \
     --replicates 400 --shard {} --shards 16 --output "$PLANS/rows/X54/diag/l-steps" \
     > logs/steps-{}.log 2>&1'
# when every step key is done (162 directories in diag/l-steps):
.venv/bin/python -m tests.studies.few_cluster_point_estimands --witness-mutation \
  --output "$PLANS/rows/X54/diag/l-witness-mutation" > logs/mutation.log 2>&1
```

Done when `diag/l-steps` holds 162 key directories, each with `done`, `key.csv` and
`step-cells.csv`, and `diag/l-witness-mutation/witness-mutation.csv` has 800 rows.

## Both

Run each command in the background (`nohup ... &`) and keep the session active the whole time
with a foreground `sleep 240` and check loop; never end the turn mid-run. After a machine restart
run the same command again: finished keys hold a `done` file and are skipped. Push at least every
30 minutes and at the end:
`cd $PLANS && git add -f <your outputs> && git commit -m "X54 (l) review pilot: runner <E|F>" && git push -u origin claude/x54-l-review-<E|F>`. No PR.
Report the wall time, the summed `cpu_seconds` of your new `key.csv` files, and the count with
`lost > 0`. Delete scratch at the end. No log may end in a traceback.
