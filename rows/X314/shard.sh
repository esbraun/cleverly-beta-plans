#!/usr/bin/env bash
# Private VM only. Put this file, shard_backup.py and wait_run.py together in ~/ops.
# Use bash ~/ops/shard.sh for each call. This script sets its own environment.
# setup BRANCH LIB_SHA I/K   Save ~/x314/reference.json and its printed SHA privately.
# start REF_SHA root         Once only. For recovery SCP complete private SHA folders
#                            into ~/x314/chain first and replace root with verified tip.
# check                      Repeat in foreground. snapshot forces an early check.
# upload SHA                 First record pending SHA independently over trusted SSH.
#                            Download <VM>/<attempt>/<SHA>/ privately. Retry uploads
#                            use new attempts. Never infer a tip from bucket contents.
# ack SHA                    Only after operator verify, public checkpoint push and
#                            durable private retention. Check again after each ack.
# Check exits 0 running, 10 finished, 11 stopped, 12 capture failed. A pending
# running capture can outlive its process. Require an acknowledged finished capture.
# Exit 2 on missing or ambiguous process identity. Retry check, never dispatch
# again. If unresolved, confirm VM deletion before recovery on a replacement.
set -euo pipefail
umask 077
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
unset PYTHONPATH PYTHONHOME VIRTUAL_ENV
ops=$(cd "$(dirname "$0")" && pwd)
base=$HOME/x314
lib=$base/lib
out=$base/out
chain=$base/chain
ref=$base/reference.json
py=$lib/.venv/bin/python
driver=tests/canonical/drtmle-sparse-support/regenerate.py
mode=${1:?missing mode}
shift

guard() {
    [[ $head =~ ^[0-9a-f]{40}$ && $shard =~ ^[1-9][0-9]*/[1-9][0-9]*$ ]]
    [[ $(hostname -s) == study-*-s"${shard%/*}"-of-"${shard#*/}" && $(nproc --all) == 8 ]]
    [[ $(git symbolic-ref HEAD) == "refs/heads/$branch" ]]
    [[ $(git rev-parse --symbolic-full-name '@{u}') == "refs/remotes/origin/$branch" ]]
    [[ $(git rev-parse HEAD) == "$head" && $(git rev-parse '@{u}') == "$head" ]]
    status=$(git status --porcelain)
    [[ -z $status ]]
    git ls-files --eol "$driver" 'tests/studies/drtmle_sparse_support*.py' |
        awk '$1!="i/lf" || $2!="w/lf" {bad=1} END {exit bad || !NR}'
    grep -Fxq 'REVIEWED = True' "$driver"
}

