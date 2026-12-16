#!/bin/bash
# Gate and agreement pickles (one fit each, no timing verdicts here).
. /tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad/p4/proto2/st.sh
cd $AUD
o=$P2/pkq.out; : > $o
run() { echo "== $*" >> $o; timeout 600 $PY $P2/fitbench.py "$@" >> $o 2>&1; echo "exit $?" >> $o; }
run 20000 20 3 3 nc 0 0 $K/n20000_p20_f3_k3_nc_tt.pkl ate,att,atc
run 8000 20 10 2 inf 0 0 $K/n8000_p20_f10_k2_inf.pkl ate,att,atc
run 10000 100 10 2 nc 0 0 $K/n10000_p100_f10_k2_nc.pkl
run 100000 20 10 2 nc 0 0 $K/n100000_p20_f10_k2_nc.pkl
run 100000 100 10 2 nc 0 2000 $K/n100000_p100_f10_k2_nc_cl2000.pkl
echo DONE >> $o
