#!/bin/bash
# h_start.sh: start or relaunch the run, with a checkpoint push every 40 minutes beside it.
. "$(dirname "$0")/h_env.sh"
if alive "$W/run.pid"; then echo "already running"; exit 1; fi
alive "$W/loop.pid" && kill "$(cat "$W/loop.pid")" 2> /dev/null
rm -f "$DONE"
nohup setsid bash -c "echo \$\$ > $W/run.pid; exec bash $HERE/h_run.sh" > /dev/null 2>&1 &
nohup setsid bash -c "echo \$\$ > $W/loop.pid; while sleep ${EVERY:-2400}; do [ -f $DONE ] && exit; bash $HERE/h_push.sh; done" > "$W/loop.log" 2>&1 &
sleep 1; echo "started, pid $(cat "$W/run.pid")"
