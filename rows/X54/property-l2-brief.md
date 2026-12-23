# Runner brief: X54 (l) S-l2 property run (`few-cluster-longitudinal-designs`)

Run-only. Do not change code, seeds, thresholds, tests or outputs, and do not rerun to change a
result. You may commit the files this run writes and push them to the branch named here. Open no
PR. Report to the X54 row thread ("Redesign X54 S-l2 and S-l3 studies") when done or blocked.

**What:** the S-l2 property run of plan 5.2 and 5.8. It has 1,379 draw keys. Each key runs look by
look (1,000 to 8,000 draws) and stops when its cells are decided. 151 keys have nothing to run and
finish at once.

**Placement:** Claude Cloud. 224 shards of 10.3 to 11.3 CPU-h, 2,310 CPU-h in all, in 28 assignments
W0 to W27 of eight shards. The pilots measured 3.7 CPU-h an hour on a four-core runner, so an
assignment takes about 23 h with setup. Fourteen runners at a time make two waves, about two days.

**Runner Wi** takes shards `8i` to `8i+7`, four at a time, one process each (about 0.5 to 1 GB each).

## Setup

```bash
git clone https://github.com/esbraun/cleverly-tmle && cd cleverly-tmle
git checkout 3d1c9e1f   # branch claude/x54-l23-code
uv sync --locked --extra dev --python 3.13.14
.venv/bin/python -c "
import platform; from importlib import metadata as m
got = [platform.python_version()] + [m.version(n) for n in ('numpy', 'scipy', 'pandas', 'scikit-learn')]
assert got == ['3.13.14', '2.5.4', '1.18.1', '3.1.1', '1.9.1'], got"
git clone --filter=blob:none https://github.com/esbraun/cleverly-beta-plans ../plans
cd ../plans && git checkout -B claude/x54-l2-property-W<i> origin/main
git config user.email >/dev/null || git config user.email noreply@anthropic.com
git config user.name >/dev/null || git config user.name Claude
cd ../cleverly-tmle
mkdir -p $HOME/x54-l2-logs
cat > $HOME/x54.env <<'ENV'
export I=<i>
export CODE=$HOME/PATH_TO/cleverly-tmle PLANS=$HOME/PATH_TO/plans   # the two clones
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONPATH=.
export OUT=$PLANS/rows/X54/diag/l23-property/s-l2
export SCRATCH=$HOME/x54-l2-scratch
export CKPT=$PLANS/rows/X54/diag/l23-property-ckpt/s-l2
export PILOT=tests/canonical/few_cluster_longitudinal_designs
ENV
```

If the version check fails, stop and report: every runner must have the same versions, and the record
refuses a mix. Every command block below starts with `. $HOME/x54.env`. Never edit the cleverly-tmle
clone: the run refuses a changed checkout.

## Run

```bash
. $HOME/x54.env; cd $CODE
nohup sh -c 'seq $((8*I)) $((8*I+7)) | xargs -P 4 -I{} sh -c \
  ".venv/bin/python -m tests.studies.few_cluster_longitudinal_looks s-l2 --shard {} --shards 224 \
     --output $OUT --scratch $SCRATCH --timing $PILOT/pilot-timing.csv \
     --gates $PILOT/pilot-gates.csv.gz > $HOME/x54-l2-logs/shard-{}.log 2>&1"' \
  > $HOME/x54-l2-logs/run.log 2>&1 &
echo $! > $HOME/x54-l2-logs/pid
```

The checkpoint push, once an hour. It copies the small resumable files of the keys in progress and
leaves out their per-draw rows (`chunks-*`):

```bash
cat > $HOME/ckpt.sh <<'CK'
. $HOME/x54.env
set -e
rm -f $PLANS/.git/index.lock   # left by a killed checkpoint; nothing else uses this clone
rm -rf $CKPT; mkdir -p $CKPT $SCRATCH
tar -C $SCRATCH --exclude 'chunks-*' -cf - . | tar -C $CKPT -xf -
cd $PLANS
git add -f -A rows/X54/diag/l23-property
git add -f -A rows/X54/diag/l23-property-ckpt
git diff --cached --quiet || git commit -qm "X54 (l) S-l2 property: runner W$I checkpoint"
git push -q -u origin claude/x54-l2-property-W$I
CK
chmod +x $HOME/ckpt.sh
```

Then keep the session active for the whole run. Call this again and again, with the Bash timeout at
3300000, until it prints `finished`. Never end the turn before that: cloud machines restart when a
session sits idle, and a restart kills background jobs.

```bash
. $HOME/x54.env; python3 $PLANS/tools/wait_run.py --pid $(cat $HOME/x54-l2-logs/pid) \
  --log $HOME/x54-l2-logs/run.log --max-minutes 50 --checkpoint-cmd "bash $HOME/ckpt.sh" \
  --progress-cmd "ls $OUT/*/done | wc -l"
```

If the long timeout is refused or the session pauses, use `--max-minutes 9` with timeout 600000.

## Resume

- After a restart of the same machine, run the Run block again. Finished keys are skipped, and a key
  in progress goes on from its last 200 draws.
- On a new machine, do the setup, but check out the existing branch
  (`git fetch origin claude/x54-l2-property-W<i> && git checkout claude/x54-l2-property-W<i>`). Then run
  `. $HOME/x54.env; mkdir -p $SCRATCH && cp -a $CKPT/. $SCRATCH/` and the Run block. A key in
  progress goes on from its last finished slice.
- After the first hour, compare the CPU seconds with the clock. If the runner is on track to take
  more than 35 h, tell the row thread and carry on.

## Done when

- `wait_run.py` prints `finished`, no shard log ends in a traceback, and every shard log ends in
  `shard N of 224: K keys done`. Run `bash $HOME/ckpt.sh` once more: the checkpoint folder is then
  empty on the branch. `git fetch origin claude/x54-l2-property-W<i>` and check that
  `git ls-tree -r --name-only FETCH_HEAD rows/X54/diag/l23-property | grep -c '/done$'` equals
  `ls $OUT/*/done | wc -l`.
- Report: the branch head, wall time, the number of `done` files, the sum of `cpu_seconds` over the
  `key.csv` files, `du -sh $OUT`, and any restart. Then delete `$SCRATCH` and `$HOME/x54-l2-logs`.

## If something fails

- A traceback in a shard log: run that shard again once (it resumes). If it fails again, push what is
  done and report the traceback. Do not edit code.
- Out of memory: use `-P 3` and resume.
- `git push` fails on the server side: try again at the next checkpoint, then push through the REST
  git data API (`guide/environment.md`, "Cloud sessions").
