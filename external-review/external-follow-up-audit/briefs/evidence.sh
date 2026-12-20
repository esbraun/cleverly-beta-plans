#!/bin/bash
# Source from briefs/short.sh only after checking out the committed run SHA.
set -euo pipefail
mkdir runs/evidence
one laws runs/evidence/laws 150 probes/F/evidence_laws.py "$root"
one verdicts runs/evidence/verdicts 480 probes/F/evidence_replay.py "$root"
test -z "$(git -C "$root" status --porcelain)"
