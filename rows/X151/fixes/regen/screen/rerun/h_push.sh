#!/bin/bash
# h_push.sh: push the checkpoints written since the last push, as numbered tar parts, and prove it.
# The parts are tar files because a run writes up to two million checkpoint files.
. "$(dirname "$0")/h_env.sh"
set -euo pipefail
git() { command git -c core.bigFileThreshold=1m "$@"; }   # no delta search on tar parts: minutes, not twenty
exec 9> "$W/push.lock"; flock 9
trap 'echo "$(date -u +%FT%TZ) push FAILED" >> "$PUSHLOG"' ERR
mkdir -p "$P/$Q/parts"
lock=$(git -C "$P" rev-parse --absolute-git-dir)/index.lock
if [ -f "$lock" ]; then rm -f "$lock"; fi      # only this script writes this worktree, and it holds push.lock
if [ -n "$CK" ] && [ -d "$CK" ]; then
  touch -d '-2 minutes' "$W/mark"               # overlap: a file renamed into place late is taken again
  newer=(); if [ -f "$W/pushed" ]; then newer=(-newer "$W/pushed"); fi
  (cd "$CK" && find . -type f "${newer[@]}" ! -name _lock ! -name '*.tmp' ! -name '*.started' ! -name '*.partial' ! -name '.rows-*' ! -name '.columns-*' -print0) > "$W/list" || true
  if [ -s "$W/list" ]; then
    name=$(date -u +%Y%m%dT%H%M%S)
    { tar -C "$CK" --null -T "$W/list" --ignore-failed-read -cf - 2>> "$W/tar.log" || [ $? -le 1 ]; } \
      | split -a 3 -b 90M - "$W/$name.tar."
    cat "$W/$name.tar."* | tar -tf - > /dev/null
    mv "$W/$name.tar."* "$P/$Q/parts/"
  fi
fi
for f in "$LOG" "$W/stack.txt"; do if [ -f "$f" ]; then cp "$f" "$P/$Q/"; fi; done
if [ "$DIR" = few-cluster-confirm ] && [ -d "$O" ]; then find "$O" -maxdepth 1 -type f ! -name 'rows-*' -exec cp {} "$P/$Q/" \;; fi
cd "$P"
git add -f "$Q"
git diff --cached --quiet || git commit -q -m "X151 rerun $DIR: checkpoint"
for t in 1 2 3 4; do git push -q origin "HEAD:refs/heads/$BR" && break || sleep $((t * 15)); done
[ "$(git ls-remote origin "refs/heads/$BR" | cut -f1)" = "$(git rev-parse HEAD)" ]
if [ -f "$W/mark" ]; then mv "$W/mark" "$W/pushed"; fi
date +%s > "$W/last-push"
echo "$(date -u +%FT%TZ) push ok" >> "$PUSHLOG"
