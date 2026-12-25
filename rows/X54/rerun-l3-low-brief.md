# Runner brief: X54 (l) S-l3, rerun of the low counts after X319 (`few-cluster-longitudinal-msm`)

Run-only. Do not change code, seeds, thresholds, tests or outputs, and do not rerun to change a
result. You may commit the files this run writes and push them to the branch named here. Open no
PR. Report to the thread that registers S-l3 when done or blocked.

**Runners:** W0 to W7, one thread each.

**Why:** S-l3 ran before X319 (cleverly-tmle #1316), which hides the interval of a coefficient that
fewer than 3 clusters decide. The study counts a hidden interval as a miss, so some low counts no
longer pass. Their entries were raised from 100 refitted draws a cell ([rule](raise-rule-l3.md)).
This run reads those counts in full on the shipped code. It can lower an entry again or raise it
further. It does not hold the study's PR.

**What:** the property run of plan 5.3 and 5.8 with the same declaration, seeds, looks and pass
rule, for the affected keys from their measured floor to one count past the raised entry. Every
other cell is deferred in `diag/l3-rerun/gates.csv.gz`, so its configuration does not run. That
leaves 8,806 cells in 1,842 fit configurations. Of the 1,231 draw keys, 322 have something to run. The others finish at once.

**Placement:** Claude Cloud. 64 shards, 543 CPU-h in all if every cell went to 8,000 draws, and
most stop sooner. Eight assignments of eight shards, at most about 69 CPU-h each. The pilots measured
3.7 CPU-h an hour on a four-core runner, so an assignment takes at most about 19 h.

**Runner Wi** takes shards `8i` to `8i+7`, four at a time, one process each (about 0.5 to 1 GB each).

## Setup

```bash
git clone --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-tmle && cd cleverly-tmle
lean=$(git show origin/main:./.lean-checkout) &&
  printf '%s\n' "$lean" | git sparse-checkout set --no-cone --stdin
git sparse-checkout add 'tests/canonical/few_cluster_longitudinal_msm/**'
git checkout 54a175bc1513   # branch claude/x54-l3-register
uv sync --locked --extra dev --python 3.13.14
.venv/bin/python -c "
import platform; from importlib import metadata as m
got = [platform.python_version()] + [m.version(n) for n in ('numpy', 'scipy', 'pandas', 'scikit-learn')]
assert got == ['3.13.14', '2.5.4', '1.18.1', '3.1.1', '1.9.1'], got"
git clone --filter=blob:none https://github.com/esbraun/cleverly-beta-plans ../plans
cd ../plans && git checkout -B claude/x54-l3-rerun-W<i> origin/main
git config user.email >/dev/null || git config user.email noreply@anthropic.com
git config user.name >/dev/null || git config user.name Claude
cd ../cleverly-tmle
mkdir -p $HOME/x54-l3r-logs
cat > $HOME/x54-l3r.env <<'ENV'
export I=<i>
export CODE=$HOME/PATH_TO/cleverly-tmle PLANS=$HOME/PATH_TO/plans   # the two clones
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONPATH=.
export OUT=$PLANS/rows/X54/diag/l3-rerun/run
export SCRATCH=$HOME/x54-l3r-scratch
export CKPT=$PLANS/rows/X54/diag/l3-rerun-ckpt
export PILOT=$PLANS/rows/X54/diag/l3-rerun
ENV
```

If the version check fails, stop and report: every runner must have the same versions, and the record
refuses a mix. Every command block below starts with `. $HOME/x54-l3r.env`. Never edit the cleverly-tmle
clone: the run refuses a changed checkout.

## Run

```bash
. $HOME/x54-l3r.env; cd $CODE
nohup sh -c 'seq $((8*I)) $((8*I+7)) | xargs -P 4 -I{} sh -c \
  ".venv/bin/python -m tests.studies.few_cluster_longitudinal_looks s-l3 --shard {} --shards 64 \
     --output $OUT --scratch $SCRATCH --timing $PILOT/timing.csv \
     --gates $PILOT/gates.csv.gz > $HOME/x54-l3r-logs/shard-{}.log 2>&1"' \
  > $HOME/x54-l3r-logs/run.log 2>&1 &
echo $! > $HOME/x54-l3r-logs/pid
```

The checkpoint push, once an hour. It copies the small resumable files of the keys in progress and
leaves out their per-draw rows (`chunks-*`):

```bash
cat > $HOME/ckpt.sh <<'CK'
. $HOME/x54-l3r.env
set -e
rm -f $PLANS/.git/index.lock   # left by a killed checkpoint; nothing else uses this clone
rm -rf $CKPT; mkdir -p $CKPT $SCRATCH
tar -C $SCRATCH --exclude 'chunks-*' -cf - . | tar -C $CKPT -xf -
cd $PLANS
git add -f -A rows/X54/diag/l3-rerun/run
git add -f -A rows/X54/diag/l3-rerun-ckpt
git diff --cached --quiet || git commit -qm "X54 (l) S-l3 rerun: runner W$I checkpoint"
git push -q -u origin claude/x54-l3-rerun-W$I
CK
chmod +x $HOME/ckpt.sh
```

Then keep the session active for the whole run. Call this again and again, with the Bash timeout at
3300000, until it prints `finished`. Never end the turn before that: cloud machines restart when a
session sits idle, and a restart kills background jobs.

```bash
. $HOME/x54-l3r.env; python3 $PLANS/tools/wait_run.py --pid $(cat $HOME/x54-l3r-logs/pid) \
  --log $HOME/x54-l3r-logs/run.log --max-minutes 50 --checkpoint-cmd "bash $HOME/ckpt.sh" \
  --progress-cmd "ls $OUT/*/done | wc -l"
```

If the long timeout is refused or the session pauses, use `--max-minutes 9` with timeout 600000.

## Resume

- After a restart of the same machine, run the Run block again. Finished keys are skipped, and a key
  in progress goes on from its last 200 draws.
- On a new machine, do the setup, but check out the existing branch
  (`git fetch origin claude/x54-l3-rerun-W<i> && git checkout claude/x54-l3-rerun-W<i>`). Then run
  `. $HOME/x54-l3r.env; mkdir -p $SCRATCH && cp -a $CKPT/. $SCRATCH/` and the Run block. A key in
  progress goes on from its last finished slice.
- After the first hour, compare the CPU seconds with the clock. If the runner is on track to take
  more than 40 h, tell the registering thread and carry on.

## Done when

- `wait_run.py` prints `finished`, no shard log ends in a traceback, and every shard log ends in
  `shard N of 64: K keys done`. Run `bash $HOME/ckpt.sh` once more: the checkpoint folder is then
  empty on the branch. `git fetch origin claude/x54-l3-rerun-W<i>` and check that
  `git ls-tree -r --name-only FETCH_HEAD rows/X54/diag/l3-rerun/run | grep -c '/done$'` equals
  `ls $OUT/*/done | wc -l`.
- Report: the branch head, wall time, the number of `done` files, the sum of `cpu_seconds` over the
  `key.csv` files, `du -sh $OUT`, and any restart. Then delete `$SCRATCH` and `$HOME/x54-l3r-logs`.

## If something fails

- A traceback in a shard log: run that shard again once (it resumes). If it fails again, push what is
  done and report the traceback. Do not edit code.
- Out of memory: use `-P 3` and resume.
- `git push` fails on the server side: try again at the next checkpoint, then push through the REST
  git data API (`guide/environment.md`, "Cloud sessions").
