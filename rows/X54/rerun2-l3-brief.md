# Runner brief: X54 (l) S-l3, second rerun after X319 (`few-cluster-longitudinal-msm`)

Run-only. Do not change code, seeds, thresholds, tests or outputs, and do not rerun to change a
result. You may commit the files this run writes and push them to the branch named here. Open no
PR. Report to the thread that registers S-l3 when done or blocked.

**Runners:** V0 to V7, one thread each.

**Why:** the first rerun ([brief](rerun-l3-low-brief.md)) read the counts that a probe of 15 to 100
draws put in doubt. The implementation review then refitted a count that the probe had cleared, in
full, and it failed: X319 makes a few standard errors about 30 times their mean, and the pass rule
gives every lost fit the largest one ([review](implementation-review-l3-rerun.md), finding 1). A
probe cannot show an event that rare. So this run reads every count that a floor rests on and that
has not run on the changed code. It can only raise a floor.

**What:** the property run of plan 5.3 and 5.8 with the same declaration, seeds, looks and pass
rule. For each of the keys with a floor below 40 it reads every count from that floor to 39 that
the first rerun did not. Every other cell is deferred in `diag/l3-rerun2/gates.csv.gz` (made by
`gates.py` beside it), so its configuration does not run. That leaves 15,564 cells in 2,896 fit
configurations. Of the 1,231 draw keys, 334 have something to run. The others finish at once.

**Placement:** Claude Cloud. 64 shards, about 220 CPU-h in all, at the draws and the 1.2 cost ratio of
the first rerun. Eight assignments of eight shards, about 31 CPU-h each. The first rerun measured 3.7
CPU-h an hour on a four-core runner, so an assignment takes about 9 h, and the one with the largest key
(10.6 CPU-h on one process) about 13 h.

**Runner Vi** takes shards `i`, `i+8`, up to `i+56`, four at a time, one process each (about 0.5 to 1 GB each).

## Setup

```bash
git clone --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-tmle && cd cleverly-tmle
lean=$(git show origin/main:./.lean-checkout) &&
  printf '%s\n' "$lean" | git sparse-checkout set --no-cone --stdin
git sparse-checkout add 'tests/canonical/few_cluster_longitudinal_msm/**'
git checkout 3bfad3c251a3   # branch claude/x54-l3-rerun-register
uv sync --locked --extra dev --python 3.13.14
.venv/bin/python -c "
import platform; from importlib import metadata as m
got = [platform.python_version()] + [m.version(n) for n in ('numpy', 'scipy', 'pandas', 'scikit-learn')]
assert got == ['3.13.14', '2.5.4', '1.18.1', '3.1.1', '1.9.1'], got"
git clone --filter=blob:none https://github.com/esbraun/cleverly-beta-plans ../plans
cd ../plans && git checkout -B claude/x54-l3-rerun2-V<i> origin/main
git config user.email >/dev/null || git config user.email noreply@anthropic.com
git config user.name >/dev/null || git config user.name Claude
cd ../cleverly-tmle
mkdir -p $HOME/x54-l3s-logs
cat > $HOME/x54-l3s.env <<'ENV'
export I=<i>
export CODE=$HOME/PATH_TO/cleverly-tmle PLANS=$HOME/PATH_TO/plans   # the two clones
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONPATH=.
export OUT=$PLANS/rows/X54/diag/l3-rerun2/run
export SCRATCH=$HOME/x54-l3s-scratch
export CKPT=$PLANS/rows/X54/diag/l3-rerun2-ckpt
export PILOT=$PLANS/rows/X54/diag/l3-rerun2
ENV
```

If the version check fails, stop and report: every runner must have the same versions, and the record
refuses a mix. Every command block below starts with `. $HOME/x54-l3s.env`. Never edit the cleverly-tmle
clone: the run refuses a changed checkout.

## Run

