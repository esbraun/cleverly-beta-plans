#!/bin/bash
# Source only via short.sh. One fresh private GCP worker per reviewed assignment.
set -euo pipefail
[[ $job =~ ^res-early-[a-z0-9-]+$ && $# -ge 3 && $# -le 4 ]] || exit 64
group=$3
subset=${4:-all}
archive=$HOME/res-early
out=runs/R-res-early
mkdir "$archive" "$archive/harness"
mkdir -p "$out"
driver=probes/R/res_early.py
"$py" -I "$driver" manifest "$group" "$subset" > "$archive/tasks"
test -s "$archive/tasks"
declare -A early_rev=(
    [base]=1ca15c3b195c08bf4dbd2c10f4dee542cc291330
    [142]=e1bc7d417b8c7ab3fcac0dd10cd060809bebd1bf
    [153]=60939826475143c485255da6332b1eeef252d1ea
    [154]=880616fc8e7a652db32836902ae1c9bfd5c7a03b
    [155]=deb020c5374078171ab786c46465987ce01db3ba
    [157]=91ae30153a9cf41ca9b97fb9d60c9f5478e7baa7
    [159]=42bd97e279ee541610e2651f2a07c89757e949d7
    [161]=ae78ed630063842123e283504b3d272c70344c41
)
hist=external-review/library-audit-2026-12-06
early_source() {
    local family=$1 rev=$2 path=$3 name=$4 hash=$5 sha
    if [[ $family != harness ]] && ! grep -q " $family$" "$archive/tasks"; then return; fi
    sha=${early_rev[$rev]}
    if [[ ! -e $archive/$rev.ready ]]; then
        timeout -k 5 75 git fetch -q --depth 1 --filter=blob:none origin "$sha"
        touch "$archive/$rev.ready"
    fi
    timeout -k 5 45 git show "$sha:$path" > "$archive/$name"
    test "$(git hash-object --no-filters "$archive/$name")" = "$hash"
    echo "$sha $path $name $hash" >> "$archive/sources"
}
early_source harness base "$hist/harness/__init__.py" harness/__init__.py 2ce249a806394ba2b076c2ee356b1b1232320d74
early_source harness base "$hist/harness/data.py" harness/data.py 004dd2ce8158eb89e95024d7553e4c9f62f179c1
early_source harness base "$hist/harness/learners.py" harness/learners.py 181d06b7af1f27d0e1655ef7ea2d40f71a145a49
early_source harness base "$hist/harness/routes.py" harness/routes.py 5f389ec287535b66e679e090c0fdc1f21452b0fe
e=$hist/evidence/X136
early_source 150 base "$e/X150-scale/R1-jobs4-ate.json" cat 2da621fc92a5c360d2b738f9f518e41f1bfc8127
early_source 160 base "$e/X160-scale/R0-rank100.json" rank 362a0caf4f757bd46e562566c85d8de3ebfdae50
early_source 160 base "$e/X160-scale/x160_routes.py" ranking.py e063aac12c1a4553ea19891d85b82753845940e9
early_source 162 base "$e/X162-scale/mediation_route.py" mediation.py 989e9eb010a26b5634073e52a2caf31d35629e9d
early_source 153 153 rows/X153/probes/p06_greedy_cache.py cache 888d815e0fb775aef181b14a6620ca6a2b0ab9e6
early_source 153 153 rows/X153/probes/p10_memory_attribution.py paths 1ef770ff98bdd32094292b3295594532b256c389
early_source 153 153 rows/X153/probes/scale/plan_counts.py counts 432ca28c55432af197bc218f0af8db120c5e9c1d
early_source 153 153 rows/X153/probes/scale/x153_route.py x153_route.py a86e4281b39552df3a968f37074aa8da2e3cb277
early_source 153 153 rows/X153/probes/scale/specs/R0-greedy-insample.json greedy 94bfb3bd399651fee54142736f30da64120e59fa
early_source 153 153 rows/X153/probes/scale/specs/R0-ordered.json ordered 9f0fee1fce1bc710201fe9a87ebbe78169434c56
early_source 154 154 rows/X154/probes/routes_x154.py trial.py 763961c0f4e95aed4aa24a93921a65f805254569
early_source 154 154 rows/X154/results/atmle-n1000-p20-L0.spec.json solver 4ff2d2e83881c77d5963326233280b0daf672669
early_source 154 154 rows/X154/results/atmle-n10k-p100-L0.spec.json wide e02df6444e38caed0f712cfe59304e6ba752d726
early_source 155 155 rows/X155/probes/p01_long_oom.py regime efbe4fc92fde986c336e3349bffd39b7eabd18c7
early_source 155 155 rows/X155/probes/p02_user_dictionary_size.py tensor 5eeed5ddc882154e878af254d0256317f53999e2
early_source 155 155 rows/X155/probes/route_riesz.py riesz.py 663bff1555e93ac3896bb5c0642778a8acb6351a
early_source 157 157 rows/X157/probes/ipsi_route.py ipsi.py f1b2995c591c2ea9be57e1c2d115d29e989e7b34
early_source 157 157 rows/X157/scale/guard_default.spec.json default 0ff94acfb31d5d0300af652c749ebd57de290ce8
early_source 157 157 rows/X157/scale/guard_15.spec.json g15 6568b289aee907c77aba5ca7bbddb75e7bccb6bc
early_source 157 157 rows/X157/scale/guard_30.spec.json g30 fd508ea139bf6f9de268ea5866174db9ab8c8454
dose=rows/X142/X158-scale
early_source 158 142 "$dose/dose_routes.py" dose.py a3122e9a7b118e643d848e15c270479657e8c23d
early_source 158 142 "$dose/specs/R0-curve-direct-b17-mem.json" direct17 a19c5d120f6c1737244923b423872a5e77431754
early_source 158 142 "$dose/specs/R0-curve-direct-mem.json" direct 6cdc2a00e054be6ea3547c505a1810a01564dbe1
early_source 158 142 "$dose/specs/R0-curve-mem.json" curve eef63a695f79960ec23fd4d12a10cccb584f0a6e
early_source 158 142 "$dose/specs/R0-curve-b17-mem.json" curve17 da057eb66a8131d863680d06c35d78d986d72609
early_source 158 142 "$dose/specs/R0-msm-mem.json" msm 5c241bfa18e781c3eeed6a610e48a62a4e7f5638
early_source 159 159 rows/X159/probes/routes.py projection.py 8aea831a3708e9801f1c27842df9f5bc772c677a
early_source 159 159 rows/X159/scale/proj-inter30-R0.json inter30 5ba249330d64c6101c8f723e7eab74d2f2193cf5
early_source 159 159 rows/X159/scale/proj-inter70-R0.json inter70 cd884144a0c43fd13162b718cb5c2114cbc51226
early_source 161 161 rows/X161/probes/rule_routes.py learned.py c5e3dc3f9ab3a243f73e7463da803cd5ae1dab12
early_source 161 161 rows/X161/scale/specs/L0-plugin-n300k.json plugin 88a5146d318a47b6c498d20cfbf00b0b71e8fdd1
early_source 161 161 rows/X161/scale/specs/L0-ate-n300k.json ate 1d232a703dbaf348c5c74ab7a6227f62baafde4a
cat "$archive/sources" "$archive/tasks"
while read -r task limit family; do
    (( SECONDS + limit + 240 < 3300 )) || exit 75
    test "$(git -C "$root" rev-parse HEAD)" = "$pin"
    test -z "$(git -C "$root" status --porcelain)"
    awk '/MemAvailable/ {exit ($2<26214400)}' /proc/meminfo || exit 77
    one "re-$task" "$out/$task" "$limit" -I "$driver" "$task" "$group" "$archive"
    test "$(cat "$out/$task.status")" = 0 || exit 75
    grep -q '"stage": "finished"' "$out/$task.jsonl" || exit 75
    test -z "$(git -C "$root" status --porcelain)"
done < "$archive/tasks"
