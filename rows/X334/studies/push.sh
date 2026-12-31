#!/usr/bin/env bash
# Save the shards of one X334 study, checkpoints included, on this session's own branch of the plans repository.
#   push.sh SLUG FIRST LAST
set -eu
slug=$1 first=$2 last=$3
repo=/home/user/cleverly-beta-plans
cd "$repo"
branch=$(git branch --show-current)
case "$branch" in claude/*) ;; *) echo "not a session branch: $branch"; exit 2;; esac
dir=rows/X334/studies/shards/$slug; mkdir -p "$dir"
for j in $(seq "$first" "$last"); do
  [ -d "/tmp/x334/$slug/$j" ] || continue
  if [ -e "/tmp/x334/$slug/$j/ended" ]; then
    [ -e "$dir/$j.tar.gz" ] || { tar -C "/tmp/x334/$slug" --exclude=checkpoints -czf "$dir/$j.tar.gz" "$j"; git rm -q --cached --ignore-unmatch "$dir/$j-part.tar.gz"; rm -f "$dir/$j-part.tar.gz"; }
  else
    tar -C "/tmp/x334/$slug" -czf "$dir/$j-part.tar.gz" "$j" || [ $? -eq 1 ]
  fi
done
git add -f "$dir"
git diff --cached --quiet || git commit -qm "X334: shards of $slug"
git push -q -u origin "$branch"
echo "pushed $(ls "$dir" | grep -vc part) finished shards"
