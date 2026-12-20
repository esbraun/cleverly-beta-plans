#!/bin/bash
# Source in short.sh from a fresh, pinned, bounded supervisor assignment.
set -euo pipefail
assign=$3
[[ $job =~ ^support-[a-z0-9-]+$ ]] || exit 64
[[ $assign =~ ^(aliases|point-scope)(,(aliases|point-scope))*$ ]] || exit 64
out=runs/evidence
mkdir -p "$out"
for part in aliases point-scope; do
    if [[ ,$assign, != *",$part,"* ]]; then continue; fi
    case "$part" in
        aliases)
            test ! -e runs/D-3
            one "$part" "$out/$part" 300 probes/D/reconcile.py "$root"
            shopt -s nullglob
            files=(runs/D-3/*)
            if (( ${#files[@]} )); then save_part d3-tables "${files[@]}"; fi ;;
        point-scope)
            one "$part" "$out/$part" 480 probes/D/point_scope.py "$root" ;;
    esac
    test -z "$(git -C "$root" status --porcelain)"
done
