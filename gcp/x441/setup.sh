#!/bin/bash
# setup.sh INDEX
exec > ~/setup.log 2>&1
set -eux
D=9bad9410cdb6c10e1da2c17bec78db31c730a57d; B=codex/x441
git clone -q --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-tmle ~/c
cd ~/c; git config gc.auto 0; git config maintenance.auto false
git show $D:.lean-checkout > /tmp/lean
git sparse-checkout set --no-cone --stdin < /tmp/lean
git sparse-checkout add '/tests/canonical/x441/**'
git checkout -q --track -b $B origin/$B
test "$(git branch --show-current)" = $B
test "$(git rev-parse HEAD)" = $D; test "$(git rev-parse '@{u}')" = $D
uv sync -q --python 3.13 --locked --extra dev --no-install-project
A=$(curl -fsS -H 'Metadata-Flavor: Google' http://metadata.google.internal/computeMetadata/v1/instance/attributes/study-artifacts)
cat > ~/env.sh <<Q
BRANCH=$B REVIEWED_HEAD=$D I=$1 ROOT=\$HOME/o BUCKET=$A WAIT=\$HOME/wait_run.py
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
cd \$HOME/c
export CLEVERLY_MACHINE_TYPE=c3d-standard-8 PYTHONPATH=src:.
export PATH="\$PWD/.venv/bin:\$PATH"
set -eu
Q
. ~/env.sh
test -z "$(git status --porcelain)"; mkdir -p "$ROOT"
sha256sum -c <<'H'
10928bc92dec4f6b421eefba9a9dc35af8dd1659f4acc5a979ca44502d0972c6  tests/studies/x441.py
5cf691e6f8ddcc992f6e4c4cc617db4d64356273fadd4b3ad47ff3a55e6b4ed8  tests/studies/x441.md
19a65b906f33a411248cc35a5b35644d7c94d391a0a07f9631788a00f02c1005  tests/studies/mar_hidden.py
dad78ca9a007962b0f35f7075c63a3483d97138fc54956a49e73c66f1e50b6db  tests/studies/evidence/shards.py
70c9433e25cc397b2e7e93604b18eca1fc57cb997104fa580d0fcce73229035f  tests/studies/evidence/reading.py
d1e8c07b556509f01ba9f68f5bd2f7635a4511ebb07999bc2a378af29de3d14e  src/cleverly/inference/_hidden.py
c1227e79523fea90cb7774f9137988d476041c6c4f3bb8fd41f8b600d98fdc7e  uv.lock
H
curl -fsS -H 'Metadata-Flavor: Google' http://metadata.google.internal/computeMetadata/v1/instance/machine-type | sed 's#.*/#MACHINE #'
nproc --all; python -V
uv pip freeze > ~/packages.txt; sha256sum ~/packages.txt
python -m tests.studies.x441 design --root "$ROOT" > ~/design.txt
cat ~/design.txt
echo SETUP_DONE
