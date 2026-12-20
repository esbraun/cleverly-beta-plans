#!/bin/bash
# Sourced by briefs/short.sh on a fresh audit worker.
set -euo pipefail
[[ $job =~ ^finalslice-[a-z0-9-]+$ ]] || exit 64
assign=$3
choice='(bands|gamma|tips|cache|units|propensity|missing|walk|clusters|assessment)'
pattern="^$choice(,$choice)*$"
[[ $assign =~ $pattern ]] || exit 64
archive="$HOME/final-slice"
out=runs/R-final-slice
mkdir "$archive"
mkdir -p "$out"
declare -A rev=(
    [164]=778d1171348a096761655f646b39b4fef8f806c3
    [173]=c2f65223e88a6a70b074d8bd9080079d46a881ed
    [176]=79d694a8330d0dad68c04386e439529fc579a974
    [178]=29284bb4318cf66d9d3ba0c7940e3d4d8c79a401
    [retained]="$2" [lib]="$pin"
)
declare -A cap=(
    [bands]=480 [gamma]=900 [tips]=600 [cache]=300 [units]=480
    [propensity]=300 [missing]=300 [walk]=420 [clusters]=360 [assessment]=420
)

slice_source() {
    local row=$1 path=$2 dir=. sha=${rev[$1]} name=${2##*/}
    if [[ -e $archive/$name ]]; then return 0; fi
    case "$row" in
        lib) dir=$root ;;
        retained) path=external-review/library-audit-2026-12-06/$path ;;
        *)
            path=rows/X$row/probes/$path
            if [[ ! -e $archive/$row.ready ]]; then
                timeout -k 5 90 git fetch -q --depth 1 --filter=blob:none origin "$sha"
                touch "$archive/$row.ready"
            fi ;;
    esac
    timeout -k 5 60 git -C "$dir" show "$sha:$path" > "$archive/$name"
}

for task in bands gamma tips cache units propensity missing walk clusters assessment; do
    if [[ ,$assign, != *",$task,"* ]]; then continue; fi
    if (( SECONDS + cap[$task] + 600 >= 6750 )); then exit 75; fi
    case "$task" in
        bands)
            slice_source 173 _law.py
            slice_source 173 p06_bands_edges.py ;;
        gamma) slice_source 176 p06_sh_license_gamma.py ;;
        tips) slice_source 176 p11_tipping_ratio_null.py ;;
        cache) slice_source 178 p04_cache_key_collision.py ;;
        units)
            for stem in p01_score_units p02_score_units_witness p12_score_units_drtmle p13_score_false_failure; do
                slice_source 178 "$stem.py"
            done ;;
        propensity) slice_source retained evidence/X182/probes/p12_g_bounds_label.py ;;
        missing) slice_source retained evidence/X182/probes/p15_nuisance_bound_label.py ;;
        walk)
            slice_source 164 q03_step_bound_labels.py
            slice_source lib tests/discrete_law_longitudinal_horizon.py
            slice_source lib tests/longitudinal_horizon_plans.py ;;
        clusters|assessment)
            if [[ $task == clusters ]]; then
                slice_source retained findings/X182-F13.md
            else
                slice_source retained findings/X182-F18.md
            fi
            slice_source lib tests/studies/support_cases.py ;;
    esac
    if (( SECONDS + cap[$task] + 180 >= 6750 )); then exit 75; fi
    one "finalslice-$task" "$out/$task" "${cap[$task]}" -I probes/R/final_slice.py "$task" "$archive" "$2"
    test -z "$(git -C "$root" status --porcelain)"
done
