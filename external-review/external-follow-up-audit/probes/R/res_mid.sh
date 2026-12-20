#!/bin/bash
# Source from briefs/short.sh. One frozen group per disposable worker.
set -euo pipefail
[[ $job =~ ^rmid-(fixed|choice|panel|deep|cat|hazard|walk|visits)-[a-z0-9]+$ ]] || exit 64
group=${BASH_REMATCH[1]}
assign=$3
out=runs/R-res-mid
archive=$HOME/res-mid
mkdir "$archive" "$archive/lib" "$archive/lib/harness"
mkdir -p "$out"
test -f probes/R/res_mid.py
test -f probes/R/res_mid_fixed.py
test -f probes/R/res_mid_routes.py

declare -A cap=()
order=()
lease=3300
case $group in
    fixed) cells="gf5:330 gf3:240 glm:240 logistic:240 drift20:480 drift25:540"; lease=6750 ;;
    choice) cells="search:90 g10:90 g30:150 g100:270 h10:1150 h5:1000"; lease=6750 ;;
    panel) cells="sdr:120 end:120 snmm5:150 snmm3:120 blip5:300 blip3:210 learned2:120 learned3:150 ipw5:900 ipw3:720"; lease=6750 ;;
    deep) cells="guard:180 admit:150 trace:210 deep1:180 deep4:180" ;;
    cat) cells="default:90 cheap:90 cat1:600 cat4:600" ;;
    hazard) cells="tiny8:90 node8:90 pool8:330 nodefit8:330 hazard:150 pooled:150 iter:150 iterpool:150 dr20:180 dr25:210"; lease=6750 ;;
    walk) cells="grid:90 binned:90 exact10:660 budget10:660 tied10:480"; lease=6750 ;;
    visits) cells="ctprice:150 dayprice:150 ct500:150 day500:210 low500:180 ct1000:300 day1000:240 nu100:990 nu50:840"; lease=6750 ;;
