#!/bin/bash
# The rerun of limits-2.md, once. final2.sh <main src> <prototype src> <python> <seed>
export OMP_NUM_THREADS=1; T=$(mktemp -d); S=$4
(for n in 100 600 2000; do $3 final_closed.py $n $S 2000 > $T/a$n & done; wait; cat $T/a100 $T/a600 $T/a2000 > final2-closed.out)
for m in iterated_mean hazard; do R=$([ $m = hazard ] && echo 30 || echo 200)
  for part in 0 1; do PYTHONPATH=$1:. $3 final_library.py main $m $S$part $R $T/m$part 2>> $T/e & PYTHONPATH=$2:. $3 final_library.py proto $m $S$part $R $T/p$part 2>> $T/e & done; wait
  for part in 0 1; do PYTHONPATH=$1:. $3 final_library.py main $m $S$part $R $T/n$part 2>> $T/e & done; wait
  for x in m n p; do cat $T/${x}0 $T/${x}1 > $T/$x; done; { $3 limit_b1.py $m $T/m $T/n $T/p; $3 compare.py $T/m $T/p; } > final2-library-$m.out 2>&1
  gzip -c $T/m > final2-$m-main1.jsonl.gz; gzip -c $T/n > final2-$m-main2.jsonl.gz; gzip -c $T/p > final2-$m-prototype.jsonl.gz; done
tail -3 $T/e; rm -r $T
