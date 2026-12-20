#!/bin/bash
# Source inside short.sh. One assigned group on an otherwise idle worker.
set -euo pipefail
if [[ $job == gs ]]; then
    cells=survival
    ranges=(0 7 56 112 168 224 280 336 392 448 500)
else
    test "$job" = gn
    cells=continuous,binary,panel,descriptive,dummy_outcome,simulated_outcome,plasmode,reassignment
    ranges=(0 7 100 200 300 400 500)
fi
test ! -e runs/G-main
mkdir -p runs/G-main
export G_AUDIT_HOLD="$HOME/hold"
test ! -e "$G_AUDIT_HOLD"
trap 'rc=$?; if (( rc != 0 )); then touch "$G_AUDIT_HOLD"; fi' EXIT
out="runs/G-main"
declare -A saved=()
snapshot() {
    local state=$1 f
    local -a files=()
    while read -r f; do
        if [[ ! -v "saved[$f]" ]]; then
            files+=("$f")
            saved["$f"]=yes
        fi
    done < <(find "$out" -type f -name '*.json.gz' | sort)
    if [[ $state != live ]]; then
        files+=("$meta")
        while read -r f; do files+=("$f"); done < <(find "$out" -type f \( -name '*.part' -o -name '*.pending' \) | sort)
    fi
    if (( ${#files[@]} )); then
        save_part "$job-$lo-$seq-$state" "${files[@]}"
        seq=$((seq+1))
    fi
}
for ((r=1; r<${#ranges[@]}; r++)); do
    lo=${ranges[r-1]}
    hi=${ranges[r]}
    if [[ $lo == 7 ]]; then
        echo "awaiting gate $job"
        for _ in {1..180}; do
            if test -e "$HOME/released"; then break; fi
            sleep 5
        done
        test -e "$HOME/released" || exit 75
    fi
    if (( lo >= 100 )) && [[ $job == gn ]]; then cells=${cells/,descriptive/}; fi
    test ! -e "$G_AUDIT_HOLD"
    awk '/MemAvailable/ {exit ($2<8388608)}' /proc/meminfo
    meta="$out/$job-$lo.txt"
    echo "starting $job $lo $hi"
    echo "$job $lo $hi $cells" > "$meta"
    pids=()
    begin=$SECONDS
    seq=0
    last=$SECONDS
    peak=0
    for k in {0..6}; do
        (
            rc=0
            setsid timeout --foreground -k 10 3300 "$py" -u -B probes/G/main.py "$cells" "$lo" "$hi" --shards 7 --shard "$k" || rc=$?
            if (( rc )); then touch "$G_AUDIT_HOLD"; fi
            echo "$rc" > "$HOME/$lo-$k.rc"
        ) > "$HOME/$lo-$k.log" 2>&1 &
        pids+=("$!")
    done
    while [[ $(find "$HOME" -maxdepth 1 -name "$lo-*.rc" | wc -l) -lt 7 ]]; do
        rss=$(ps -e -o comm=,rss= | awk '$1 ~ /^python(3(\.13)?)?$/ {s+=$2} END{print s+0}')
        if (( rss>peak )); then peak=$rss; fi
        if ! awk '/MemAvailable/ {exit ($2<3145728)}' /proc/meminfo; then
            touch "$G_AUDIT_HOLD"
            for pid in "${pids[@]}"; do
                for child in $(pgrep -P "$pid" -x timeout || true); do kill -KILL -- "-$child" || true; done
            done
        fi
        if (( SECONDS-last >= 120 )); then snapshot live; last=$SECONDS; fi
        sleep 1
    done
    wait
    for k in {0..6}; do echo "shard $k exit $(cat "$HOME/$lo-$k.rc")" >> "$meta"; done
    echo "seconds $((SECONDS-begin)) aggregate_peak_KiB $peak" >> "$meta"
    if [[ -e $G_AUDIT_HOLD ]]; then snapshot stopped; exit 1; fi
    snapshot done
    test -z "$(git -C "$root" status --porcelain)"
done
