#!/bin/bash
# Source from short.sh. New worker per assignment, no concurrent timing jobs.
set -euo pipefail
out=runs/H-ladder-2
mkdir -p "$out"
case "$job" in
    scale2-early) batches=(light learn) ;;
    scale2-light-wide) batches=(light-wide) ;;
    scale2-learn-mid) batches=(learn-mid) ;;
    scale2-learn-edge-n|scale2-learn-edge-p) batches=(learn-edge) ;;
    scale2-learn-joint) batches=(learn-joint) ;;
    *) exit 64 ;;
esac
[[ $limit_s =~ ^[0-9]+$ ]] && (( limit_s >= 3600 && limit_s <= 43200 )) || exit 65
if [[ $job == scale2-early && ! -f "$out/controls.jsonl" ]]; then
    one controls "$out/controls" 600 probes/H1/axis_controls.py
    test "$(cat "$out/controls.status")" = 0
    test "$(wc -l < "$out/controls.jsonl")" = 15
    test -z "$(git -C "$root" status --porcelain)"
else
    git ls-files --error-unmatch -- "$out/controls.jsonl" "$out/controls.status" >/dev/null
    test "$(cat "$out/controls.status")" = 0
    test "$(wc -l < "$out/controls.jsonl")" = 15
fi
if [[ $job == scale2-early ]]; then
    echo "awaiting controls"
    for _ in {1..180}; do
        if test -e "$HOME/checked"; then break; fi
        sleep 5
    done
    test -e "$HOME/checked" || exit 75
fi
validate() {
    "$py" -B - "$@" <<'PY'
import sys, json
sys.path.insert(0,"probes/H1")
import axis
family, level, n, p = sys.argv[1:]
coord = (int(n) // 1000, int(p))
value = axis.read(family, level, coord)
if value is not None:
    file = axis.path(family, level, coord)
    rows = list(map(json.loads, file.read_text().splitlines()))
    pilot = json.loads(axis.path(family, level, axis.PILOT).read_text().splitlines()[0])
    for field in ("versions","seed","cat","threads","affinity","n_jobs","n_folds","python","os"):
        assert pilot[field] == rows[0][field], field
    assert all(row["peak"] >= row["base"] for row in rows[1:-1])
PY
}
for batch in "${batches[@]}"; do
    listing="$HOME/$batch.cells"
    "$py" -B probes/H1/axis.py list "$batch" > "$listing"
    test -s "$listing"
    case "$job" in
        scale2-learn-edge-n) sed -n '1,8p' "$listing" > "$listing.part"; listing="$listing.part" ;;
        scale2-learn-edge-p) sed -n '9,16p' "$listing" > "$listing.part"; listing="$listing.part" ;;
    esac
    while read -r family level n p; do
        file="$out/$family-$level-$n-$p.jsonl"
        if [[ -e $file || -e $file.status ]]; then
            git ls-files --error-unmatch -- "$file" "$file.status" > /dev/null
            validate "$family" "$level" "$n" "$p"
            continue
        fi
        if (( SECONDS+3500 > limit_s )); then echo "reservation boundary $batch"; exit 75; fi
        test "$(git -C "$root" rev-parse HEAD)" = "$pin"
        awk '/MemAvailable/ {exit ($2<3145728)}' /proc/meminfo
        part="$family-${level,,}-$n-$p"
        echo "starting $part"
        rc=0
        "$py" -B -u probes/H1/axis.py run "$family" "$level" "$n" "$p" </dev/null &
        child=$!
        begin=$SECONDS
        while kill -0 "$child" 2>/dev/null; do
            if (( SECONDS-begin >= 1650 )) && [[ -s $file ]]; then
                snap="$out/inflight/$part-$SECONDS.jsonl"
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
            save_part "$part" "$file.status"
            exit 66
        fi
        save_part "$part" "$file" "$file.status"
        test -z "$(git -C "$root" status --porcelain)"
        case "$rc" in
            0|75) validate "$family" "$level" "$n" "$p" ;;
            *) exit "$rc" ;;
        esac
    done < "$listing"
done
