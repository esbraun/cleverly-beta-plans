#!/bin/bash
# Sourced by briefs/short.sh after the environment snapshot.
set -euo pipefail
[[ $job == long-sampling-pilot && $# == 2 ]] || exit 64
out=runs/R-long-sampling
mkdir "$out"
one long-sampling-pilot "$out/pilot" 1080 -I probes/R/long_sampling.py pilot
test "$(cat "$out/pilot.status")" = 0
