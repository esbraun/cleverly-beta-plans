#!/bin/bash
# Sourced by briefs/short.sh on a fresh worker.
set -euo pipefail
[[ $job =~ ^rsearch-[a-z0-9-]+$ ]] || exit 64
case "$3" in
    both) arms=(greedy ordered) ;;
    greedy|ordered) arms=("$3") ;;
    *) exit 64 ;;
esac
out=runs/R-search-warning
archive=$HOME/x153-warning
sha=60939826475143c485255da6332b1eeef252d1ea
shared=external-review/library-audit-2026-12-06/harness
row=rows/X153/probes/scale
mkdir "$archive" "$archive/harness"
mkdir -p "$out"
timeout -k 5 75 git fetch -q --depth 1 --filter=blob:none origin "$sha"
test "$(git rev-parse "$sha:$shared")" = 31c66cef6cc03a31b28d92ddc6444747ba901156
warning_source() {
    local path=$1 digest=$2 destfile=$archive/$3
    timeout -k 5 45 git show "$sha:$path" > "$destfile"
    test "$(git hash-object --no-filters "$destfile")" = "$digest"
    echo "source $sha $path $digest"
}
warning_source "$shared/__init__.py" 2ce249a806394ba2b076c2ee356b1b1232320d74 harness/__init__.py
warning_source "$shared/data.py" 004dd2ce8158eb89e95024d7553e4c9f62f179c1 harness/data.py
warning_source "$shared/learners.py" 181d06b7af1f27d0e1655ef7ea2d40f71a145a49 harness/learners.py
warning_source "$shared/routes.py" 5f389ec287535b66e679e090c0fdc1f21452b0fe harness/routes.py
warning_source "$row/x153_route.py" a86e4281b39552df3a968f37074aa8da2e3cb277 x153_route.py
warning_source "$row/specs/R0-greedy-default.json" f42c2b82adaf3b2db73373c57137ac05a528c784 spec.json

for arm in "${arms[@]}"; do
    if (( SECONDS + 120 + 180 >= 3300 )); then exit 75; fi
    test "$(git -C "$root" rev-parse HEAD)" = "$pin"
    test -z "$(git -C "$root" status --porcelain)"
    one "search-$arm" "$out/$arm" 120 -I probes/R/search_warning.py "$arm" "$archive" "$sha"
    test -z "$(git -C "$root" status --porcelain)"
    test "$(cat "$out/$arm.status")" = 0 || exit 75
done
