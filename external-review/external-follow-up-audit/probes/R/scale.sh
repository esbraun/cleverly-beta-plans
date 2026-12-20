#!/bin/bash
# Source only from briefs/short.sh. No two cases share a Python process.
set -euo pipefail
[[ $job =~ ^rscale-[a-z0-9-]+$ ]] || exit 64
choice='(price|warn|order|cache|mutant|basis|wide|solver|mean|contrast|tensor|sieve|ipsi|tiny|keep25|drop25|keep50|drop50)'
pattern="^$choice(,$choice)*$"
assign=$3
[[ $assign == all || $assign =~ $pattern ]] || exit 64
out=runs/R-scale
archive=$HOME/rscale
mkdir "$archive"
mkdir -p "$out"
test "$(git rev-parse HEAD:external-review/library-audit-2026-12-06/harness)" = 2808241835cafd6e3df3a1ae3a1b819f316c310c
declare -A rev=(
    [153]=60939826475143c485255da6332b1eeef252d1ea
    [154]=880616fc8e7a652db32836902ae1c9bfd5c7a03b
    [155]=deb020c5374078171ab786c46465987ce01db3ba
    [157]=91ae30153a9cf41ca9b97fb9d60c9f5478e7baa7
    [160]=9483864e1310d6a519e15d8166fc281c4ffe4d29
)
read_scale_blob() {
    local row=$1 path=$2 blob=$3 file=$4 sha
    sha=${rev[$row]}
    if [[ ! -e $archive/$row.ready ]]; then
        timeout -k 5 75 git fetch -q --depth 1 --filter=blob:none origin "$sha"
        touch "$archive/$row.ready"
    fi
    timeout -k 5 45 git show "$sha:rows/X$row/$path" > "$archive/$file"
    test "$(git hash-object --no-filters "$archive/$file")" = "$blob"
    echo "source $sha $path $blob"
}
read_scale_blob 153 probes/p09_cost_warning.py f06be62faf6782134ce25aaeadbd510970106508 price
read_scale_blob 153 probes/p06_greedy_cache.py 888d815e0fb775aef181b14a6620ca6a2b0ab9e6 cache
read_scale_blob 153 probes/scale/x153_route.py a86e4281b39552df3a968f37074aa8da2e3cb277 ctmle
read_scale_blob 153 probes/scale/specs/R0-greedy-default.json f42c2b82adaf3b2db73373c57137ac05a528c784 greedy
read_scale_blob 154 probes/p02_dictionary_width.py b084e9925d17df7e5650fd90c2eb776122c37bc5 basis
read_scale_blob 154 probes/routes_x154.py 763961c0f4e95aed4aa24a93921a65f805254569 atmle
read_scale_blob 154 results/atmle-n10k-p100-L0.spec.json e02df6444e38caed0f712cfe59304e6ba752d726 wide
read_scale_blob 154 results/atmle-n1000-p20-L0.spec.json 4ff2d2e83881c77d5963326233280b0daf672669 solver
read_scale_blob 155 probes/p01_long_oom.py efbe4fc92fde986c336e3349bffd39b7eabd18c7 long
read_scale_blob 155 probes/p02_user_dictionary_size.py 5eeed5ddc882154e878af254d0256317f53999e2 user
read_scale_blob 157 probes/ipsi_route.py f1b2995c591c2ea9be57e1c2d115d29e989e7b34 ipsi
read_scale_blob 157 scale/guard_15.spec.json 6568b289aee907c77aba5ca7bbddb75e7bccb6bc guard
read_scale_blob 160 probes/p08_many_candidates.py 06e582c2880e2cecea9d96879951300abca7c435 rank

declare -A cap=(
    [price]=60 [warn]=75 [order]=75 [cache]=90 [mutant]=90
    [basis]=60 [wide]=75 [solver]=120
    [mean]=30 [contrast]=30 [tensor]=30 [sieve]=30
    [ipsi]=120 [tiny]=45 [keep25]=60 [drop25]=60 [keep50]=75 [drop50]=75
)
for task in price warn order cache mutant basis wide solver mean contrast tensor sieve ipsi tiny keep25 drop25 keep50 drop50; do
    if [[ $assign != all && ,$assign, != *",$task,"* ]]; then continue; fi
    if (( SECONDS + cap[$task] + 180 >= 3300 )); then exit 75; fi
    test "$(git -C "$root" rev-parse HEAD)" = "$pin"
    # Limit address space in the Python process only. one still enforces the host floor.
    bytes=8589934592
    case "$task" in mean|contrast|tensor|sieve) bytes=6000000000 ;; esac
    one "rs-$task" "$out/$task" "${cap[$task]}" -I probes/R/scale.py "$task" "$archive" "$bytes"
    test -z "$(git -C "$root" status --porcelain)"
    if [[ $(cat "$out/$task.status") != 0 ]]; then exit 75; fi
done
