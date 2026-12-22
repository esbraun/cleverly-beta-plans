#!/bin/bash
# g_snap.sh NAME: upload the in-flight blocks, then the finished keys, as two archives.
# Scratch goes first, so a key that finishes in between is in at least one of them.
. "$(dirname "$0")/g_env.sh"
set -u
exec 9> "$HOME/snap.lock"; flock 9    # the loop and a hand snapshot never share the archives
name=$1
dest="$BUCKET/$(hostname -s)/$name"
cd "$SNAPS" || exit 1
rm -f ./*.tgz ./*.sha256
pack() {  # archive, then the folders; tar's code 1 means a file changed or vanished meanwhile
  local file=$1; shift
  tar -C "$HOME" --exclude='*.partial' -I 'gzip -1' -cf "$file" "$@" 2>> "$HOME/tar.log"
  [ $? -le 1 ] && tar -tzf "$file" > /dev/null
}
pack scratch.tgz scratch && pack out.tgz out logs && sha256sum scratch.tgz out.tgz > sums.sha256 || { echo "$(date -u +%FT%TZ) $name FAILED to pack"; exit 1; }
for try in 1 2 3; do
  # sums.sha256 goes last: a snapshot without it is incomplete
  if gcloud storage cp scratch.tgz out.tgz "$dest/" > "$HOME/gcloud.log" 2>&1 \
     && gcloud storage cp sums.sha256 "$dest/" >> "$HOME/gcloud.log" 2>&1; then
    rm -f ./*.tgz ./*.sha256; date +%s > "$HOME/last-snapshot"
    echo "$(date -u +%FT%TZ) $name ok"; exit 0
  fi
  name=$1-r$try; dest="$BUCKET/$(hostname -s)/$name"; sleep $((try * 10))
done
echo "$(date -u +%FT%TZ) $1 FAILED to upload"; exit 1
