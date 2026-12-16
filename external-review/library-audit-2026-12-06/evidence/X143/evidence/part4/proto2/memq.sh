#!/bin/bash
# Memory verdicts: a warm-up call on a small fit loads the lazy imports (the audit's baseline),
# then one measured call on the cell (no import cost, no pages retained from a large call).
. /tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad/p4/proto2/st.sh
cd $AUD
export P4_WARMUP=$K/n2000_p20_f1_k2.pkl
o=$P2/memq.out; : > $o
call() { echo "== $* $(date +%T)" >> $o; timeout 600 $PY $P2/measure2.py "$@" >> $o 2>&1; echo "exit $?" >> $o; }
for pk in n10000_p100_f10_k2_nc n30000_p100_f10_k2_nc n100000_p100_f10_k2_nc n300000_p100_f10_k2_nc \
          n100000_p100_f10_k3_nc n100000_p20_f10_k2_nc n100000_p300_f10_k2_nc n100000_p100_f10_k2_nc_cl2000 \
          n100000_p300_f10_k2_lbfgs n100000_p100_f10_k2_lbfgs; do
  call $K/$pk.pkl stream2 0
done
call $K/n100000_p300_f10_k2_lbfgs.pkl main 0
call $K/n100000_p100_f10_k2_lbfgs.pkl main 0
echo "DONE $(date +%T)" >> $o
