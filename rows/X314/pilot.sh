#!/usr/bin/env bash
# Run on the assigned disposable VM only. The operator handles GitHub writes.
set -euo pipefail
base=$HOME/x314
lib=$base/lib
out=$base/out
here=$(cd "$(dirname "$0")" && pwd)
self=$here/pilot.sh
mode=${1:?setup, start, check or snapshot}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
if [[ $mode == setup ]]; then
    sha=${2:?reviewed library SHA}
    [[ $sha =~ ^[0-9a-f]{40}$ && $(nproc --all) == 8 ]]
    mkdir "$base"
    mkdir "$out"
    git clone -q --filter=blob:none --no-checkout --depth 64 --branch codex/x314-sparse https://github.com/esbraun/cleverly-tmle.git "$lib"
    cd "$lib"
    git show "$sha":.lean-checkout | git sparse-checkout set --no-cone --stdin
    git checkout -q --detach "$sha"
    [[ $(git rev-parse HEAD) == "$sha" && -z $(git status --porcelain) ]]
    git ls-files --eol 'tests/studies/drtmle_sparse_support*.py' | awk '$1!="i/lf" || $2!="w/lf" {bad=1} END {exit bad || !NR}'
    uv sync --locked --python 3.13 --extra dev
    printf '%s\n' "$sha" > "$base/commit"
    exit
fi
cd "$lib"
[[ $(git rev-parse HEAD) == "$(cat "$base/commit")" && -z $(git status --porcelain) ]]
phase=${2:?smoke or pilot}
[[ $phase == smoke || $phase == pilot ]]
log=$base/$phase.log
pid=$base/$phase.pid
donefile=$base/$phase.done
case $mode in
    start)
        args=()
        if [[ ${3:-} == resume ]]; then
            [[ -s $out/$phase/manifest.json && ! -e $out/$phase/failure.json ]]
            args+=(--resume)
        else
            [[ ! -e $out/$phase ]]
        fi
        [[ ! -e $pid && ! -e $donefile ]]
        if [[ $phase == pilot ]]; then
            [[ -s $out/smoke/summary.json ]]
        fi
        nohup bash -c 'set -e; donefile=$1; shift; "$@"; touch "$donefile"' _ "$donefile" \
            .venv/bin/python -u -m tests.studies.drtmle_sparse_support --phase "$phase" \
            --output "$out" --workers 8 "${args[@]}" </dev/null >"$log" 2>&1 &
        echo $! > "$pid"
        ;;
    snapshot)
        exec 9>"$base/snapshot.lock"
        flock 9
        snap=$phase-$(date -u +%Y%m%dT%H%M%S%N)
        bucket=$(curl -fsS -H 'Metadata-Flavor: Google' http://metadata.google.internal/computeMetadata/v1/instance/attributes/study-artifacts)
        dest=$bucket/$(hostname -s)/$snap
        cd "$base"
        # Only atomically published, immutable records. No transient files or logs.
        (cd "$out"; find . -type f -name '*.json' -print0 | sort -z | tar --null -T - -czf "$base/$snap.tgz")
        tar -tzf "$snap.tgz" >/dev/null
        sha256sum "$snap.tgz" > "$snap.sha256"
        gcloud storage cp "$snap.tgz" "$dest/" --if-generation-match=0
        gcloud storage cp "$snap.sha256" "$dest/" --if-generation-match=0
        echo "$snap" >> "$base/snapshots"
        ;;
    check)
        set +e
        .venv/bin/python "$here/wait_run.py" --pid "$(cat "$pid")" --log "$log" \
            --done-file "$donefile" --max-minutes 2 --poll-seconds 15 \
            --progress-cmd "find '$out/$phase' -name '*.json' | wc -l" \
            --checkpoint-every 20 --checkpoint-cmd "bash '$self' snapshot $phase" > "$base/status"
        rc=$?
        set -e
        sed 's/ last=.*//' "$base/status"
        if [[ -s $base/snapshots ]]; then tail -1 "$base/snapshots"; fi
        echo "wait_run exit $rc"
        [[ $rc == 0 || $rc == 10 ]]
        ;;
    *) exit 2 ;;
esac
