# X54 S-l2 property, runner W20: paused

Eric paused this run on 2026-12-23 (decision card, "Pause the 2 newest (W20, W21)") so audit fixes
could run. It ran 13:47 to 17:03 UTC, shards 160 to 167, four at a time.

- Done: 11 keys. Last finished key: `k2_l3_none_end__unequal40_step__j7`.
- In progress (resume from the last slice): `k2_l2_none_competing__unequal40__j7` (1800),
  `k2_l2_none_survival__equal40__j10` (7000), `k2_l3_none_competing__equal40__j10` (3000),
  `k2_l3_none_survival__equal40__j14` (2400). Only shards 160 to 163 had started.

## Resume on a fresh machine

The same as the Resume section of `rows/X54/property-l2-brief.md`, with W20 filled in. Run it all,
then wait with `wait_run.py` as the brief says. Delete this note when the run is done.

```bash
cd $HOME
git clone https://github.com/esbraun/cleverly-tmle && cd cleverly-tmle && git checkout 3d1c9e1f
uv sync --locked --extra dev --python 3.13.14
.venv/bin/python -c "
import platform; from importlib import metadata as m
got = [platform.python_version()] + [m.version(n) for n in ('numpy', 'scipy', 'pandas', 'scikit-learn')]
assert got == ['3.13.14', '2.5.4', '1.18.1', '3.1.1', '1.9.1'], got" || exit 1
cd $HOME && git clone --filter=blob:none https://github.com/esbraun/cleverly-beta-plans plans
cd plans && git checkout claude/x54-l2-property-W20
git config user.email >/dev/null || git config user.email noreply@anthropic.com
git config user.name >/dev/null || git config user.name Claude
mkdir -p $HOME/x54-l2-logs
cat > $HOME/x54.env <<'ENV'
export I=20
export CODE=$HOME/cleverly-tmle PLANS=$HOME/plans
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONPATH=.
export OUT=$PLANS/rows/X54/diag/l23-property/s-l2
export SCRATCH=$HOME/x54-l2-scratch
export CKPT=$PLANS/rows/X54/diag/l23-property-ckpt/s-l2
export PILOT=tests/canonical/few_cluster_longitudinal_designs
ENV
cat > $HOME/ckpt.sh <<'CK'
. $HOME/x54.env
set -e
rm -f $PLANS/.git/index.lock
rm -rf $CKPT; mkdir -p $CKPT $SCRATCH
tar -C $SCRATCH --exclude 'chunks-*' -cf - . | tar -C $CKPT -xf -
cd $PLANS
git add -f -A rows/X54/diag/l23-property
git add -f -A rows/X54/diag/l23-property-ckpt
git diff --cached --quiet || git commit -qm "X54 (l) S-l2 property: runner W$I checkpoint"
git push -q -u origin claude/x54-l2-property-W$I
CK
. $HOME/x54.env; mkdir -p $SCRATCH && cp -a $CKPT/. $SCRATCH/
cd $CODE
nohup sh -c 'seq $((8*I)) $((8*I+7)) | xargs -P 4 -I{} sh -c \
  ".venv/bin/python -m tests.studies.few_cluster_longitudinal_looks s-l2 --shard {} --shards 224 \
     --output $OUT --scratch $SCRATCH --timing $PILOT/pilot-timing.csv \
     --gates $PILOT/pilot-gates.csv.gz > $HOME/x54-l2-logs/shard-{}.log 2>&1"' \
  > $HOME/x54-l2-logs/run.log 2>&1 &
echo $! > $HOME/x54-l2-logs/pid
```
