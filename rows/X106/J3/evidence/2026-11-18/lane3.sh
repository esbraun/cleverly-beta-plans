#!/bin/bash
cd /tmp/claude-0/j3; P=/home/user/cleverly-tmle/.venv/bin/python; O=/tmp/claude-0/j3/runs/trace.jsonl; D=/tmp/claude-0/j3/runs/descr.jsonl
E="OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1"
cd h
$P drive.py J3a sdr 100000 1 trace --extra 6 --seed 91 --cpu 3 --trace --budget 2700 --out $O
$P drive.py J3b weights 300000 1 trace --extra /tmp/claude-0/j3/pk/w300k-T6.pkl --seed 92 --cpu 3 --trace --budget 2700 --out $O
$P drive.py J3d learned 1000000 1 trace --extra 10 --seed 93 --cpu 3 --trace --budget 2700 --out $O
cd ..
env $E SAVE_RESULT=/tmp/claude-0/j3/pk/w1m-T6.pkl PYTHONPATH=/tmp/claude-0/wt3/base/src taskset -c 3 $P prof.py --case weights --n 1000000 --times 6 --regimens 7 --mode none
env $E SAVE_RESULT=/tmp/claude-0/j3/pk/w300k-T12.pkl PYTHONPATH=/tmp/claude-0/wt3/base/src taskset -c 3 $P prof.py --case weights --n 300000 --times 12 --regimens 7 --mode none
sha256sum pk/*.pkl
cd h
$P drive.py J3b weights 1000000 3 descr --extra /tmp/claude-0/j3/pk/w1m-T6.pkl --seed 88 --cpu 3 --out $D
$P drive.py J3b weights 300000 3 descr --extra /tmp/claude-0/j3/pk/w300k-T12.pkl --seed 89 --cpu 3 --out $D
$P drive.py J3d learned 1000000 3 descr --extra 3 --seed 90 --cpu 3 --out $D
$P drive.py J3a sdr 100000 3 descr --extra 10 --seed 87 --cpu 3 --budget 900 --out $D
$P drive.py J3a sdr 1000000 1 descr --extra 6 --seed 94 --cpu 3 --budget 2400 --out $D
echo done