if [[ $mode == setup ]]; then
    [[ $# == 3 ]]
    branch=$1 head=$2 shard=$3
    git check-ref-format "refs/heads/$branch"
    mkdir "$base"
    mkdir "$chain"
    git clone -q --filter=blob:none --no-checkout --depth 1 --branch "$branch" \
        https://github.com/esbraun/cleverly-tmle.git "$lib"
    cd "$lib"
    [[ $(git rev-parse HEAD) == "$head" ]]
    git show HEAD:.lean-checkout | git sparse-checkout set --no-cone --stdin
    git sparse-checkout add --no-cone '/tests/canonical/drtmle-sparse-support/'
    git checkout -q "$branch"
    guard
    uv sync --locked --python 3.13 --extra dev
    guard
    "$py" "$ops/shard_backup.py" reference --head "$head" --shard "$shard" --ref "$ref"
    printf '%s %s %s\n' "$branch" "$head" "$shard" > "$base/assignment"
    exit
fi

cd "$lib"
exec 8>"$base/operator.lock"
flock -n 8 || exit 2
read -r branch head shard < "$base/assignment"
guard
if [[ $mode == start ]]; then
    [[ $# == 2 && $1 =~ ^[0-9a-f]{64}$ && ( $2 == root || $2 =~ ^[0-9a-f]{64}$ ) ]]
    [[ $(sha256sum "$ref") == "$1  $ref" && ! -e $out && ! -L $out ]]
    # Recheck live upstream before starting. Preserve backup access on network loss.
    remote=$(git ls-remote --exit-code origin "refs/heads/$branch")
    [[ $remote == "$head"$'\t'"refs/heads/$branch" ]]
    [[ ! -e $base/started ]]
    if [[ $2 != root ]]; then
        "$py" "$ops/shard_backup.py" restore --ref "$ref" --ref-sha "$1" \
            --head "$head" --chain "$chain" --tip "$2" --root "$out"
    fi
    echo "$1" > "$base/ref-sha"
    echo "$2 $(date +%s) running" > "$base/current"
    mkdir "$base/started"
    # Publish from inside the new Linux session before exec. Losing the SSH
    # caller cannot strand a running driver without an identity.
    nohup setsid bash -eu -c '
        base=$1
        shift
        read -r stat < "/proc/$$/stat"
        read -ra fields <<< "${stat##*) }"
        [[ ${fields[3]} == "$$" ]]
        echo "$$ ${fields[19]}" > "$base/pid.tmp"
        mv "$base/pid.tmp" "$base/pid"
        exec "$@"
    ' _ "$base" \
        "$py" -u -m tests.canonical.drtmle-sparse-support.regenerate \
        --jobs 8 --shard "$shard" --output "$out" 8>&- </dev/null >"$base/stdout.log" 2>&1 &
    exit
fi

read -r tip stamp state < "$base/current"
if [[ -s $base/pending ]]; then
    read -r next captured kind < "$base/pending"
fi

check_identity() {
    local stat fields
    if [[ -e /proc/$pid/stat ]]; then
        read -r stat < "/proc/$pid/stat" || exit 2
        read -ra fields <<< "${stat##*) }"
        [[ ${fields[3]} == "$pid" && ${fields[19]} == "$born" ]] || exit 2
    fi
}

observe() {
    local pid born members
    read -r pid born < "$base/pid" || exit 2
    [[ $pid =~ ^[1-9][0-9]*$ && $born =~ ^[0-9]+$ ]] || exit 2
    check_identity
    rc=0
    "$py" "$ops/wait_run.py" --pid "$pid" --log "$base/stdout.log" \
        --max-minutes "$1" --poll-seconds 15 \
        > "$base/status" || rc=$?
    check_identity
    process=running
    if [[ $rc == 0 ]]; then return; fi
    [[ $rc == 10 ]] || exit 2
    # wait_run reports any exit without a done file as finished. A killed
    # driver may leave live workers in its session, even in other groups.
    members=$(ps -eo sid=,stat=) || exit 2
    [[ -n $members ]] || exit 2
    if awk -v sid="$pid" '$1==sid && $2 !~ /^Z/ {live=1} END {exit !live}' <<< "$members"; then
        rc=0
    elif grep -Eq '^ "complete": true,?$' "$out/shard.json"; then
        # Only --final capture can validate the stamp, log and complete key set.
        process=finished
    else
        process=stopped
        rc=11
    fi
}

case $mode in
    check|snapshot)
        [[ $# == 0 ]]
        remaining=$((stamp + 1200 - $(date +%s)))
        minutes=2
        if [[ $mode == snapshot || -s $base/pending || $remaining -le 0 ]]; then
            minutes=0.001
        elif (( remaining < 120 )); then
            minutes=$(awk -v t="$remaining" 'BEGIN {print t/60}')
        fi
        observe "$minutes"
        if [[ -s $base/pending ]]; then
            echo "process=$process backup=pending $next $kind"
            exit "$rc"
        fi
        if [[ $state != running ]]; then
            echo "process=$process backup=acknowledged $tip $state"
            exit "$rc"
        fi
        if [[ $mode == check && $rc == 0 && $(date +%s) -lt $((stamp + 1200)) ]]; then
            echo "process=$process backup=none"
            exit 0
        fi
        # If the final stamp replaced the live one during capture, retry as final.
        # Keep validation failures visible. A stopped process never claims success.
        for attempt in 1 2; do
            captured=$(date +%s)
            final=()
            if [[ $process == finished ]]; then final=(--final); fi
            if next=$(timeout -k 10s 600s "$py" "$ops/shard_backup.py" capture \
                --ref "$ref" --ref-sha "$(cat "$base/ref-sha")" --root "$out" \
                --chain "$chain" --tip "$tip" "${final[@]}" 2>> "$base/backup.log"); then
                [[ $next =~ ^[0-9a-f]{64}$ ]]
                echo "$next $captured $process" > "$base/pending.tmp"
                mv "$base/pending.tmp" "$base/pending"
                echo "process=$process backup=pending $next $process"
                exit "$rc"
            fi
            [[ $process == running && $attempt == 1 ]] || break
            observe 0.25
        done
        echo "process=$process backup=failed"
        exit 12
        ;;
    upload|ack)
        [[ $# == 1 && -s $base/pending && $1 =~ ^[0-9a-f]{64}$ && $1 == "$next" ]]
        exec 9>"$base/transfer.lock"
        flock -n 9 || exit 2
        if [[ $mode == ack ]]; then
            [[ -s $base/uploaded-$next ]]
            mv "$base/pending" "$base/current"
            echo "acknowledged=$next $kind"
            exit
        fi
        # Permit checks during a slow transfer. The transfer lock still bars ack.
        flock -u 8
        cd "$chain/$next"
        [[ $(sha256sum receipt.json) == "$next  receipt.json" ]]
        attempt=upload-$(date -u +%Y%m%dT%H%M%S%N)
        echo "attempt=$attempt sha=$next"
        timeout -k 10s 600s bash -euo pipefail -c '
            bucket=$(curl -fsS -H "Metadata-Flavor: Google" http://metadata.google.internal/computeMetadata/v1/instance/attributes/study-artifacts)
            [[ $bucket == gs://?* ]]
            dest="$bucket/$(hostname -s)/$1/$2/"
            gcloud storage cp ./*.bin "$dest" --if-generation-match=0
            gcloud storage cp receipt.json "$dest" --if-generation-match=0
        ' _ "$attempt" "$next" >> "$base/backup.log" 2>&1
        echo "$attempt" > "$base/uploaded-$next"
        echo "uploaded=$attempt/$next"
        ;;
    *) exit 2 ;;
esac
