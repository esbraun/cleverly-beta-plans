#!/bin/bash
# A snapshot every 30 minutes, one on a Spot preemption notice, and the final one.
. "$(dirname "$0")/g_env.sh"
EVERY=${EVERY:-1800}
next=$((SECONDS + EVERY))
while [ ! -f "$HOME/done.rc" ]; do
  sleep 5
  notice=$(curl -fsS -m 3 -H 'Metadata-Flavor: Google' http://metadata.google.internal/computeMetadata/v1/instance/preempted 2> /dev/null)
  [ "$notice" = TRUE ] && { bash "$HERE/g_snap.sh" "preempt-$(date -u +%m%dT%H%M%S)"; exit; }
  [ $SECONDS -ge $next ] && { bash "$HERE/g_snap.sh" "t$(date -u +%m%dT%H%M%S)"; next=$((SECONDS + EVERY)); }
done
bash "$HERE/g_snap.sh" "final-$(date -u +%m%dT%H%M%S)"
