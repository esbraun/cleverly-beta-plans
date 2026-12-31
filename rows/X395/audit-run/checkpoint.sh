#!/usr/bin/env bash
# commit and push the saved batches; harmless when nothing is new
cd "$(dirname "$0")" || exit 1
git add part*.jsonl && { git diff --cached --quiet || git commit -qm "X395 audit: checkpoint"; } && git push -q origin HEAD
