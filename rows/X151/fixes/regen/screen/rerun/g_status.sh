#!/bin/bash
# One look at this VM: finished keys, blocks, snapshot age, memory, failures.
. "$(dirname "$0")/g_env.sh"
echo "keys done $(ls "$O"/*/done 2> /dev/null | wc -l), blocks in flight $(find "$SCRATCH" -name 'chunk-*.parquet' | wc -l)"
if [ -f "$HOME/last-snapshot" ]; then echo "last good snapshot $((($(date +%s) - $(cat "$HOME/last-snapshot")) / 60)) minutes ago"; else echo "no good snapshot yet"; fi
free -g | sed -n 2,3p
grep -l "FAILED TWICE" "$LOGS"/*.log 2> /dev/null
(cd "$HOME/tmle" && .venv/bin/python "$HERE/g_rate.py" "$O" "$SCRATCH")
[ -f "$HOME/done.rc" ] && echo "finished rc=$(cat "$HOME/done.rc")"
exit 0
