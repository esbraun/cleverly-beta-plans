#!/bin/bash
# Save the X138 p02c records from the study VM to its private bucket (brief-calibrate-google.md).
#   p02c_vm_checkpoint.sh once LABEL    one snapshot named LABEL
#   p02c_vm_checkpoint.sh loop PID      one every 30 minutes until PID ends, then one more
# It copies the records and never prints their contents.
set -uo pipefail
plans=$(cd "$(dirname "$0")/../../.." && pwd)
probes=$plans/rows/X138/probes

snapshot() {
  local name=$1 stage host bucket item
  stage=$(mktemp -d) || return 1
  mkdir "$stage/files"
  for item in "$probes/p02c-records" "$probes/p02c-attempt-4" "$HOME/p02c-run.log" "$HOME/p02c-machine.txt"; do
    if [ -e "$item" ]; then cp -a "$item" "$stage/files/" || return 1; fi
  done
  host=$(hostname -s)
  bucket=$(curl -fsS -H 'Metadata-Flavor: Google' http://metadata.google.internal/computeMetadata/v1/instance/attributes/study-artifacts) &&
    tar -C "$stage/files" -czf "$stage/$name.tgz" . &&
    (cd "$stage" && sha256sum "$name.tgz" > "$name.sha256") &&
    gcloud storage cp "$stage/$name.tgz" "$stage/$name.sha256" "$bucket/$host/$name/" --if-generation-match=0 --quiet
  local code=$?
  rm -rf "$stage"
  echo "$(date -u +%FT%TZ) $name exit $code"
  return $code
}

case "${1:-}" in
  once) snapshot "${2:?label}" ;;
  loop)
    pid=${2:?pid}
    while kill -0 "$pid" 2>/dev/null; do
      snapshot "ckpt-$(date -u +%m%dT%H%M%S)"
      for _ in $(seq 60); do kill -0 "$pid" 2>/dev/null || break; sleep 30; done
    done
    snapshot "ended-$(date -u +%m%dT%H%M%S)" ;;
  *) echo "usage: $0 once LABEL | loop PID" >&2; exit 2 ;;
esac
