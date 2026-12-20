#!/bin/bash
# Source only from briefs/short.sh. Git fetches supply historical *plans* inputs.
set -euo pipefail
[[ $job =~ ^policy-[a-z0-9-]+$ ]] || exit 64
assign=$3
choice='(dosemsm|floor|ep|schedule|collision|withheld|frozen|derived|positivity)'
pattern="^$choice(,$choice)*$"
[[ $assign =~ $pattern ]] || exit 64
archive="$HOME/policy"
out=runs/R-policy
mkdir "$archive"
mkdir -p "$out"
declare -A rev=(
    [158]="$2" [harness]="$2"
    [159]=42bd97e279ee541610e2651f2a07c89757e949d7
    [161]=ae78ed630063842123e283504b3d272c70344c41
    [162]=90e70df234a0fdeb70d743d284a6d1c542a491e0
)
declare -A cap=(
    [dosemsm]=720 [floor]=540 [ep]=300 [schedule]=300 [collision]=180
    [withheld]=600 [frozen]=420 [derived]=420 [positivity]=420
)

policy_source() {
    local row=$1 stem=$2 dir sha=${rev[$1]}
    if [[ -e $archive/$stem.py ]]; then return 0; fi
    case "$row" in
        158) dir=external-review/library-audit-2026-12-06/evidence/X158/probes ;;
        harness) dir=external-review/library-audit-2026-12-06/harness ;;
        *)
            dir=rows/X$row/probes
            if [[ ! -e $archive/$row.ready ]]; then
                timeout -k 5 90 git fetch -q --depth 1 --filter=blob:none origin "$sha"
                touch "$archive/$row.ready"
            fi
            ;;
    esac
    timeout -k 5 60 git show "$sha:$dir/$stem.py" > "$archive/$stem.py"
}

for task in dosemsm floor ep schedule collision withheld frozen derived positivity; do
    if [[ ,$assign, != *",$task,"* ]]; then continue; fi
    if (( SECONDS + cap[$task] + 600 >= 6750 )); then exit 75; fi
    case "$task" in
        dosemsm)
            policy_source 158 p10_labels
            for law in stratified_law stratified_alternating_law; do
                timeout -k 5 60 git -C "$root" show "$pin:tests/studies/$law.py" > "$archive/$law.py"
            done ;;
        floor) policy_source 158 common; policy_source 158 p15_floor ;;
        ep) policy_source 159 _law; policy_source 159 p04_ep_labels ;;
        schedule) policy_source 159 _law; policy_source 159 p13_schedule_label ;;
        collision) policy_source 159 p14_duplicate_terms ;;
        withheld)
            for part in learners data fuzzer; do policy_source harness "$part"; done
            policy_source 159 _law ;;
        frozen) policy_source 161 base; policy_source 161 p11_frozen ;;
        derived) policy_source 162 p02_labels ;;
        positivity) policy_source 162 p08_positivity ;;
    esac
    if (( SECONDS + cap[$task] + 180 >= 6750 )); then exit 75; fi
    one "policy-$task" "$out/$task" "${cap[$task]}" -I probes/R/policy.py "$task" "$archive" "$2"
    test -z "$(git -C "$root" status --porcelain)"
done
