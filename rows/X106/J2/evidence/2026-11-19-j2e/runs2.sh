#!/bin/bash
# J2e rev 5 acceptance pairs and descriptive cells (counts in ../../acceptance-j2e.md, declared before this runs).
cd "$(dirname "$0")"
P=/home/user/cleverly-tmle/.venv/bin/python
$P drive.py hazard_t8 100000 7 accept --seed 109 --out accept.jsonl > accept-t8.log 2>&1
$P drive.py hazard 10000 8 accept --laps 5 --seed 111 --out accept.jsonl > accept-n1.log 2>&1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
for arm in base:/tmp/claude-0/wt_main cand:/tmp/claude-0/wt_j2e; do
  name=${arm%%:*}; root=${arm#*:}
  for c in hazard_separable hazard_backward survival_drtmle survival_ctmle; do
    (cd /tmp && PYTHONPATH=$root/src $P "$OLDPWD/bitcells.py" "$root" "$OLDPWD/desc-$name.jsonl" --n 20000 --retained $c)
  done
  (cd /tmp && PYTHONPATH=$root/src $P "$OLDPWD/bitcells.py" "$root" "$OLDPWD/desc-$name.jsonl" --n 100000 --retained hazard_competing)
done >> desc.log 2>&1
$P drive.py hazard_t8 1000000 1 desc1m --seed 115 --out desc1m.jsonl > desc1m.log 2>&1
