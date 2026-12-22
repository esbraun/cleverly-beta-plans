#!/bin/bash
# g_start.sh: start (or restart) this VM's shards and its snapshot loop. Safe to repeat.
. "$(dirname "$0")/g_env.sh"
if alive "$HOME/run.pid"; then echo "already running"; exit 1; fi
[ -x "$HOME/tmle/.venv/bin/python" ] || { echo "run g_setup.sh first"; exit 1; }
alive "$HOME/loop.pid" && kill "$(cat "$HOME/loop.pid")" 2> /dev/null
rm -f "$HOME/done.rc"
if [ -n "${SMOKE:-}" ]; then shards=0; else shards=$(seq $((V - 1)) 15 119); fi
nohup setsid bash -c "echo \$\$ > $HOME/run.pid; echo '$shards' | xargs -P 8 -n 1 bash $HERE/g_shard.sh; echo \$? > $HOME/done.rc" > /dev/null 2>&1 &
nohup setsid bash -c "echo \$\$ > $HOME/loop.pid; exec bash $HERE/g_loop.sh" >> "$HOME/snap.log" 2>&1 &
sleep 1; echo "started: $(echo $shards | tr '\n' ' ')"
