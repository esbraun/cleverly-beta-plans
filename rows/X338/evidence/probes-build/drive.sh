#!/bin/bash
cd /home/user/x338-lib
export PYTHONPATH="$PWD/src:$PWD" PYTHONDONTWRITEBYTECODE=1
S=/home/user/x338-plans/rows/X338/evidence/build
PY=/home/user/x338-venv/bin/python
OUT=/home/user/x338-run/out
L=/home/user/x338-run/logs
log() { echo "$(date -u +%FT%TZ) $*" >> $L/drive.log; }
# One range; after a failed fit, carry on past it, never drawing it again.
range() {
  local key=$1 a=$2 b=$3
  while [ $a -lt $b ]; do
    $PY $S/build_probes.py $OUT --key $key --start $a --stop $b > $L/$key-$a-$b.log 2>&1
    rc=$?
    log "end $key $a $b rc=$rc"
    [ $rc -eq 0 ] && return 0
    bad=$(ls -t $OUT/*/phase0/$key/*.failure 2>/dev/null | sed 's#.*/##; s#\.failure##' | awk -v a=$a -v b=$b '$1>=a && $1<b' | sort -n | tail -1)
    [ -z "$bad" ] && { log "STOP $key $a $b rc=$rc without a failure file"; return 1; }
    log "failed draw $key $bad"
    a=$((bad+1))
  done
}
for key in C4 C2 C3 C9 E2; do
  log "start $key"
  range $key 0 500 & range $key 500 1000 & range $key 1000 1500 & range $key 1500 2000 &
  wait
  if ls $OUT/*/phase0/$key/*.failure >/dev/null 2>&1 || [ $(ls $OUT/*/phase0/$key/ | grep -c '^[0-9]*\.json$') -ne 2000 ]; then
    log "no summary for $key: failed or missing draws"; continue
  fi
  $PY $S/build_probes.py $OUT --key $key --start 0 --stop 2000 > $L/$key-summary.log 2>&1
  log "summary $key rc=$?"
done
log done
