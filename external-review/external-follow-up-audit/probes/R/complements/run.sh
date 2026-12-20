#!/bin/bash
# Sourced only by briefs/short.sh after locked installation and environment backup.
set -euo pipefail
[[ $job =~ ^rcomp-[a-z0-9-]+$ && $# == 3 ]] || exit 64
out=runs/R-complements
folder=probes/R/complements
order=(binary point strata offers)
declare -A caps=([binary]=180 [point]=240 [strata]=240 [offers]=660)
selected=$3
if [[ $selected != all ]]; then
    pattern='^(binary|point|strata|offers)(,(binary|point|strata|offers))*$'
    [[ $selected =~ $pattern ]] || exit 64
    IFS=, read -ra names <<< "$selected"
    declare -A requested=()
    for task in "${names[@]}"; do
        [[ -z ${requested[$task]:-} ]] || exit 64
        requested[$task]=1
    done
fi
mkdir -p "$out"
for task in "${order[@]}"; do
    if [[ $selected != all && ,$selected, != *",$task,"* ]]; then continue; fi
    test -f "$folder/$task.py"
    test -z "$(find "$out" -name "$task.*" -print -quit)" || exit 75
done
for task in "${order[@]}"; do
    if [[ $selected != all && ,$selected, != *",$task,"* ]]; then continue; fi
    if (( SECONDS + caps[$task] + 240 >= 3300 )); then exit 75; fi
    test "$(git -C "$root" rev-parse HEAD)" = "$pin"
    test -z "$(git -C "$root" status --porcelain)"
    one "rc-$task" "$out/$task" "${caps[$task]}" -I "$folder/$task.py" "$root"
    test "$(cat "$out/$task.status")" = 0 || exit 75
    grep -Fxq "end $task" "$out/$task.jsonl" || exit 75
    test -z "$(git -C "$root" status --porcelain)"
done
