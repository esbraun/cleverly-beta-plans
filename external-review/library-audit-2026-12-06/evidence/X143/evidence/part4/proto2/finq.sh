#!/bin/bash
# After callq: memory on the final code (shared penalty), the A1 timing redone alone, and agreement
# re-checks on the final code.
. /tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad/p4/proto2/st.sh
until grep -q DONE $P2/callq2.out; do sleep 5; done
mv $P2/memq.out $P2/memq_prepen.out
$P2/memq.sh
cd $AUD
o=$P2/finq.out; : > $o
until grep -q DONE $P2/agq.out; do sleep 5; done
for pk in n100000_p100_f10_k2_nc n100000_p100_f10_k3_nc; do
  echo "== redo $pk $(date +%T) load $(cut -d' ' -f1 /proc/loadavg)" >> $o
  timeout 600 $PY $P2/measure2.py $K/$pk.pkl stream2 3 >> $o 2>&1; echo "exit $?" >> $o
done
cd $P2
for a in "$K/n8000_p20_f10_k2_inf_dup.pkl|ate,att" "$K/n20000_p20_f3_k3_tt.pkl|att[2.0 vs 0.0]" "$K/n4000_p20_f10_k3_nc.pkl|ate[1.0 vs 0.0]"; do
  echo "== ${a%%|*} ${a##*|} $(date +%T)" >> $o; timeout 600 $PY -W ignore compare_keys.py "${a%%|*}" "${a##*|}" >> $o 2>&1; echo "exit $?" >> $o
done
echo "DONE $(date +%T)" >> $o
