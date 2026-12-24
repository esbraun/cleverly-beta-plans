#!/usr/bin/env bash
# One released cell per invocation, from a clean plans root.
set -euo pipefail
umask 077
[[ $# == 8 ]] || exit 64
rev=$1 base=$2 candidate=$3 lib=$4 py=$5 out=$6 arm=$7 task=$8
for sha in "$rev" "$base" "$candidate"; do [[ $sha =~ ^[0-9a-f]{40}$ ]]; done
[[ $lib == /* && $py == /* && $out == /* ]]
case $arm in baseline) pin=$base ;; candidate) pin=$candidate ;; *) exit 64 ;; esac
case $task in inter30n10warm) limit=480 ;; linear70n10warm) limit=240 ;; *) exit 64 ;; esac
clean() {
    test "$(git rev-parse HEAD)" = "$rev"
    test -z "$(git status --porcelain)"
    test "$(git -C "$lib" rev-parse HEAD)" = "$pin"
    test -z "$(git -C "$lib" status --porcelain)"
}
clean
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 POLARS_MAX_THREADS=1
mkdir -p "$out"
dir=$out/$arm-$task
mkdir "$dir"
archive=$dir/archive
mkdir "$archive" "$archive/harness"
hist=external-review/library-audit-2026-12-06
declare -A early_rev=(
    [base]=1ca15c3b195c08bf4dbd2c10f4dee542cc291330
    [159]=42bd97e279ee541610e2651f2a07c89757e949d7
    [probe]="$rev"
)
early_source() {
    local sha=${early_rev[$2]} path=$3 name=$4 hash=$5
    timeout -k 5 45 git show "$sha:$path" > "$archive/$name"
    test "$(git hash-object --no-filters "$archive/$name")" = "$hash"
    echo "$sha $path $name $hash" >> "$archive/sources"
}
early_source harness base "$hist/harness/__init__.py" harness/__init__.py 2ce249a806394ba2b076c2ee356b1b1232320d74
early_source harness base "$hist/harness/data.py" harness/data.py 004dd2ce8158eb89e95024d7553e4c9f62f179c1
early_source harness base "$hist/harness/learners.py" harness/learners.py 181d06b7af1f27d0e1655ef7ea2d40f71a145a49
early_source harness base "$hist/harness/routes.py" harness/routes.py 5f389ec287535b66e679e090c0fdc1f21452b0fe
early_source 159 159 rows/X159/probes/routes.py projection.py 8aea831a3708e9801f1c27842df9f5bc772c677a
early_source 159 159 rows/X159/scale/proj-inter30-R0.json inter30 5ba249330d64c6101c8f723e7eab74d2f2193cf5
early_source 159 159 rows/X159/scale/proj-inter70-R0.json inter70 cd884144a0c43fd13162b718cb5c2114cbc51226
early_source harness probe external-review/external-follow-up-audit/probes/R/res_early.py probe.py 5c192632d6a926df89b5b25d5637b4f57e446bb8
awk '/^MemAvailable:/ {ok=$2>=26214400} END {exit !ok}' /proc/meminfo || exit 77
setsid /usr/bin/time -v -o "$dir/time" timeout --foreground -k 10 "$limit" \
    "$py" -I -B -u rows/X299/replay.py run "$rev" "$base" "$candidate" "$out" "$arm" "$task" "$lib" \
    > "$dir/events.jsonl" 2> "$dir/stderr" &
child=$!
rc=0
while kill -0 "$child" 2>/dev/null; do
    if ! awk '/^MemAvailable:/ {ok=$2>=3145728} END {exit !ok}' /proc/meminfo; then
        kill -KILL -- "-$child" || true
        rc=77
        break
    fi
    sleep 0.25
done
wait "$child" || { code=$?; if [[ $rc == 0 ]]; then rc=$code; fi; }
if kill -0 -- "-$child" 2>/dev/null; then
    kill -KILL -- "-$child" || true
    if [[ $rc == 0 ]]; then rc=78; fi
fi
echo "$rc" > "$dir/status"
((rc == 0)) || exit "$rc"
clean
"$py" -I -B rows/X299/replay.py check "$rev" "$base" "$candidate" "$out" "$arm" "$task"
