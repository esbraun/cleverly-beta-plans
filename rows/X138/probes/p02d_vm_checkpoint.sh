#!/bin/bash
# Save the X138 p02d records from the study VM to its private bucket (runner-brief-p02d.md).
#   p02d_vm_checkpoint.sh once LABEL    unique snapshot with prefix LABEL
#   p02d_vm_checkpoint.sh loop PID      one every 60 minutes until PID ends, then one more
# It copies the records and never prints their contents.
set -uo pipefail
plans=$(cd "$(dirname "$0")/../../.." && pwd)
probes=$plans/rows/X138/probes

logged_copy() {
  local part=$1 code
  shift
  "$@"
  code=$?
  echo "$(date -u +%FT%TZ) $name $part exit $code"
  return "$code"
}

save() (
  local stage host bucket item
  stage=$(mktemp -d) || return $?
  trap 'rm -rf -- "$stage"' EXIT
  mkdir "$stage/files" || return $?
  for item in "$probes/p02d-designs" "$probes/p02d-records" "$probes/p02d-attempt-1" "$HOME/p02d-run.log" "$HOME/p02d-machine.txt"; do
    if [ "$item" = "$probes/p02d-attempt-1" ] && [ ! -e "$item" ]; then continue; fi
    logged_copy "${item##*/}" cp -a "$item" "$stage/files/" || return $?
  done
  host=$(hostname -s) || return $?
  bucket=$(curl -fsS -H 'Metadata-Flavor: Google' http://metadata.google.internal/computeMetadata/v1/instance/attributes/study-artifacts) || return $?
  tar -C "$stage/files" -czf "$stage/$name.tgz" . || return $?
  (cd "$stage" && sha256sum "$name.tgz" > "$name.sha256") || return $?
  for item in "$name.tgz" "$name.sha256"; do
    logged_copy "$item" gcloud storage cp "$stage/$item" "$bucket/$host/$name/$item" \
      --if-generation-match=0 --quiet || return $?
  done
)

snapshot() {
  local name=$1 nonce code
  if [[ $name =~ ^[a-zA-Z0-9_-]+$ ]] && read -r nonce < /proc/sys/kernel/random/uuid; then
    name="$name-$(date -u +%Y%m%dT%H%M%SZ)-$nonce"
    save
    code=$?
  else
    code=2
  fi
  echo "$(date -u +%FT%TZ) $name snapshot exit $code"
  return "$code"
}

case "${1:-}" in
  once) snapshot "${2:?label}" ;;
  loop)
    pid=${2:?pid}
    while kill -0 "$pid" 2>/dev/null; do
      deadline=$((SECONDS + 3600))
      snapshot p02d-1-ckpt
      while (( SECONDS < deadline )) && kill -0 "$pid" 2>/dev/null; do
        remaining=$((deadline - SECONDS))
        sleep "$((remaining < 30 ? remaining : 30))"
      done
    done
    snapshot p02d-1-ended ;;
  *) echo "usage: $0 once LABEL | loop PID" >&2; exit 2 ;;
esac
