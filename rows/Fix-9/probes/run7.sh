#!/bin/bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd /tmp/claude-0/fix9-plan
awk '{p=($1=="1")?"FIX9_PATCH=1 ":""; print p "/home/user/cleverly-tmle/.venv/bin/python repro2.py "$2" "$3" "$4" "$5" | sed s/mmin/patched"$1"_mmin/"}' jobs7.txt > cmds7.txt
xargs -P 3 -I{} bash -c "{}" < cmds7.txt > repro7.jsonl 2> repro7.err
echo "exit $?" >> repro7.err
