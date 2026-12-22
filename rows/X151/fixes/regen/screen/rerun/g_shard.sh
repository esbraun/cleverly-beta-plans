#!/bin/bash
# g_shard.sh SHARD: one shard, retried once from its checkpoints when it fails.
. "$(dirname "$0")/g_env.sh"
cd "$HOME/tmle" || exit 1
if [ -n "${SMOKE:-}" ]; then
  how="--replicates 800 --shards 1 --keys $HERE/smoke-keys.csv"
else
  how="--replicates 8000 --shards 120"
fi
for try in 1 2; do
  echo "$(date -u +%FT%TZ) shard $1 try $try" >> "$LOGS/shard-$1.log"
  .venv/bin/python -u -m tests.studies.few_cluster_point_estimands --stream property $how \
    --shard "$1" --output "$O" --scratch "$SCRATCH" >> "$LOGS/shard-$1.log" 2>&1 && exit 0
done
echo "$(date -u +%FT%TZ) shard $1 FAILED TWICE" >> "$LOGS/shard-$1.log"
exit 1
