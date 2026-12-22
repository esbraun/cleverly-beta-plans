# Runner brief: X54 (l) S-l2 and S-l3 pilots (stream `pilot`, 400 draws)

**Relaunch, 2026-12-22 (plan rev 7.4).** The first launch, at `109b7231`, ran the estimated
mechanism at the wrong weight bound. Stop it and start over at `68f4c4af`, in the new output
directory `l23-pilot-auto` and a new scratch directory. Never copy or resume anything from the old
ones. A runner that ran the first launch follows "Switching from the first launch" below.

Run-only. Do not change code, seeds, thresholds, tests or outputs, and do not rerun to change a
result. Report to the X54 row thread ("Redesign X54 S-l2 and S-l3 studies") when done or blocked.

**What:** the pilots of plan 5.0 and 5.9 for S-l2 (`few-cluster-longitudinal-designs`) and S-l3
(`few-cluster-longitudinal-msm`). Every draw key of each study gets 400 draws on the `pilot`
stream. S-l2 is packed into 36 shards and S-l3 into 60, by planned cost. Each shard fits whole
keys and writes each key's moments, lost records and timing. The planned cost is about 120 CPU-h for
S-l2 and 180 to 250 CPU-h for S-l3 (smoke-measured rates). That is about 3 to 4 CPU-h per shard.

**Runners:** eight cloud runners, each running 12 shards, four at a time (one process each).
That is three waves of about 3 to 4 h. Use `nproc --all`, and if it reports fewer than 4, run
that many at a time.

| runner | study module | shards | of |
| --- | --- | --- | --- |
| A | `few_cluster_longitudinal_designs` | 0-11 | 36 |
| B | `few_cluster_longitudinal_designs` | 12-23 | 36 |
| C | `few_cluster_longitudinal_designs` | 24-35 | 36 |
| D | `few_cluster_longitudinal_msm` | 0-11 | 60 |
| E | `few_cluster_longitudinal_msm` | 12-23 | 60 |
| F | `few_cluster_longitudinal_msm` | 24-35 | 60 |
| G | `few_cluster_longitudinal_msm` | 36-47 | 60 |
| H | `few_cluster_longitudinal_msm` | 48-59 | 60 |

## Setup

```bash
git clone https://github.com/esbraun/cleverly-tmle && cd cleverly-tmle
git checkout 68f4c4af   # branch claude/x54-l23-code
uv sync --extra dev
git clone https://github.com/esbraun/cleverly-beta-plans ../plans
cd ../plans && git checkout -B claude/x54-l23-pilot-<letter> origin/main && cd ../cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=.
# MODULE, OF and SHARDS from the table, e.g. for runner D:
MODULE=few_cluster_longitudinal_msm; OF=60; SHARDS="0 1 2 3 4 5 6 7 8 9 10 11"
STUDY=$([ "$MODULE" = few_cluster_longitudinal_msm ] && echo s-l3 || echo s-l2)
OUT=$(cd .. && pwd)/plans/rows/X54/diag/l23-pilot-auto/$STUDY
SCRATCH=$HOME/x54-l23-scratch-auto   # per-draw rows; never committed
export MODULE OF OUT SCRATCH
```

## If you already relaunched at 79506eda

That commit has the right weight bound, but computes a summary nothing reads, at up to 45 minutes
a key. Stop your processes, `git checkout 68f4c4af`, and run the same command again with the same
`l23-pilot-auto` output and scratch directories. It resumes; finished keys stay valid.

## Switching from the first launch

1. Stop the processes of your own first launch (the `xargs` and its Python children), by their ids.
2. Push the keys that are finished under `l23-pilot`, once. The row thread compares their known
   mechanism cells with the new run. Do not add to them.
3. Delete `$HOME/x54-l23-scratch`. In cleverly-tmle, `git fetch origin claude/x54-l23-code` and
   `git checkout 68f4c4af`, then `rm -rf logs`.
4. Set the variables again from the Setup block (the new `OUT` and `SCRATCH`) and run as below.
   The first finished `key.csv` must show `g_bounds` `auto` on every `estimated` row and
   `(1e-08, 1.0)` on every `known` row. If not, stop and report.

## Run

```bash
mkdir -p logs
for s in $SHARDS; do echo $s; done | xargs -P 4 -I{} sh -c \
  '.venv/bin/python -m tests.studies.$MODULE --stream pilot --replicates 400 \
     --shard {} --shards $OF --output "$OUT" --scratch "$SCRATCH" > logs/shard-{}.log 2>&1'
```

Start it in the background (`nohup ... &`) and keep its process id. Then keep the session active
for the whole run with `tools/wait_run.py` of the plans clone, one blocking call of up to 50
minutes at a time (its docstring gives the arguments; pass the push below as `--checkpoint-cmd`).
If that is refused or the machine pauses, use 9-minute calls. Never end the turn while the run is
going. Cloud machines restart when a session sits idle, and a restart
kills background jobs.

## Checkpoints and resume

- A finished key is a directory `$OUT/<design>__<sizes>__j<J>/` that holds a `done` file. A
  shard skips finished keys. Inside a key, the per-draw rows are checkpointed to `$SCRATCH` every
  200 draws, so a restarted key resumes from its last block. After any restart, run the same
  command again and it resumes.
- Push finished keys at least hourly and at the end. Parquet files are git-ignored in plans, so
  add with `-f`:
  `cd ../plans && git add -f rows/X54/diag/l23-pilot-auto && git commit -m "X54 (l) S-l2/S-l3 pilot: runner <letter> checkpoint" && git push -u origin claude/x54-l23-pilot-<letter>`.
  Do not open a PR. These raw outputs (about 2 MB a key) stay on the runner branches, and the row
  thread reads them from there.

## Done when

- Every key of the runner's shards has a `done` file, and no shard log ends in a traceback.
  Expected key directories over all runners: 1,140 for S-l2 (A to C) and 1,140 for S-l3 (D to H).
- Report: wall time; the sum of `cpu_seconds` over the runner's `key.csv` files; the number of
  keys whose `property-lost.csv` has rows; `du -sh $OUT`; and the peak RSS of one process, if
  measured. Then delete `$SCRATCH`.

## If something fails

- A traceback in a shard log: run that shard again once (it resumes). If it fails again, push
  what is done and report the traceback. Do not edit code.
- Out of memory: drop to `-P 2` and resume.
- A full disk: delete `$SCRATCH` entries only for keys that have a `done` file, then resume.
