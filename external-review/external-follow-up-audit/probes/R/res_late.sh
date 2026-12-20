#!/bin/bash
# Sourced on one new GCP worker by briefs/short.sh after the environment backup.
set -euo pipefail
[[ $job =~ ^res-late-[a-z0-9-]+$ ]] || exit 64
out=runs/R-res-late
stage=$HOME/r-late
mkdir -p "$out"
mkdir "$stage" "$stage/harness"
declare -A limits=(
    [control]=45 [dr]=150 [drminus]=120 [drplus]=360
    [pointplan]=120 [point]=240 [swapglm]=120 [swapentry]=120
    [lp100]=90 [lp355]=150 [gamma]=360 [tilt]=120 [complete]=90
    [redraw]=180 [arms]=180 [matched]=120
    [separate]=420 [benchmark]=360 [anchor]=90
    [reassign]=240 [codes]=240 [small]=240
    [five]=360 [three]=300 [trace]=240 [split]=210 [long]=240
)
order=(control dr drminus drplus pointplan point swapglm swapentry lp100 lp355 gamma tilt complete
       redraw arms matched separate benchmark anchor reassign codes small five three trace split long)
selected=$3
[[ $selected =~ ^[a-z0-9]+(,[a-z0-9]+)*$ ]] || exit 64
if [[ $selected != all ]]; then
    IFS=, read -ra tasks <<< "$selected"
    declare -A seen=()
    for name in "${tasks[@]}"; do
        [[ -n ${limits[$name]:-} && -z ${seen[$name]:-} ]] || exit 64
        seen[$name]=1
    done
fi
declare -A rev=(
    [E]=1ca15c3b195c08bf4dbd2c10f4dee542cc291330
    [175]=38b2c9ee0a3216efd9d1e6171be9ecc8c4bf1a51
    [176]=79d694a8330d0dad68c04386e439529fc579a974
    [177]=a353890ec5d720699895c3cfbe6f35e0d0b57b51
    [178]=29284bb4318cf66d9d3ba0c7940e3d4d8c79a401
)
for row in E 175 176 177 178; do
    timeout -k 5 75 git fetch -q --depth 1 --filter=blob:none origin "${rev[$row]}"
done
audit=external-review/library-audit-2026-12-06
test "$(git rev-parse "${rev[E]}:$audit/harness")" = 2808241835cafd6e3df3a1ae3a1b819f316c310c
late_blob() {
    local row=$1 path=$2 blob=$3 file=$4 src
    if [[ $row == E ]]; then src="$audit/$path"; else src="rows/X$row/probes/$path"; fi
    timeout -k 5 45 git show "${rev[$row]}:$src" > "$stage/$file"
    test "$(git hash-object --no-filters "$stage/$file")" = "$blob"
    echo "source ${rev[$row]} $src $blob"
}
late_blob E harness/__init__.py 2ce249a806394ba2b076c2ee356b1b1232320d74 harness/__init__.py
late_blob E harness/data.py 004dd2ce8158eb89e95024d7553e4c9f62f179c1 harness/data.py
late_blob E harness/learners.py 181d06b7af1f27d0e1655ef7ea2d40f71a145a49 harness/learners.py
late_blob E harness/routes.py 5f389ec287535b66e679e090c0fdc1f21452b0fe harness/routes.py
late_blob E harness/compositions.py 6ec14826f4a5f0a2d0bbdf95f89b9b31d27f0b80 harness/compositions.py
late_blob E evidence/X143/x173/refute_route.py 272335b67d49599c963d37f7f10796f406e05eb2 reassign.py
late_blob E evidence/X143/x173/specs/R0-reassign.json 07b1a05f8b8c8890901d89f07c43ea005cfecfdf reassign.json
late_blob 175 p11_calibration_memory.py a772a9af9c76415f52a26acd3ba09e2c99a42bcc separate.py
late_blob 175 scale/sens_route.py dfb434f08970a9cecc58039142b28e4d0e62eacc benchmark.py
late_blob 175 scale/specs/R0-calibration-k1.json 5fd5f0b87004815f14f6264f6e0d5e91fb090820 benchmark.json
late_blob 176 p01_quantile_lp_cost.py af85f134e65ba3f2a619e068216026372ad47909 lp.py
late_blob E evidence/X143/X176-scale/p02_scale.py f61e63c6b23727d54c70596b3d96b51af6c911ff sensitivity.py
late_blob E evidence/X143/X177-probes/p07_redraw_timing.py e29b4d00360a81c0d73f512dfcf967857cd1b1e9 redraw.py
late_blob 177 review1/f4k.py 1e2f8ee387b3b7ae8ce52ff567bb29ee80db8021 arms.py
late_blob 178 p06_drtmle_evalue.py 679d18534f855ff62bd0f3269e9a7170dec7eff5 dr.py
late_blob E evidence/X179/probes/_law.py caa95c687695eb710b1a829f18124d6154f8b6f3 _law.py
late_blob E evidence/X179/probes/p01_learners_cost.py cca7a50f7bdda885a6ee01af0ddd0f7c714c2afa swap.py
late_blob E evidence/X179/probes/p05_memory.py c8be38e41c7470778b19aa0a92994e8c2c59f42f point.py
late_blob E evidence/X179/probes/scale/ltmle_learners_route.py 2b3bd2382cae9fee84a6048bbb778675a432119b five.py
late_blob E evidence/X179/scale/specs/R0-ltmle-history.json c2d6379782125c58f26bbe7bf9b14232ecb59513 five.json
late_blob E evidence/X143/X181-scale/p03_scale.py 4d44d22e13e78673e600f481a0536a3e26b453eb plot.py
late_blob E evidence/X143/X181-scale/p11_balance_time_profile.py 295bf533ebdbd21e796d8b41d2edaa1cbca3f094 trace.py
for task in "${order[@]}"; do
    if [[ $selected != all && ,$selected, != *",$task,"* ]]; then continue; fi
    if (( SECONDS + limits[$task] + 240 >= 6900 )); then exit 75; fi
    test "$(git -C "$root" rev-parse HEAD)" = "$pin"
    one "rl-$task" "$out/$task" "${limits[$task]}" -I probes/R/res_late.py "$task" "$stage"
    test -z "$(git -C "$root" status --porcelain)"
    test "$(cat "$out/$task.status")" = 0 || exit 75
done
