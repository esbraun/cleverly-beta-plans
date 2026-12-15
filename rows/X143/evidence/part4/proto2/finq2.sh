#!/bin/bash
. /tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad/p4/proto2/st.sh
until grep -q DONE $P2/finq.out 2>/dev/null; do sleep 5; done
cd $P2
PYTHONPATH=$PYTHONPATH:$B/p3base timeout 600 $PY -W ignore compare_stream2.py $K/n2000_p20_f1_k2.pkl $K/n4000_p20_f2_k2.pkl $K/n4000_p20_f5_k2.pkl $K/n2000_p100_f10_k2_nc.pkl > cs3_small.out 2>&1
echo "exit $?" >> cs3_small.out; echo DONE >> cs3_small.out
