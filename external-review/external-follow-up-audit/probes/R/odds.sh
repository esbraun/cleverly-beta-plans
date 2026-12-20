#!/bin/bash
# Sourced from short.sh on a pristine worker. Optionally include the reviewed recovered list.
set -euo pipefail
[[ $job =~ ^odds-[a-z0-9-]+$ ]] || exit 64
[[ $3 == odds || $3 == odds-plus ]] || exit 64
archive="$HOME/odds"
out=runs/R-odds
mkdir "$archive" "$out"
rev=91ae30153a9cf41ca9b97fb9d60c9f5478e7baa7
timeout -k 5 90 git fetch -q --depth 1 --filter=blob:none origin "$rev"
declare -A blobs=([_common]=48aa3fbf6d6b8ae72a69c5fac4fde0c626ccf64c
    [p01_single_incremental]=9962e353741079092ca8faebb6cf4f968aaa2dfb
    [p04_known_regimes]=44790ea1f3f42c4a27e678c598078db4d59b795d
    [p06_smoke]=e899fc1deec66c9f53938fd3832f197f4b837cb5)
for stem in _common p01_single_incremental p04_known_regimes p06_smoke; do
    timeout -k 5 60 git show "$rev:rows/X157/probes/$stem.py" > "$archive/$stem.py"
    test "$(git hash-object --no-filters "$archive/$stem.py")" = "${blobs[$stem]}"
done
if (( SECONDS+660>=6750 )); then exit 75; fi
one odds "$out/requests" 480 -I probes/R/odds.py "$archive"
test -z "$(git -C "$root" status --porcelain)"
if [[ $3 == odds-plus ]]; then
    job=recovered-all
    source probes/R/recovered.sh "$job" "$2" slots,labels,nan,reach,levels,atoms,shift,roles,att,ids,bands,trial,point,keys,regime
    job=$1
fi
