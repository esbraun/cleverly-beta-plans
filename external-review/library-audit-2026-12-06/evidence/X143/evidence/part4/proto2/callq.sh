#!/bin/bash
# Gate-shaped call measurements of the rev-2b head (and main where it runs), one cell per fresh
# process: a cold call then 3 warm calls.  Single-threaded unless the cell says default.
. /tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad/p4/proto2/st.sh
cd $AUD
o=$P2/callq2.out; : > $o
call() { echo "== $* $(date +%T) load $(cut -d' ' -f1 /proc/loadavg)" >> $o; timeout 600 $PY $P2/measure2.py "$@" >> $o 2>&1; echo "exit $?" >> $o; }
call $K/n100000_p100_f10_k2_nc.pkl stream2 3
call $K/n100000_p100_f10_k3_nc.pkl stream2 3
call $K/n10000_p100_f10_k2_nc.pkl stream2 3
call $K/n30000_p100_f10_k2_nc.pkl stream2 3
call $K/n300000_p100_f10_k2_nc.pkl stream2 3
call $K/n100000_p20_f10_k2_nc.pkl stream2 3
call $K/n100000_p300_f10_k2_nc.pkl stream2 3
call $K/n100000_p100_f10_k2_nc_cl2000.pkl stream2 3
call $K/n100000_p300_f10_k2_lbfgs.pkl main 3
call $K/n100000_p300_f10_k2_lbfgs.pkl stream2 3
call $K/n100000_p100_f10_k2_lbfgs.pkl main 3
call $K/n100000_p100_f10_k2_lbfgs.pkl stream2 3
# default threads (4 cores; recorded, not judged)
unset OMP_NUM_THREADS OPENBLAS_NUM_THREADS MKL_NUM_THREADS VECLIB_MAXIMUM_THREADS NUMEXPR_NUM_THREADS
call $K/n100000_p100_f10_k2_nc.pkl stream2 3
call $K/n100000_p100_f10_k3_nc.pkl stream2 3
call $K/n100000_p300_f10_k2_nc.pkl stream2 3
echo "DONE $(date +%T)" >> $o
