#!/bin/bash
. /tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad/p4/proto2/st.sh
until grep -q DONE $P2/cs3_small.out 2>/dev/null; do sleep 5; done
cd $AUD; o=$P2/finq3.out; : > $o
echo "== redo 10k $(date +%T) load $(cut -d' ' -f1 /proc/loadavg)" >> $o
timeout 600 $PY $P2/measure2.py $K/n10000_p100_f10_k2_nc.pkl stream2 3 >> $o 2>&1; echo "exit $?" >> $o
echo "DONE $(date +%T)" >> $o
