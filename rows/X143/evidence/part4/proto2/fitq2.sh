#!/bin/bash
# Clean single-threaded fit timings (nothing else running): the gate's time lines.
. /tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad/p4/proto2/st.sh
cd $AUD
o=$P2/fitq2.out; : > $o
run() { echo "== $* $(date +%T) load $(cut -d' ' -f1 /proc/loadavg)" >> $o; timeout 600 $PY $P2/fitbench.py "$@" >> $o 2>&1; echo "exit $?" >> $o; }
run 100000 100 10 3 nc 2 0 -
run 100000 100 10 3 nc 1 0 -
run 100000 300 10 2 nc 2 0 -
run 100000 300 10 2 nc 1 0 -
run 100000 100 10 2 nc 3 2000 -
run 100000 20 10 2 nc 3 0 -
echo "DONE $(date +%T)" >> $o
