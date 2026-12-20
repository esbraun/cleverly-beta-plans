#!/bin/bash
# Sourced from briefs/short.sh only.
set -euo pipefail
[[ $job =~ ^long-[a-z0-9-]+$ ]] || exit 64
assign=$3
choice='(categories|views|separate|hazard|classes|trim|identity|bca|blip|control|placebo|keys)'
pattern="^$choice(,$choice)*$"
[[ $assign =~ $pattern ]] || exit 64
archive="$HOME/long"
out=runs/R-long
mkdir "$archive"
mkdir -p "$out"
declare -A rev=(
    [163]=cf4ad48e9469d3e993e39036222e8761661f31dc
    [164]=778d1171348a096761655f646b39b4fef8f806c3
    [168]=0ed75c51d1d27b74b0b06a0543b97e23aa337f09
    [170]=3b49d2bad7b3adad1c8da6cda6f9cab484b20eb9
    [172]=366f4a39b79badc6b0116e4f7b9329a54612e68a
    [retained]="$2" [lib]="$pin"
)
declare -A cap=(
    [categories]=300 [views]=300 [separate]=360 [hazard]=360
    [classes]=420 [trim]=780 [identity]=420 [bca]=780
    [blip]=240 [control]=360 [placebo]=240 [keys]=90
)

long_source() {
    local row=$1 path=$2 dir=. sha=${rev[$1]} name=${2##*/}
    if [[ -e $archive/$name ]]; then return 0; fi
    case "$row" in
        lib) dir=$root ;;
        retained) path=external-review/library-audit-2026-12-06/$path ;;
        *)
            path=rows/X$row/$path
            if [[ ! -e $archive/$row.ready ]]; then
                timeout -k 5 90 git fetch -q --depth 1 --filter=blob:none origin "$sha"
                touch "$archive/$row.ready"
            fi ;;
    esac
    timeout -k 5 60 git -C "$dir" show "$sha:$path" > "$archive/$name"
}

for task in categories views separate hazard classes trim identity bca blip control placebo keys; do
    if [[ ,$assign, != *",$task,"* ]]; then continue; fi
    if (( SECONDS + cap[$task] + 600 >= 6750 )); then exit 75; fi
    case "$task" in
        categories)
            long_source retained findings/X163-F1.md
            for stem in p05_edges r12_categorical_ints p02_panel; do long_source 163 probes/$stem.py; done ;;
        views)
            for stem in p10_views p18_backends; do long_source retained evidence/X168/probes/$stem.py; done
            long_source 170 probes/p02_edges.py
            long_source 170 probes/law.py ;;
        separate)
            long_source 163 probes/r06_separation.py
            long_source 163 probes/r07_point_separation.py ;;
        hazard)
            long_source retained evidence/X168/probes/p03_sep.py
            long_source 168 probes/p04_point_sep.py ;;
        classes)
            long_source retained findings/X163-F7.md
            long_source retained findings/X163-F8.md
            long_source 163 probes/p05_edges.py
            long_source lib tests/unit/test_longitudinal_classifier_outcome.py ;;
        trim|identity|bca)
            long_source lib tests/discrete_law_longitudinal_horizon.py
            long_source lib tests/longitudinal_horizon_plans.py
            case "$task" in
                trim) long_source 164 probes/p01_fast_bootstrap.py ;;
                identity)
                    long_source 164 probes/q01_fast_path_options.py
                    long_source 164 probes/q02_step_bound_identity.py ;;
                bca) long_source 164 probes/q04_step_bound_bca.py ;;
            esac ;;
        blip) long_source retained evidence/X165/probes/p04_blip_basics.py ;;
        control) long_source 172 repros/f1_nco_classifier.py ;;
        placebo) long_source 172 repros/f2_case_control_placebo.py ;;
        keys) long_source 172 probes/p15_checkpoint_series_key.py ;;
    esac
    if (( SECONDS + cap[$task] + 180 >= 6750 )); then exit 75; fi
    one "long-$task" "$out/$task" "${cap[$task]}" -I probes/R/long.py "$task" "$archive" "$2"
    test -z "$(git -C "$root" status --porcelain)"
done
