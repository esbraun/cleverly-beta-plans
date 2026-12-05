# Runner brief: X54 (l) S-l1 dose-law latent steps (clause-1 licensing pilot)

Run-only. Do not change code, seeds, thresholds, tests or outputs; do not rerun to change a result.
Report back to the X54 row thread ("Continue X54 part (l)") when done or blocked.

**Why:** plan 5.0 and 5.1: the `shift_contrast` kind has no law whose pilot paired ratio licenses
clause 1, so the dose laws' latent rises by the declared step (|c| and m_d up by 2, twice) and
that kind's pilot repeats. This run fits both steps at once (36 keys: two step levels, two dose
laws, every ladder count; estimated-mechanism in-sample, stacked and fold-evaluated fits) on the
`pilot` stream, 400 draws per cell. About 0.7 CPU-h. Independent of runners A, B and C.

## Setup

```bash
git clone https://github.com/esbraun/cleverly-tmle && cd cleverly-tmle
git checkout 02bd70a8   # branch claude/project-thread-9wjk78
uv sync --extra dev
git clone https://github.com/esbraun/cleverly-beta-plans ../plans
cd ../plans && git checkout -B claude/x54-l-pilot2-dose-steps origin/claude/project-thread-9k5z58 && cd ../cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=.
OUT=$(cd .. && pwd)/plans/rows/X54/diag/l-dose-steps
export OUT
```

## Run

```bash
mkdir -p logs "$OUT"
seq 0 7 | xargs -P "$(nproc --all)" -I{} sh -c \
  '.venv/bin/python -m tests.studies.few_cluster_point_estimands --dose-steps \
     --replicates 400 --shard {} --shards 8 --output "$OUT" > logs/steps-{}.log 2>&1'
```

Run it in the background (`nohup ... &`) and keep the session active with a foreground
`sleep 120` and check loop; never end the turn mid-run. If the machine restarts, run the same
command again: finished keys hold a `done` file and are skipped.

## Push and done

- Push at the end (and every 30 minutes if it runs longer):
  `cd ../plans && git add rows/X54/diag/l-dose-steps && git commit -m "X54 (l) dose-law latent step pilot" && git push -u origin claude/x54-l-pilot2-dose-steps`. No PR.
- Done when `$OUT` holds 36 key directories, each with `done`, `key.csv` and `step-cells.csv`,
  and no log ends in a traceback. Report the wall time, the summed `cpu_seconds` of the 36
  `key.csv` files, and the count with `lost > 0`.
