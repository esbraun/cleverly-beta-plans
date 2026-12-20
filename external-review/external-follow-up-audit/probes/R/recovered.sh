#!/bin/bash
# Source only inside briefs/short.sh on a fresh worker.
set -euo pipefail
[[ $job =~ ^recovered-[a-z0-9-]+$ ]] || exit 64
assign=$3
choice='(slots|labels|nan|reach|levels|atoms|shift|roles|att|ids|bands|trial|point|keys|regime)'
pattern="^$choice(,$choice)*$"
[[ $assign =~ $pattern ]] || exit 64
archive="$HOME/recovered"
out=runs/R-recovered
mkdir "$archive"
mkdir -p "$out"
declare -A rev=(
    [146]=81584c74933f4fd95ac02c747edf2aa71f974aee
    [147]="$2"
    [149]=0a412a3dced8ba48658e626f62f644ae997dea26
    [154]=880616fc8e7a652db32836902ae1c9bfd5c7a03b
    [155]=deb020c5374078171ab786c46465987ce01db3ba
)
declare -A src=(
    [slots]=146/p01_learner_contract [labels]=146/p04_super_learner
    [nan]=146/p07_glm_screen [reach]=146/p09_label_coding_reach [levels]=146/p12_two_of_k_levels
    [atoms]=146/p13_atom_density_swap [shift]=146/p14_atom_density_public
    [roles]=147/p09_dropped_roles [att]=147/p11_ctmle_default [ids]=147/p19_clusters_levels
    [bands]=149/p03_bands [trial]=154/p04_atmle_surface
    [point]=155/p10_labels [keys]=155/p10b_key_gaps [regime]=155/p11_regimen
)
declare -A cap=(
    [slots]=180 [labels]=120 [nan]=120 [reach]=180 [levels]=180 [atoms]=240 [shift]=540
    [roles]=120 [att]=240 [ids]=120 [bands]=240 [trial]=360
    [point]=360 [keys]=540 [regime]=720
)
for task in slots labels nan reach levels atoms shift roles att ids bands trial point keys regime; do
    if [[ ,$assign, != *",$task,"* ]]; then continue; fi
    if (( SECONDS + cap[$task] + 180 >= 6750 )); then exit 75; fi
    row=${src[$task]%/*}
    stem=${src[$task]#*/}
    sha=${rev[$row]}
    if [[ $row == 147 ]]; then
        dir=external-review/library-audit-2026-12-06/evidence/X147/probes
        timeout -k 5 60 git show "$sha:$dir/_common.py" > "$archive/_common.py"
    else
        dir=rows/X$row/probes
        if [[ ! -e $archive/$row.ready ]]; then
            timeout -k 5 90 git fetch -q --depth 1 --filter=blob:none origin "$sha"
            touch "$archive/$row.ready"
        fi
    fi
    timeout -k 5 60 git show "$sha:$dir/$stem.py" > "$archive/$task.py"
    # The driver checks the exact Git blob IDs before importing or selecting any lines.
    one "rec-$task" "$out/$task" "${cap[$task]}" -I probes/R/recovered.py "$task" "$archive" "$sha"
    test -z "$(git -C "$root" status --porcelain)"
done
