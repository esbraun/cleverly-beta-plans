#!/bin/bash
# Single-threaded fit timings for the gate lines (cold + warm repeats), and new gate pickles.
. /tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad/p4/proto2/st.sh
cd $AUD
o=$P2/fitq.out; : > $o
run() { echo "== $*" >> $o; timeout 600 $PY $P2/fitbench.py "$@" >> $o 2>&1; echo "exit $?" >> $o; }
run 100000 100 10 3 nc 2 0 -
run 100000 100 10 3 nc 1 0 -
run 100000 300 10 2 nc 2 0 -
run 100000 300 10 2 nc 1 0 -
run 100000 20 10 2 nc 3 0 $K/n100000_p20_f10_k2_nc.pkl
run 100000 100 10 2 nc 3 2000 $K/n100000_p100_f10_k2_nc_cl2000.pkl
run 10000 100 10 2 nc 3 0 $K/n10000_p100_f10_k2_nc.pkl
echo DONE >> $o
