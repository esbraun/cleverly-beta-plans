#!/bin/bash
# Agreement cells re-run on the final numpy-only engine (agreement only; main's times are not judged).
. /tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad/p4/proto2/st.sh
cd $P2
o=$P2/agq_redo.out; : > $o
cmp() { echo "== $* $(date +%T)" >> $o; timeout 600 $PY -W ignore compare_keys.py "$@" >> $o 2>&1; echo "exit $?" >> $o; }
cmp $K/n2000_p20_f1_k2.pkl ate
cmp $K/n20000_p20_f3_k2.pkl ate
cmp $K/n8000_p20_f10_k2.pkl ate
echo "DONE $(date +%T)" >> $o
