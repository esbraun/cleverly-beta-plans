# Runner brief: X54 (l) S-l1 property run (`few-cluster-point-estimands`, stream `property`)

Run-only. Do not change code, seeds, thresholds, tests or outputs; do not rerun to change a result.
Report back to the X54 row thread ("Continue X54 part (l)") when done or blocked.

**What:** the S-l1 property run of plan 5.0, 5.1 and 5.7: every draw key of the study (736 keys,
22,680 declared estimate cells) at 8,000 draws on the `property` stream. 96 shards, packed by the
pilot's per-key timing (`pilot_costs`, about 9.3 CPU-h of fits each, about 898 CPU-h in all, plus
the in-shard summary). Each shard fits whole keys and runs the registered summary on them.

**Runners:** twelve cloud runners, R0 to R11. Runner `Ri` takes shards `8i` to `8i+7`. Run
`P = min(nproc --all, floor(available GB / 5))` shards at a time, one process each: the largest
key (114 cells) peaks at 5.2 GB at 8,000 draws (memory smoke 12-03), the median key (16 cells)
at about 1.1 GB. On a 4-core, 16 GB machine that is 3 processes, about 25 h per runner.

## Setup

```bash
git clone https://github.com/esbraun/cleverly-tmle && cd cleverly-tmle
git checkout 79783ca64   # branch claude/project-thread-9wjk78
uv sync --extra dev
git clone https://github.com/esbraun/cleverly-beta-plans ../plans
cd ../plans && git checkout -B claude/x54-l-property-R<i> origin/main && cd ../cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=.
OUT=$(cd .. && pwd)/plans/rows/X54/diag/l-property
SCRATCH=$HOME/x54-property-scratch   # per-draw rows; never committed
export OUT SCRATCH
```

## Run (runner Ri: SHARDS="$(seq $((8*i)) $((8*i+7)))")

```bash
mkdir -p logs
for s in $SHARDS; do echo $s; done | xargs -P "$P" -I{} sh -c \
  '.venv/bin/python -m tests.studies.few_cluster_point_estimands --stream property \
     --replicates 8000 --shard {} --shards 96 --output "$OUT" --scratch "$SCRATCH" \
     > logs/shard-{}.log 2>&1'
```

Run it in the background (`nohup ... &`) and keep the session active the whole time: foreground
`sleep 240` and check loop (never end the turn mid-run). Cloud machines restart when a session
idles, killing background jobs.

## Checkpoints and resume

- A finished key is a directory `$OUT/<law>__<option>__j<J>/` holding a `done` file. A shard
  skips finished keys, and a key whose scratch rows exist is summarized without refitting.
  After any restart, re-run the same command: it resumes. A key cut off mid-fit restarts that
  key from draw 0 (the same seeds, so the same result).
- Push finished keys at least hourly and at the end:
  `cd ../plans && git add -f rows/X54/diag/l-property && git commit -m "X54 (l) property: runner R<i> checkpoint" && git push -u origin claude/x54-l-property-R<i>`.
  If `git push` fails on `commit_refs`, push the files with the GitHub contents API instead.
  Do not open a PR; the row thread merges the twelve branches through its plans PR.

## Done when

- Every key of the runner's shards has a `done` file. List the runner's keys with
  `python -c "from tests.studies import few_cluster_point_estimands as s; [print(s.key_label(k)) for i in range(8*I, 8*I+8) for k in s.pack(s.pilot_costs(), 96)[i]]"`
  (set `I`), and confirm that no shard log ends in a traceback.
- Report: total wall time, the sum of `cpu_seconds` over the runner's `key.csv` files, the count
  of keys with `lost > 0`, the size of the runner's output (`du -sh`), and the peak RSS of one
  process if measured. Then delete `$SCRATCH`.

## If something fails

- A traceback in a shard log: re-run that shard once (it resumes). If it fails again, push what
  is done and report the traceback; do not edit code.
- Out of memory (a process killed, `dmesg` shows the OOM killer): lower `P` by one and resume.
- A full disk: delete `$SCRATCH` entries only for keys that have a `done` file, then resume.

## Update 12-04: mid-key checkpoints (switch now)

Machine restarts were killing keys that take hours. Code `566d898a0` (same branch) writes each
key's completed blocks of 200 replicates to `$SCRATCH/<key>.chunks/` and resumes from the last
block. It is result-neutral (each draw is seeded by its replicate; tested), so keys already done
at `79783ca64` stay as they are. Switch at once:

```bash
pkill -f "[f]ew_cluster_point_estimands --stream property" || true   # shard processes only (the bracket keeps pkill off its own shell)
cd cleverly-tmle && git fetch origin claude/project-thread-9wjk78 && git checkout 566d898a0
# then relaunch the same xargs command as above
```

A key that was in flight restarts from draw 0 once; after that a restart loses at most one block
(a few minutes). Report both commits in your final report.
