#!/bin/bash
# Prepared inputs of J3b, each written once by the baseline arm (70ccd44) with prof.py's weights case.
cd /tmp/claude-0/j3; P=/home/user/cleverly-tmle/.venv/bin/python
E="OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1"
env $E SAVE_RESULT=pk/w10k-T2.pkl PYTHONPATH=/tmp/claude-0/wt3/base/src taskset -c 3 $P prof.py --case weights --n 10000 --times 2 --regimens 2 --mode none
env $E SAVE_RESULT=pk/w300k-T6.pkl PYTHONPATH=/tmp/claude-0/wt3/base/src $P prof.py --case weights --n 300000 --times 6 --regimens 7 --mode none   # stage 0, before the pilots
# w1m-T6.pkl and w300k-T12.pkl: lane3.sh
