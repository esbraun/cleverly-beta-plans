#!/bin/bash
# g_restore.sh OLD_VM SNAPSHOT: unpack another VM's snapshot into this VM's empty folders.
set -euo pipefail
. "$(dirname "$0")/g_env.sh"
[ -z "$(ls -A "$SCRATCH")" ] && [ -z "$(ls -d "$O"/*__* 2> /dev/null)" ] || { echo "folders are not empty: stop"; exit 1; }
cd "$SNAPS"
gcloud storage cp "$BUCKET/$1/$2/*" . > "$HOME/gcloud.log" 2>&1
sha256sum -c sums.sha256
tar -C "$HOME" -xzf scratch.tgz
tar -C "$HOME" -xzf out.tgz
rm -f ./*.tgz sums.sha256
echo "restored: $(ls "$O"/*/done 2> /dev/null | wc -l) finished keys, $(find "$SCRATCH" -name 'chunk-*.parquet' | wc -l) blocks"