```bash
. $HOME/x54-l3s.env; cd $CODE
nohup sh -c 'seq $I 8 $((I+56)) | xargs -P 4 -I{} sh -c \
  ".venv/bin/python -m tests.studies.few_cluster_longitudinal_looks s-l3 --shard {} --shards 64 \
     --output $OUT --scratch $SCRATCH --timing $PILOT/timing.csv \
     --gates $PILOT/gates.csv.gz > $HOME/x54-l3s-logs/shard-{}.log 2>&1"' \
  > $HOME/x54-l3s-logs/run.log 2>&1 &
echo $! > $HOME/x54-l3s-logs/pid
```

The checkpoint push, once an hour. It copies the small resumable files of the keys in progress and
leaves out their per-draw rows (`chunks-*`):

```bash
cat > $HOME/ckpt.sh <<'CK'
. $HOME/x54-l3s.env
set -e
rm -f $PLANS/.git/index.lock   # left by a killed checkpoint; nothing else uses this clone
rm -rf $CKPT; mkdir -p $CKPT $SCRATCH
tar -C $SCRATCH --exclude 'chunks-*' -cf - . | tar -C $CKPT -xf -
cd $PLANS
git add -f -A rows/X54/diag/l3-rerun2/run
git add -f -A rows/X54/diag/l3-rerun2-ckpt
git diff --cached --quiet || git commit -qm "X54 (l) S-l3 second rerun: runner V$I checkpoint"
git push -q -u origin claude/x54-l3-rerun2-V$I
CK
chmod +x $HOME/ckpt.sh
```

Then keep the session active for the whole run. Call this again and again, with the Bash timeout at
3300000, until it prints `finished`. Never end the turn before that: cloud machines restart when a
session sits idle, and a restart kills background jobs.

```bash
. $HOME/x54-l3s.env; python3 $PLANS/tools/wait_run.py --pid $(cat $HOME/x54-l3s-logs/pid) \
  --log $HOME/x54-l3s-logs/run.log --max-minutes 50 --checkpoint-cmd "bash $HOME/ckpt.sh" \
  --progress-cmd "ls $OUT/*/done | wc -l"
```

If the long timeout is refused or the session pauses, use `--max-minutes 9` with timeout 600000.

## Resume

- After a restart of the same machine, run the Run block again. Finished keys are skipped, and a key
  in progress goes on from its last 200 draws.
- On a new machine, do the setup, but check out the existing branch
  (`git fetch origin claude/x54-l3-rerun2-V<i> && git checkout claude/x54-l3-rerun2-V<i>`). Then run
  `. $HOME/x54-l3s.env; mkdir -p $SCRATCH && cp -a $CKPT/. $SCRATCH/` and the Run block. A key in
  progress goes on from its last finished slice.
- After the first hour, compare the CPU seconds with the clock. If the runner is on track to take
  more than 24 h, tell the registering thread and carry on.

## Done when

- `wait_run.py` prints `finished`, no shard log ends in a traceback, and every shard log ends in
  `shard N of 64: K keys done`. Run `bash $HOME/ckpt.sh` once more: the checkpoint folder is then
  empty on the branch. `git fetch origin claude/x54-l3-rerun2-V<i>` and check that
  `git ls-tree -r --name-only FETCH_HEAD rows/X54/diag/l3-rerun2/run | grep -c '/done$'` equals
  `ls $OUT/*/done | wc -l`.
- Report: the branch head, wall time, the number of `done` files, the sum of `cpu_seconds` over the
  `key.csv` files, `du -sh $OUT`, and any restart. Then delete `$SCRATCH` and `$HOME/x54-l3s-logs`.

## If something fails

- A traceback in a shard log: run that shard again once (it resumes). If it fails again, push what is
  done and report the traceback. Do not edit code.
- Out of memory: use `-P 3` and resume.
- `git push` fails on the server side: try again at the next checkpoint, then push through the REST
  git data API (`guide/environment.md`, "Cloud sessions").
