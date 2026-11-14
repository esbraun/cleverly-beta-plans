#!/bin/bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd /tmp/claude-0/fix9-plan
P=/home/user/cleverly-tmle/.venv/bin/python
cat > cmds8.txt <<EOT
FIX9_PATCH=1 FIX9_GRID=hybrid FIX9_REPR=step $P repro2.py interacted:default 20000 1 1
FIX9_PATCH=1 FIX9_GRID=none FIX9_REPR=mm $P repro2.py interacted:default 20000 1 1
FIX9_PATCH=1 FIX9_GRID=none FIX9_REPR=step $P repro2.py oracle:default 20000 1 1
EOT
xargs -P 3 -I{} bash -c "{}" < cmds8.txt > repro8.jsonl 2> repro8.err
echo "exit $?" >> repro8.err
