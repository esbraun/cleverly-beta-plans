#!/bin/bash
# Source from short.sh on one otherwise idle scale worker.
set -euo pipefail
case "$job" in
    scale-post-smoke) group=smoke ;;
    scale-post-pilot) group=pilot ;;
    *) exit 64 ;;
esac
[[ $limit_s =~ ^[0-9]+$ ]] && ((limit_s >= 3600 && limit_s <= 43200)) || exit 65
out=runs/H-post
mkdir -p "$out"
driver=probes/H2/post_cells.py
listing="$HOME/$job.cells"
"$py" -B "$driver" list "$group" > "$listing"
test -s "$listing"
while read -r name; do
    file="$out/$name.jsonl"
    if [[ -e $file || -e $file.status ]]; then
        git ls-files --error-unmatch -- "$file" "$file.status" >/dev/null
        "$py" -B "$driver" verify "$group" "$name"
        continue
    fi
    if ((SECONDS + 3500 > limit_s)); then echo "reservation boundary $name"; exit 75; fi
    test "$(git -C "$root" rev-parse HEAD)" = "$pin"
    test -z "$(git -C "$root" status --porcelain)"
    echo "starting $name"
    rc=0
    "$py" -B -u "$driver" run "$group" "$name" </dev/null &
    child=$!
    begin=$SECONDS
    while kill -0 "$child" 2>/dev/null; do
        if ((SECONDS - begin >= 1650)) && [[ -s $file ]]; then
            snap="$out/inflight/$name-$SECONDS.jsonl"
            mkdir -p "$out/inflight"
            cp -n "$file" "$snap"
            save_part "inflight-$(basename "$snap" .jsonl)" "$snap"
            begin=$SECONDS
        fi
        sleep 2
    done
    wait "$child" || rc=$?
    printf '%s\n' "$rc" > "$file.status"
    if [[ ! -s $file ]]; then
        save_part "$name" "$file.status"
        exit 66
    fi
    save_part "$name" "$file" "$file.status"
    test -z "$(git -C "$root" status --porcelain)"
    test "$rc" = 0 || exit "$rc"
    "$py" -B "$driver" verify "$group" "$name"
done < "$listing"
