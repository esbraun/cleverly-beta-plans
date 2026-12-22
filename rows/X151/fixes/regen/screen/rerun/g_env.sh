# Sourced by every script of brief-rerun-gcp.md. $HOME/vm.env holds V, RUN and, in the smoke, SMOKE=1.
. "$HOME/vm.env"
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
O=$HOME/out SCRATCH=$HOME/scratch LOGS=$HOME/logs SNAPS=$HOME/snaps
if [ -z "${BUCKET:-}" ]; then
  BUCKET=$(curl -fsS -H 'Metadata-Flavor: Google' http://metadata.google.internal/computeMetadata/v1/instance/attributes/study-artifacts || true)
fi
[ -n "$BUCKET" ] || { echo "no artifact bucket: stop and report"; exit 1; }
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
mkdir -p "$O" "$SCRATCH" "$LOGS" "$SNAPS"
alive() { case $(ps -o stat= -p "$(cat "$1" 2> /dev/null || echo 0)" 2> /dev/null) in ""|Z*) return 1 ;; esac; }  # a zombie is dead
