#!/bin/bash
# Source from briefs/short.sh on one dedicated worker.
set -euo pipefail
mkdir -p runs/scope
selection=${3:-quick,map,shift}
included() { [[ ,$selection, == *",$1,"* ]]; }
for mode in quick map shift; do
    if included "$mode"; then
        one "policy-$mode" "runs/scope/policy-$mode" 900 probes/R/primary_policy.py "$mode"
        test -z "$(git -C "$root" status --porcelain)"
    fi
done
