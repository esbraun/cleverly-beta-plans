#!/bin/bash
# Read-only historical witnesses on fresh dedicated workers via short.sh.
set -euo pipefail
[[ $job =~ ^historical-[a-z0-9-]+$ ]] || exit 64
out=runs/R-fixed
mkdir -p "$out"
assign=$3
[[ $assign =~ ^(f2|f11|f12|p(07|09|16)v?|quick|map|shift|bins20|insample|classifier)(,(f2|f11|f12|p(07|09|16)v?|quick|map|shift|bins20|insample|classifier))*$ ]] || exit 64
declare -A blobs=([f2]=228b2817a3107834735cc4726b60dd3ba2211c8d [f11]=63246c59e4aa2315c2744d8ee7f75592ac2ba089 [f12]=e982d351921622d394796b008e92c7c5a71db6a0)
declare -A orig=([f2]=probes/p09_replicate_type_mismatch.py [f11]=review-probes/keep.py [f12]=review-probes/tpw.py)
old=e2b419737f913130ea5f384d7ad322b08d76e279
archive="$HOME/x152"
declare -A extensions=([p07]=p07_ey_obs_fits [p09]=p09_cde_level_coding [p16]=p16_arm_without_respondent)
if [[ ,$assign, == *,p* ]]; then
    mkdir "$archive"
    git fetch -q --depth 1 --filter=blob:none origin "$old"
    for file in _law "${extensions[@]}"; do
        git show "$old:rows/X152/probes/$file.py" > "$archive/$file.py"
        test "$(git hash-object --no-filters "$archive/$file.py")" = "$(git rev-parse "$old:rows/X152/probes/$file.py")"
    done
fi
for task in f2 f11 f12 p07 p07v p09 p09v p16 p16v quick map shift bins20 insample classifier; do
    if [[ ,$assign, != *",$task,"* ]]; then continue; fi
    case "$task" in
        p*v)
            if (( SECONDS+360>=6750 )); then exit 75; fi
            PYTHONPATH="$archive" one "$task" "$out/$task" 360 probes/R/extension_variants.py "${task%v}" ;;
        p*)
            if (( SECONDS+360>=6750 )); then exit 75; fi
            one "$task" "$out/$task" 360 "$archive/${extensions[$task]}.py" ;;
        f*)
            file="$HOME/$task.py"
            git show "HEAD:rows/X151/${orig[$task]}" > "$file"
            test "$(git hash-object --no-filters "$file")" = "${blobs[$task]}"
            one "$task" "$out/$task" 480 probes/R/replicate_variants.py "$task" "$file" ;;
        *)
            timecap=1800
            if [[ $task == quick ]]; then timecap=420; fi
            if (( SECONDS+timecap>=6750 )); then echo "reservation boundary $task"; exit 75; fi
            one "$task" "$out/$task" "$timecap" probes/R/primary_policy.py "$task" ;;
    esac
    test -z "$(git -C "$root" status --porcelain)"
done
