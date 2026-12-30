#!/bin/bash
# The final test of limits.md, once. final.sh <main src> <prototype src> <python>
export OMP_NUM_THREADS=1; T=$(mktemp -d); S=20261231
(for n in 100 600 2000; do $3 final_closed.py $n $S 2000 > $T/a$n & done; wait; cat $T/a100 $T/a600 $T/a2000 > final-closed.out)
for m in iterated_mean hazard; do for part in 0 1; do R=$([ $m = hazard ] && echo 30 || echo 200)
  PYTHONPATH=$1:. $3 final_library.py main $m $S$part $R $T/m_$m$part 2> $T/e1 & PYTHONPATH=$2:. $3 final_library.py proto $m $S$part $R $T/p_$m$part 2> $T/e2 & done; wait
  cat $T/m_${m}0 $T/m_${m}1 > $T/m; cat $T/p_${m}0 $T/p_${m}1 > $T/p; $3 compare.py $T/m $T/p > final-library-$m.out 2>&1; done
cat $T/e1 $T/e2 | tail -3; rm -r $T
