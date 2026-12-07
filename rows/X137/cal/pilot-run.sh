#!/bin/bash
PY=/home/user/cleverly-tmle/.venv/bin/python
ROOT=/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06
SPEC=/tmp/x137/ladder/before/hz-R0/spec.json
for i in 1 2 3; do
  for side in before after; do
    if [ $((i % 2)) -eq 0 ]; then [ $side = before ] && side=after || side=before; fi
    out=/tmp/x137/pilot/$side$i; [ -f $out/record.json ] && continue; mkdir -p $out
    if [ $side = after ]; then env PYTHONPATH=/tmp/x137/wt3/src bash -c "cd $ROOT && $PY -m harness cell $SPEC --out $out" >> /tmp/x137/pilot/log 2>&1
    else env -u PYTHONPATH bash -c "cd $ROOT && $PY -m harness cell $SPEC --out $out" >> /tmp/x137/pilot/log 2>&1; fi
    echo "done $side$i" >> /tmp/x137/pilot/log
  done
done
echo PILOTDONE >> /tmp/x137/pilot/log
