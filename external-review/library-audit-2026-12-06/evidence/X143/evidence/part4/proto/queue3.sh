#!/bin/bash
# Queue 3: wide-p and three-arm cells (fits, then calls), and the three-arm agreement.
cd /home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06
B=/tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad
export PYTHONPATH=$B/p3base/src:$B/p3base:$PWD:$B/p4/proto
PY=/home/user/cleverly-tmle/.venv/bin/python
M=$B/p4/proto/measure.py; K=$B/p4/pk
out=$B/p4/proto/queue3.out; : > $out
until grep -q DONE $B/p4/proto/ladder2.out; do sleep 5; done
echo "== fit 100k x 100 three-arm nc" >> $out; $PY $M fit 100000 100 10 3 nc $K/n100000_p100_f10_k3_nc.pkl >> $out 2>&1
echo "== fit 100k x 300 nc" >> $out; $PY $M fit 100000 300 10 2 nc $K/n100000_p300_f10_k2_nc.pkl >> $out 2>&1
echo "== fit 100k x 300 lbfgs" >> $out; $PY $M fit 100000 300 10 2 lbfgs $K/n100000_p300_f10_k2_lbfgs.pkl >> $out 2>&1
echo "== stream 100k x 100 three-arm" >> $out; P4_SECTIONS=1 timeout 900 $PY $M call $K/n100000_p100_f10_k3_nc.pkl stream >> $out 2>&1
echo "== stream 100k x 300 nc" >> $out; P4_SECTIONS=1 timeout 1200 $PY $M call $K/n100000_p300_f10_k2_nc.pkl stream >> $out 2>&1
echo "== main 100k x 300 lbfgs (refusal)" >> $out; timeout 900 $PY $M call $K/n100000_p300_f10_k2_lbfgs.pkl >> $out 2>&1
echo "== stream 100k x 300 lbfgs (refusal)" >> $out; timeout 900 $PY $M call $K/n100000_p300_f10_k2_lbfgs.pkl stream >> $out 2>&1
echo "== main 4k x 20 three-arm" >> $out; timeout 900 $PY $M call $K/n4000_p20_f10_k3_nc.pkl >> $out 2>&1
echo "== stream 4k x 20 three-arm" >> $out; timeout 900 $PY $M call $K/n4000_p20_f10_k3_nc.pkl stream >> $out 2>&1
echo "== compare_stream three-arm" >> $out; (cd $B/p4/proto && OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 timeout 1500 $PY -W ignore compare_stream.py $K/n4000_p20_f10_k3_nc.pkl $K/n8000_p20_f10_k2.pkl) >> $out 2>&1
echo DONE >> $out
