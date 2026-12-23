# X54 (l) S-l2 property: assignment W21, paused

Paused on 2026-12-23 at 17:34 UTC on Eric's decision, to free task places for audit fixes. It was not
a failure: no traceback, no restart. Code commit 3d1c9e1f, shards 168 to 175 of 224.

State
- Running time so far: 14:25 to 17:34 UTC (about 3.2 h of about 23 h).
- 8 keys done. Last finished key: `k2_l3_censored_end__unequal40__j9` (16:04 UTC).
- 4 keys in progress (shards 168 to 171), checkpointed in `s-l2/`, each at its last finished slice:
  - `k2_l2_censored_competing__equal40__j11`, slice 004600
  - `k2_l2_none_competing__equal40__j12`, slice 005800
  - `k2_l3_censored_survival__unequal40__j17`, slice 004600
  - `k2_l3_none_survival__unequal40__j11`, slice 005400
- Shards 172 to 175 have not started.

## Resume on a fresh machine

```bash
git clone https://github.com/esbraun/cleverly-tmle && cd cleverly-tmle
git checkout 3d1c9e1f
uv sync --locked --extra dev --python 3.13.14
.venv/bin/python -c "
import platform; from importlib import metadata as m
got = [platform.python_version()] + [m.version(n) for n in ('numpy', 'scipy', 'pandas', 'scikit-learn')]
assert got == ['3.13.14', '2.5.4', '1.18.1', '3.1.1', '1.9.1'], got"
git clone --filter=blob:none https://github.com/esbraun/cleverly-beta-plans ../plans
cd ../plans && git fetch origin claude/x54-l2-property-W21 && git checkout claude/x54-l2-property-W21
git config user.email >/dev/null || git config user.email noreply@anthropic.com
git config user.name >/dev/null || git config user.name Claude
cd ..
cat > $HOME/x54.env <<ENV
export I=21
export CODE=$PWD/cleverly-tmle PLANS=$PWD/plans
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONPATH=.
export OUT=$PWD/plans/rows/X54/diag/l23-property/s-l2
export SCRATCH=$HOME/x54-l2-scratch
export CKPT=$PWD/plans/rows/X54/diag/l23-property-ckpt/s-l2
export PILOT=tests/canonical/few_cluster_longitudinal_designs
ENV
mkdir -p $HOME/x54-l2-logs
. $HOME/x54.env; mkdir -p $SCRATCH && cp -a $CKPT/. $SCRATCH/
```

Then create `$HOME/ckpt.sh` and run the "Run" and wait blocks of
`rows/X54/property-l2-brief.md`, with `<i>` = 21.

Delete this file (`git rm`) before the final checkpoint push, so the checkpoint folder is empty when
the run is done.
