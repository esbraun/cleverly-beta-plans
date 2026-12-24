#!/bin/bash
# h_wait.sh: one check. Blocks up to 9 minutes, then prints the run's state and the push's age.
. "$(dirname "$0")/h_env.sh"
python3 "$PLANS/tools/wait_run.py" --pid "$(cat "$W/run.pid")" --log "$LOG" --done-file "$DONE" --max-minutes "${MINUTES:-9}"
if [ -f "$W/last-push" ]; then echo "last good push $((($(date +%s) - $(cat "$W/last-push")) / 60)) minutes ago"; else echo "no good push yet"; fi
[ -f "$DONE" ] && echo "finished rc=$(cat "$DONE")"
exit 0
