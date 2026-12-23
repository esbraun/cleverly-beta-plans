# Runner brief: X54 (l) S-l2 clause-1 step pilot (stream `step`, 400 draws)

Run-only. Do not change code, seeds, thresholds, tests or outputs, and do not rerun to change a
result. Report to the X54 row thread ("Redesign X54 S-l2 and S-l3 studies") when done or blocked.

**What:** the declared step pilot of plan 5.0 and 5.2, on the 20 (design, size law) pairs where the
S-l2 pilot licensed no estimate of some key. Each of the 380 draw keys gets 400 draws with the
stronger cluster effect. The keys are packed into 16 shards of about 1.4 to 2.1 CPU-h, 28 CPU-h
in all.

**Runners:** two cloud runners, four shards at a time (one process each), about 4 h each. Runner A
takes shards 0-7 and runner B shards 8-15.

## Setup

```bash
git clone https://github.com/esbraun/cleverly-tmle && cd cleverly-tmle
git checkout 42b62b94   # branch claude/x54-l23-code
uv sync --extra dev
git clone https://github.com/esbraun/cleverly-beta-plans ../plans
cd ../plans && git checkout -B claude/x54-l2-step-<letter> origin/main && cd ../cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=.
SHARDS="0 1 2 3 4 5 6 7"   # runner B: "8 9 10 11 12 13 14 15"
export OUT=$(cd .. && pwd)/plans/rows/X54/diag/l23-step/s-l2
export SCRATCH=$HOME/x54-l2-step-scratch   # per-draw rows; never committed
ONLY=$(for c in \
  k1_l3_censored_end:equal40 k1_l3_censored_end:unequal40 k1_l3_none_end:unequal40 \
  k2_l2_censored_end:equal40 k2_l2_censored_end:unequal40 k2_l2_none_end:unequal40 \
  k2_l3_censored_end:equal40 k2_l3_censored_end:unequal40 k2_l3_none_end:equal40 \
  k2_l3_none_end:unequal40 k2_lc_censored_end:equal40 k2_lc_censored_end:unequal40 \
  k3_l2_censored_end:equal40 k3_l2_censored_end:unequal40 k3_l2_none_end:equal40 \
  k3_l2_none_end:unequal40 k3_l3_censored_end:equal40 k3_l3_censored_end:unequal40 \
  k3_l3_none_end:equal40 k3_l3_none_end:unequal40; do printf -- '--only %s ' $c; done); export ONLY
```

## Run

```bash
mkdir -p logs
for s in $SHARDS; do echo $s; done | xargs -P 4 -I{} sh -c \
  '.venv/bin/python -m tests.studies.few_cluster_longitudinal_designs --stream step --latent step \
     --replicates 400 $ONLY --shard {} --shards 16 --output "$OUT" --scratch "$SCRATCH" \
     > logs/shard-{}.log 2>&1'
```

Start it in the background (`nohup ... &`) and keep its process id. Then keep the session active
for the whole run with `tools/wait_run.py` of the plans clone, one blocking call of up to 50
minutes at a time (its docstring gives the arguments; pass the push below as `--checkpoint-cmd`).
If that is refused or the machine pauses, use 9-minute calls. Never end the turn while the run is
going. Cloud machines restart when a session sits idle, and a restart kills background jobs.

## Checkpoints and resume

- A finished key is a directory `$OUT/<design>__<sizes>__j<J>/` that holds a `done` file. After any
  restart, set the variables again and run the same command; it skips finished keys and resumes a
  started one from its last 200 draws.
- Push finished keys at least hourly and at the end:
  `cd ../plans && git add -f rows/X54/diag/l23-step && git commit -m "X54 (l) S-l2 step pilot: runner <letter> checkpoint" && git push -u origin claude/x54-l2-step-<letter>`.
  Do not open a PR.

## Done when

- Every key of the runner's shards has a `done` file (380 over both runners), and no shard log ends
  in a traceback. Every `key.csv` shows `g_bounds` `auto` on `estimated` rows and `(1e-08, 1.0)` on
  `known` rows.
- Report: wall time, the sum of `cpu_seconds` over the `key.csv` files, and the branch head. Then
  delete `$SCRATCH`.

## If something fails

- A traceback in a shard log: run that shard again once (it resumes). If it fails again, push what
  is done and report the traceback. Do not edit code.
- Out of memory: drop to `-P 2` and resume.
