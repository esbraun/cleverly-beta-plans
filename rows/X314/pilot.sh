#!/usr/bin/env bash
# Run on the assigned disposable VM only. The operator handles GitHub writes.
set -euo pipefail
umask 077
base=$HOME/x314
lib=$base/lib
out=$base/out
here=$(cd "$(dirname "$0")" && pwd)
records=$here/pilot_records.py
branch=codex/x314-sparse
driver=tests.studies.drtmle_sparse_support
options=()
inputs=()
if [[ $1 == --extension ]]; then
    shift
    branch=codex/x314-harness
    driver+=_extension
    options+=(--extension)
    inputs+=(--prior "$base/inputs/rows/X314/pilot-data/pilot")
fi
mode=${1:?setup, start, check or snapshot}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
if [[ $mode == setup ]]; then
    sha=${2:?reviewed library SHA}
    [[ $sha =~ ^[0-9a-f]{40}$ && $(nproc --all) == 8 ]]
    mkdir "$base"
    mkdir "$out"
    git clone -q --filter=blob:none --no-checkout --depth 64 --branch "$branch" https://github.com/esbraun/cleverly-tmle.git "$lib"
    git -C "$lib" fetch -q --filter=blob:none --depth=1 origin "$sha"
    if (( ${#inputs[@]} )); then
        prior=11b74042d4ff8ff071ec7dd1577ca52632db090d
        git init -q "$base/inputs"
        (
            cd "$base/inputs"
            git remote add origin https://github.com/esbraun/cleverly-beta-plans.git
            git fetch -q --filter=blob:none --depth=1 origin "$prior"
            git sparse-checkout set --no-cone '/rows/X314/pilot-data/pilot/'
            git checkout -q --detach "$prior"
            [[ $(git rev-parse HEAD) == "$prior" && -z $(git status --porcelain) ]]
        )
    fi
    cd "$lib"
    git show "$sha":.lean-checkout | git sparse-checkout set --no-cone --stdin
    git checkout -q --detach "$sha"
    [[ $(git rev-parse HEAD) == "$sha" && -z $(git status --porcelain) ]]
    git ls-files --eol 'tests/studies/drtmle_sparse_support*.py' | awk '$1!="i/lf" || $2!="w/lf" {bad=1} END {exit bad || !NR}'
    uv sync --locked --python 3.13 --extra dev
    printf '%s\n' "$sha" > "$base/commit"
    .venv/bin/python "$records" reference "$base/reference.json" "${options[@]}"
    sha256sum "$base/reference.json"
    exit
fi
cd "$lib"
[[ $(git rev-parse HEAD) == "$(cat "$base/commit")" && -z $(git status --porcelain) ]]
phase=${2:?smoke or pilot}
[[ $phase == smoke || $phase == pilot ]]
log=$base/$phase.log
pid=$base/$phase.pid
donefile=$base/$phase.done
stamp=$base/$phase.stamp
exec 8>"$base/operator.lock"
flock -n 8 || exit 2
case $mode in
    audit|restore)
        .venv/bin/python "$records" "$mode" "$base/reference.json" --phase "$phase" \
            --archive "${3:?archive}" --sha "${4:?expected SHA256}" "${options[@]}" --root "$out"
        ;;
    start)
        args=()
        if [[ ${3:-} == resume ]]; then
            [[ -s $out/$phase/manifest.json && ! -e $out/$phase/failure.json && ! -e $out/$phase/summary.json ]]
            args+=(--resume)
        else
            [[ ! -e $out/$phase ]]
        fi
        [[ ! -e $pid && ! -e $donefile ]]
        if [[ $phase == pilot ]]; then
            [[ -s $out/smoke/summary.json ]]
        fi
        mkdir "$base/$phase.started"
        date +%s > "$stamp"
        nohup bash -c 'set -e; donefile=$1; shift; "$@"; touch "$donefile"' _ "$donefile" \
            .venv/bin/python -u -m "$driver" "${inputs[@]}" --phase "$phase" \
            --output "$out" --workers 8 "${args[@]}" 8>&- </dev/null >"$log" 2>&1 &
        echo $! > "$pid"
        ;;
    check|snapshot)
        # Keep wait_run's process observation separate from its short checkpoint timeout.
        rc=0
        minutes=2
        if [[ $mode == snapshot ]]; then minutes=0.001; fi
        .venv/bin/python "$here/wait_run.py" --pid "$(cat "$pid")" --log "$log" \
            --done-file "$donefile" --max-minutes "$minutes" --poll-seconds 15 \
            > "$base/$phase.status" || rc=$?
        final=()
        case $rc in
            0) state=running ;;
            10) state=finished; final=(--final) ;;
            11) state=stopped ;;
            *) echo "observation failed"; exit 2 ;;
        esac
        count=$(find "$out" -type f -path "*/$phase/*-?????.json" | wc -l)
        echo "process=$state draws=$count"
        if [[ $mode == check && $rc == 0 && $(date +%s) -lt $(( $(cat "$stamp") + 1200 )) ]]; then
            echo "backup=none"
            exit 0
        fi
        snap=$phase-$state-$(date -u +%Y%m%dT%H%M%S%N)
        cd "$base"
        # A fresh subprocess with errexit. No receipt until both writes return success.
        if timeout -k 10s 600s bash -euo pipefail -c '
            snap=$1; records=$2; phase=$3; shift 3
            base=$PWD
            cd lib
            .venv/bin/python "$records" pack "$base/reference.json" --phase "$phase" \
                --root "$base/out" --archive "$base/$snap.tgz" "$@"
            cd "$base"
            sha256sum "$snap.tgz" > "$snap.sha256"
            bucket=$(curl -fsS -H "Metadata-Flavor: Google" http://metadata.google.internal/computeMetadata/v1/instance/attributes/study-artifacts)
            dest=$bucket/$(hostname -s)/$snap
            gcloud storage cp "$snap.tgz" "$dest/" --if-generation-match=0
            gcloud storage cp "$snap.sha256" "$dest/" --if-generation-match=0
        ' _ "$snap" "$records" "$phase" "${final[@]}" "${options[@]}" >> "$log.ckpt.log" 2>&1; then
            receipt="$snap $(cut -d' ' -f1 "$snap.sha256")"
            echo "$receipt" >> "$base/snapshots"
            date +%s > "$stamp"
            echo "backup=ok $receipt"
        else
            echo "backup=failed"
            if [[ $rc != 11 ]]; then exit 12; fi
        fi
        exit "$rc"
        ;;
    *) exit 2 ;;
esac
