#!/bin/bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd /tmp/claude-0/fix9-plan
P=/home/user/cleverly-tmle/.venv/bin/python
: > cmds10.txt
for s in canonical_policy_point_mtp canonical_longitudinal_mtp canonical_longitudinal_sdr canonical_shift_policies canonical_stratified_incremental_msm; do
  echo "cd /home/user/cleverly-tmle && timeout 1500 $P /tmp/claude-0/fix9-plan/timing.py $s" >> cmds10.txt
  echo "cd /home/user/cleverly-tmle && FIX9_PATCH=1 timeout 1500 $P /tmp/claude-0/fix9-plan/timing.py $s" >> cmds10.txt
done
xargs -P 3 -I{} bash -c "{}" < cmds10.txt > timing10.jsonl 2> timing10.err
echo "exit $?" >> timing10.err