esac
for item in $cells; do
    task=${item%:*}
    cap[$task]=${item#*:}
    if [[ $assign == all || ,$assign, == *",$task,"* ]]; then order+=("$task"); fi
done
[[ $assign == all || $assign == "$(IFS=,; echo "${order[*]}")" ]] && (( ${#order[@]} )) || exit 64
for task in "${order[@]}"; do
    test -z "$(find "$out" -name "$task.*" -print -quit)"
done
(( SECONDS + 600 < lease )) || exit 75

declare -A rev=(
    [E]=1ca15c3b195c08bf4dbd2c10f4dee542cc291330
    [163]=cf4ad48e9469d3e993e39036222e8761661f31dc
    [164]=778d1171348a096761655f646b39b4fef8f806c3
    [167]=a1ec91c863147bcce9f325903dde37f98fe37710
    [169]=579b79c8eb1e24bb0e1f2115a9c87e05c73381c0
    [170]=3b49d2bad7b3adad1c8da6cda6f9cab484b20eb9
    [171]=6be4b1c572abcf3934aeef1783d6c581fbd01fdf
)
mid_blob() {
    local row=$1 path=$2 blob=$3 target=$4 sha
    sha=${rev[$row]}
    if [[ ! -e $archive/$row.ready ]]; then
        timeout -k 5 75 git fetch -q --depth 1 --filter=blob:none origin "$sha"
        touch "$archive/$row.ready"
    fi
    if [[ $target == harness/* ]]; then target=lib/$target; fi
    timeout -k 5 45 git show "$sha:$path" > "$archive/$target"
    test -s "$archive/$target"
    test "$(git hash-object --no-filters "$archive/$target")" = "$blob"
    echo "$sha $blob $path $target" >> "$archive/sources"
}
audit=external-review/library-audit-2026-12-06
mid_blob E "$audit/harness/__init__.py" 2ce249a806394ba2b076c2ee356b1b1232320d74 harness/__init__.py
mid_blob E "$audit/harness/data.py" 004dd2ce8158eb89e95024d7553e4c9f62f179c1 harness/data.py
mid_blob E "$audit/harness/learners.py" 181d06b7af1f27d0e1655ef7ea2d40f71a145a49 harness/learners.py
mid_blob E "$audit/harness/routes.py" 5f389ec287535b66e679e090c0fdc1f21452b0fe harness/routes.py
case $group in
    fixed)
        test -s "$root/tests/studies/longitudinal_mtp_common.py"
        mid_blob E "$audit/evidence/X166/probes/scale/p11_gformula_memory.py" 323b944a107a7270eb657c31f710e4a917bb6f18 gf.py
        mid_blob E "$audit/evidence/X166/probes/p14_mtp_memory_guard.py" 9aa808027791d1079f0395de1cc4b12f4ef3f131 mtp.py
        mid_blob E "$audit/evidence/X168/probes/p22_drift_memory.py" 6d577ea1694abd5ef58cf32f4d8d326cf5c3e60a drift.py ;;
    choice)
        mid_blob 169 rows/X169/probes/p01_cost.py c7dcf1767bbe59cadba55a9a5cdba9e3d6064780 cost.py
        mid_blob 169 rows/X169/probes/p04_g2_memory.py 9be3892c23ff11008b06a987c51771e9e48eb13a g2.py ;;
    panel)
        mid_blob 164 rows/X164/probes/sdr_route.py e39216f0e323556c197b86b4900d77d93f415a81 sdr.py
        mid_blob E "$audit/evidence/X165/scale/run_r0.sh" a7261940c8f9f0515d2508ced49480e76f2f332c inputs.sh
        mid_blob E "$audit/evidence/X165/probes/x165_routes.py" 04034104e7c141810a57854c46a1d38715ddd95d panel.py
        mid_blob E "$audit/evidence/X166/probes/scale/baseline_route.py" ef157bd4d6b3ec55458cd6bf6997313c344714ff ipw.py ;;
    deep)
        mid_blob 167 rows/X167/probes/p07_memory_guard.py 5dac078b90962aabf3a5d57f92354b57312da670 guard.py
        mid_blob 167 rows/X167/probes/p06_memory_trace.py 312fd49c843c4b1a1d7207bb9a4fc0e56a2fab9f trace.py
        mid_blob 167 rows/X167/probes/deep_route.py 9d1a5b43b9e69cf6f1f4c1f73e1b478cf6fb9518 deep.py
        mid_blob 167 rows/X167/scale/njobs1-n3000.spec.json 0de832ab5b433b33b469ccd97eec9bdedb14f83d deep1.json
        mid_blob 167 rows/X167/scale/njobs4-n3000.spec.json 4a53195784f32caa62e3454bd1af43467ad35a73 deep4.json
        timeout -k 5 420 uv pip install -p "$py" 'torch>=2.2' --index-url https://download.pytorch.org/whl/cpu ;;
    cat)
        mid_blob 163 rows/X163/probes/ltmle_route.py f6b44cc1702cf5fffd302b308c2b55ce7a024634 long.py
        mid_blob E rows/X137/X163-scale/ltmle_route.py f6b44cc1702cf5fffd302b308c2b55ce7a024634 duplicate.py ;;
    hazard)
        mid_blob E "$audit/evidence/X168/probes/survival_route.py" b6a64e1f98887520ef7a70c760b6681c8c2ae05d survival.py ;;
    walk)
        mid_blob 170 rows/X170/probes/scale/x170_route.py 9b20eaa4244a9ca045f571afb6b1de1a27bd1d3f point.py ;;
    visits)
        test -s "$root/tests/parallel.py"
        test -s "$root/tests/studies/continuous_time_longitudinal.py"
        test -s "$root/tests/studies/continuous_time_longitudinal_law.py"
        mid_blob 171 rows/X171/probes/p09_scale_cell.py 45976550cbd529c8b10aa0953ae93aea44475391 visits.py
        mid_blob 171 rows/X171/probes/p14_nuisance_phase.py 59e0ce4e5ba1ba76815e890cbb76cb3db5a1d534 nuisance.py ;;
esac
# No library writes. This path is also needed when a job worker unpickles a harness learner.
export PYTHONPATH="$archive/lib:$root"
for task in "check-$job" "${order[@]}"; do
    limit=${cap[$task]:-90}
    (( SECONDS + limit + 180 < lease )) || exit 75
    test "$(git -C "$root" rev-parse HEAD)" = "$pin"
    test -z "$(git -C "$root" status --porcelain)"
    awk '/MemAvailable/ {ok=($2>=25165824)} END {exit !ok}' /proc/meminfo || exit 77
    one "mid-$task" "$out/$task" "$limit" -I probes/R/res_mid.py "$group" "$task" "$archive" "$root"
    test "$(cat "$out/$task.status")" = 0
    grep -Fq "finished $task" "$out/$task.jsonl"
    test -z "$(git -C "$root" status --porcelain)"
done
