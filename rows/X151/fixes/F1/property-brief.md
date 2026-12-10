# Runner brief: X151-F1 property rerun of `few-cluster-point-estimands` (stream `property`)

**Superseded 2026-12-10** by `../regen/runner-brief.md` (runners P0 to P11 at the F5 head). Do not
launch from this file.

Run-only (Sonnet, medium effort). Do not change code, seeds, thresholds, tests or outputs; do not
rerun to change a result. Report once, at finish or failure, to the X151 row thread
`cmsg_01SGEzGjUnRawkmyRzYxJfL9KVJxEJRMa3Uicmqt1v8LnR` ("Resolve X151 audit blockers").

**What.** Part 2 row "few-cluster-point-estimands, property rerun" of `runner-brief.md`: every draw
key of the study (736 keys) at 8,000 draws on the `property` stream, at the F1 library commit
`a8e33bfe54560aaab0459c1cd89ac5bfeda4e109` (plans `rows/X151/fixes/F1/cmc/` passed at it). 96
shards, packed by `pilot_costs`. The committed `property-timing.csv` sums to 919 CPU-h (419 of it
on the `unequal_*` laws that F1 moves; the record is one declared run, so every key reruns at one
commit). The layout follows plans `rows/X54/property-brief.md`, which ran the same command.

**Runners:** twelve cloud runners, R0 to R11. Runner `Ri` takes shards `8i` to `8i+7`. Run
`P = min(nproc --all, floor(available GB / 5))` shards at a time, one process each (largest key
peaks at 5.2 GB). On a 4-core, 16 GB machine that is 3 processes, about 26 h per runner.

## Setup (also after every restart)

```bash
I=<runner number 0..11>
CTMLE=/home/user/cleverly-tmle; PLANS=/home/user/cleverly-beta-plans; S=/tmp/claude-0; mkdir -p $S
RUN=a8e33bfe54560aaab0459c1cd89ac5bfeda4e109
L=$S/x151-prop-lib                       # library worktree at RUN
git -C $CTMLE fetch origin claude/project-thread-rnoq4v
[ -d $L ] || git -C $CTMLE worktree add --detach $L $RUN
[ "$(git -C $L rev-parse HEAD)" = "$RUN" ] || { echo "wrong commit"; exit 1; }
BR=claude/x151-f1-property-R$I; P=$S/x151-prop-push-$I
git -C $PLANS fetch origin
[ -d $P ] || { git -C $PLANS ls-remote --exit-code --heads origin $BR >/dev/null \
  && git -C $PLANS worktree add -B $BR $P origin/$BR || git -C $PLANS worktree add -B $BR $P origin/claude/project-thread-rnoq4v; }
OUT=$P/rows/X151/fixes/F1/regen/property; SCRATCH=$S/x151-prop-scratch-$I; mkdir -p $OUT $SCRATCH $S/x151-prop-logs-$I
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=$L/src:$L OUT SCRATCH
PY=$CTMLE/.venv/bin/python   # if missing: cd $CTMLE && uv venv --python 3.13 && uv pip install -e ".[dev]" catboost psutil
```

## Run

```bash
cd $L
seq $((8*I)) $((8*I+7)) | nohup xargs -P "$P_PROCS" -I{} sh -c \
  "$PY -m tests.studies.few_cluster_point_estimands --stream property \
     --replicates 8000 --shard {} --shards 96 --output \"$OUT\" --scratch \"$SCRATCH\" \
     > $S/x151-prop-logs-$I/shard-{}.log 2>&1" > $S/x151-prop-logs-$I/xargs.log 2>&1 &
```

(set `P_PROCS` to `P` above). Keep the session active the whole run: foreground `sleep 240` and
check loop, never end the turn mid-run. Cloud machines restart when a session idles, killing
background jobs.

## Checkpoints and resume

- A finished key is `$OUT/<law>__<option>__j<J>/` holding a `done` file; a shard skips finished
  keys, and an in-flight key resumes from its last 200-replicate block in `$SCRATCH/<key>.chunks/`.
  After any restart: rerun Setup, copy nothing (finished keys are in `$P`, already pushed), and
  relaunch the same command. Scratch lost in a restart only costs the in-flight keys.
- Push finished keys at least hourly and at the end:
  `cd $P && git add -f rows/X151/fixes/F1/regen/property && git commit -q -m "X151-F1 property R$I: checkpoint" && git push -q -u origin $BR`.
  If the push fails on `commit_refs`, push the files with the GitHub contents API. No PR; the row
  thread merges the twelve branches and runs `--combine`.

## Done when

- Every key of the runner's shards has a `done` file
  (`$PY -c "from tests.studies import few_cluster_point_estimands as s; [print(s.key_label(k)) for i in range(8*$I, 8*$I+8) for k in s.pack(s.pilot_costs(), 96)[i]]"`, run from `$L`),
  and no shard log ends in a traceback.
- Report: branch and final commit, total wall time, `nproc --all`, the sum of `cpu_seconds` over
  the runner's `key.csv` files, the count of keys with `lost > 0`, `du -sh` of the output.

## If something fails

- A traceback: rerun that shard once (it resumes). If it fails again, push what is done and report.
- Out of memory: lower `P_PROCS` by one and resume. Full disk: delete `$SCRATCH` entries only for
  keys with a `done` file, then resume.

Scratch: `$S/x151-prop-lib`, `$S/x151-prop-push-$I`, `$S/x151-prop-scratch-$I`, `$S/x151-prop-logs-$I`;
delete after the row thread confirms receipt (`git -C $CTMLE worktree remove --force $L; git -C $PLANS worktree remove --force $P; rm -rf $SCRATCH $S/x151-prop-logs-$I`).
