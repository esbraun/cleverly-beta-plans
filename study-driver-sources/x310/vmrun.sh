#!/bin/bash
# usage: vmrun.sh <shard> [<source vm> <snapshot>]   Runs from a neutral home, so no login name enters a file.
i=$1; src=$2; from=$3; cd ~ || exit 1
PIN=feec0717c49d73530bb4b739d3d995f65c5f2300
say() { echo "$(date -u +%FT%TZ) $*" >> ~/state.log; }
stop() { say "STOP $*"; echo stop > ~/done.rc; exit 1; }
[ -e started ] && { echo "already started"; exit 1; }; touch started
bucket=$(curl -fsS -H 'Metadata-Flavor: Google' http://metadata.google.internal/computeMetadata/v1/instance/attributes/study-artifacts)
me=$bucket/$(hostname -s)
git clone -q --branch claude/x310-run-2 --single-branch https://github.com/esbraun/cleverly-tmle.git ~/cleverly-tmle || stop clone
cd ~/cleverly-tmle || stop cd
uv sync -q --locked --python 3.13 --extra dev --extra study > ~/setup.log 2>&1 || stop "uv sync"
[ "$(git rev-parse HEAD)" = $PIN ] && [ "$(git rev-parse '@{u}')" = $PIN ] || stop "wrong commit"
[ -z "$(git status --short)" ] || stop "dirty tree"
export PYTHONPATH=src:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
v=$(.venv/bin/python -c "import catboost, cleverly, sklearn; print(cleverly.__version__, sklearn.__version__, catboost.__version__)" 2>/dev/null)
[ "$v" = "0.2.11 1.9.1 1.2.10" ] || stop "versions $v"
curl -fsSL -o ~/reading.json https://raw.githubusercontent.com/esbraun/cleverly-beta-plans/main/rows/X310/readings/stage-2.json
echo "3aec3ad260f93998fddd467826b4b2d04e03a7848d0cee854e61d41834c812f4  $HOME/reading.json" | sha256sum -c - > /dev/null || stop "reading checksum"
O=~/x310-out
if [ -n "$src" ]; then
  mkdir -p ~/restore $O; cd ~/restore
  gcloud storage cp "$bucket/$src/$from/$from.tgz" "$bucket/$src/$from/$from.sha256" . > /dev/null 2>&1 && sha256sum -c "$from.sha256" > /dev/null && tar -xzf "$from.tgz" -C $O || stop restore
  say "restored $(ls $O/chunks | wc -l) chunks"; cd ~/cleverly-tmle
fi
say "setup ok $v"
exec bash ~/runloop.sh $i 0
