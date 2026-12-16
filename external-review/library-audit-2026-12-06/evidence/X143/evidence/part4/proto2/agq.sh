#!/bin/bash
# Agreement cells, main against the rev-2b head, single-threaded; one process per cell or key pair.
. /tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad/p4/proto2/st.sh
cd $P2
o=$P2/agq.out; : > $o
cmp() { echo "== $* $(date +%T)" >> $o; timeout 600 $PY -W ignore compare_keys.py "$@" >> $o 2>&1; echo "exit $?" >> $o; }
cmp $K/n2000_p20_f1_k2.pkl ate
cmp $K/n20000_p20_f3_k2.pkl ate
cmp $K/n8000_p20_f10_k2.pkl ate
cmp $K/n4000_p20_f10_k3_nc.pkl "ate[1.0 vs 0.0]"
cmp $K/n4000_p20_f10_k3_nc.pkl "ate[2.0 vs 0.0]"
cmp $K/n20000_p20_f3_k3_tt.pkl "ate[1.0 vs 0.0],ate[2.0 vs 0.0]"
cmp $K/n20000_p20_f3_k3_tt.pkl "att[1.0 vs 0.0],att[2.0 vs 0.0]"
cmp $K/n20000_p20_f3_k3_tt.pkl "atc[1.0 vs 0.0],atc[2.0 vs 0.0]"
cmp $K/n8000_p20_f10_k2_inf_dup.pkl "ate,att"
cmp $K/n8000_p20_f10_k2_inf_dup.pkl atc
echo "== scaled2 $(date +%T)" >> $o
timeout 900 $PY -W ignore scaled2.py >> $o 2>&1; echo "exit $?" >> $o
# rev 1 prototype at one thread (the design rev 2 replaces), one cold call each
export P4_PROTO1=$B/p4/proto
for pk in n100000_p100_f10_k2_nc n100000_p100_f10_k3_nc; do
  echo "== rev1 $pk $(date +%T)" >> $o; (cd $AUD && timeout 600 $PY $P2/measure2.py $K/$pk.pkl stream 0) >> $o 2>&1; echo "exit $?" >> $o
done
echo "DONE $(date +%T)" >> $o
