#!/bin/bash
# Source in short.sh, with reviewed R release (main only).
set -euo pipefail
out=runs/R-primary-main
driver=probes/R/primary_main.py
sha=$2
limit_s=$3
[[ $limit_s =~ ^[0-9]+$ ]] && ((limit_s>=3600 && limit_s<=43200)) || exit 65
mkdir -p "$out/logs"
declare -A saved=()
# Restored, already verified files are checked by the driver but never uploaded twice.
if [[ -d $out/main ]]; then
    while read -r file; do saved["$file"]=yes; done < <(find "$out/main" -type f -name '*.json.gz')
fi
snap() {
    local phase=$1 file
    local -a pending=()
    while read -r file; do
        if [[ ! -v "saved[$file]" ]]; then
            saved["$file"]=yes
            pending+=("$file")
        fi
    done < <(find "$out/main/$cell" -type f -name '*.json.gz' | sort)
    if [[ $phase == live ]]; then
        local logcopy="$out/logs/$cell-$start-$seq.txt"
        cp -n "$prefix.log" "$logcopy"
        pending+=("$logcopy")
    else
        pending+=("$prefix.log" "$prefix.status")
        while read -r file; do pending+=("$file"); done < <(find "$out/main/$cell" -type f -name '.pending-*' | sort)
    fi
    if (( ${#pending[@]} )); then
        save_part "r-$cell-$start-$seq-$phase" "${pending[@]}"
        seq=$((seq+1))
    fi
}
stop_child() {
    kill -TERM -- "-$process" 2>/dev/null || true
    sleep 1
    kill -KILL -- "-$process" 2>/dev/null || true
}
run_range() {
    local cell=$1 start=$2 stop=$3 seq=0 rc=0
    local prefix="$out/logs/$cell-$start"
    mkdir -p "$out/main/$cell"
    test ! -e "$prefix.log" && test ! -e "$prefix.status" || exit 79
    test -z "$(git -C "$root" status --porcelain)"
    if ((SECONDS+3500 >= limit_s)); then echo "reservation boundary $cell $start"; exit 75; fi
    awk '/MemAvailable/ {exit ($2<8388608)}' /proc/meminfo
    echo "starting $cell $start $stop"
    setsid timeout --foreground -k 10 3300 "$py" -B -u "$driver" main "$out" "$cell" \
        --plans "$sha" --start "$start" --stop "$stop" > "$prefix.log" 2>"$HOME/$cell-$start.err" &
    process=$!
    trap stop_child EXIT
    local last=$SECONDS checked=$SECONDS peak=0 rss tick
    while kill -0 "$process" 2>/dev/null; do
        rss=$(ps -e -o comm=,rss= | awk '$1 ~ /^python(3(\.13)?)?$/ {s+=$2} END{print s+0}')
        if ((rss>peak)); then peak=$rss; fi
        if ! awk '/MemAvailable/ {exit ($2<3145728)}' /proc/meminfo; then
            stop_child; rc=77; break
        fi
        if grep -qE 'Traceback|BrokenProcessPool' "$HOME/$cell-$start.err"; then
            stop_child; rc=78; break
        fi
        if ((SECONDS-checked>=12)); then
            checked=$SECONDS
            echo "published $cell $start $(find "$out/main/$cell" -type f -name '*.json.gz' | wc -l)"
        fi
        if ((SECONDS-last>=60)); then
            tick=$SECONDS
            snap live
            checked=0
            last=$tick
            if ((SECONDS-tick>45)); then stop_child; rc=76; break; fi
        fi
        sleep 2
    done
    wait "$process" || { local native=$?; if ((rc==0)); then rc=$native; fi; }
    if ((rc!=0)) && kill -0 -- "-$process" 2>/dev/null; then stop_child; fi
    trap - EXIT
    printf '%s\n' "$rc" > "$prefix.status"
    echo "peak_KiB $peak" >> "$prefix.log"
    snap end
    test "$rc" = 0 || exit "$rc"
    "$py" -B -u "$driver" main "$out" "$cell" --plans "$sha" --start "$start" --stop "$stop" --verify
    test -z "$(git -C "$root" status --porcelain)"
}
run_cell() {
    local cell=$1 count=$2 step=$3 start end
    for ((start=0;start<count;start+=step)); do
        end=$((start+step))
        if ((end>count)); then end=$count; fi
        run_range "$cell" "$start" "$end"
    done
    one "r-$cell-summary" "$out/logs/$cell-summary" 600 "$driver" main "$out" "$cell" --plans "$sha" --summary
    test "$(cat "$out/logs/$cell-summary.status")" = 0
}

# One or more consecutive whole cells chosen before launch.
declare -A sizes=([giant90]=12 [giant70]=12 [equal]=20 [mix6att]=24 [mix6]=30
    [mix6no]=30 [mix30]=30 [ct40]=40 [ct100]=30 [att6]=200 [att15]=36
    [tail10]=48 [tail15]=80 [rare]=700 [rare20]=30 [scale]=30 [scaleno]=30 [known]=20)
test "$#" -ge 5
step=$4
[[ $step =~ ^[1-9][0-9]*$ ]] && ((step<=100)) || exit 65
shift 4
for requested in "$@"; do
    [[ $requested =~ ^[a-z0-9]+$ ]] && [[ -v "sizes[$requested]" ]] || exit 65
    run_cell "$requested" "${sizes[$requested]}" "$step"
done
