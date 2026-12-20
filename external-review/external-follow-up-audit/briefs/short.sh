#!/bin/bash
# Run from the audit directory in a pinned plans checkout on an unused worker.
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 POLARS_MAX_THREADS=1
export MPLBACKEND=Agg PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
pin=e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
base=$PWD
job=$1
test "$(git rev-parse HEAD)" = "$2"
test -z "$(git status --porcelain)"
mkdir "$HOME/work"
cd "$HOME/work"
root=$PWD/library
git init -q library
git -C library remote add origin https://github.com/esbraun/cleverly-tmle.git
git -C library config remote.origin.promisor true
git -C library config remote.origin.partialclonefilter blob:none
paths=(src)
if [[ $job == derived-review ]]; then
    paths+=(tests/canonical/tmle3 tests/canonical/full_refit_bootstrap tests/canonical/band_t_reference)
fi
if [[ $job == a-availability || $job == a-availability-resume || $job == a-availability-supplement ]]; then paths+=(docs/user-guide); fi
if [[ $job == g-band-fixed || $job == g-density-review || $job == g-band-pilot || $job == g-band-read-* || $job == rmain-gband-* || $job == dose-pilot || $job == dose-witness || $job == dose-smoke || $job == rmain-dose-* || $job == rmid-* ]]; then paths+=(tests/studies); fi
if [[ $job == verify-sampling ]]; then paths+=(tests/unit tests/studies); fi
if [[ $job == pages ]]; then paths+=(docs tests/unit); fi
if [[ $job == a-narration ]]; then paths+=(tests/canonical/tmle3); fi
if [[ $job == scope || $job == evidence || $job == support-* ]]; then
    git -C library sparse-checkout set --no-cone '/*' '!/*/' '/src/' '/docs/' '/tests/' \
        '!/tests/canonical/**/*.parquet' '!/tests/canonical/**/*.gz' \
        '!/tests/canonical/**/*.log' '!/tests/canonical/**/*.jsonl' \
        '!/tests/canonical/**/settle.csv' '!/tests/canonical/**/*replicates*.csv' \
        '!/tests/canonical/**/property-failures.csv' '!/tests/canonical/**/trials.csv' \
        '/tests/canonical/point_survival/replicates.parquet'
else
    git -C library sparse-checkout set "${paths[@]}"
fi
git -C library fetch -q --depth 1 --filter=blob:none origin "$pin"
git -C library checkout -q --detach FETCH_HEAD
test "$(git -C library rev-parse HEAD)" = "$pin"
export UV_PROJECT_ENVIRONMENT=$PWD/env
py=$PWD/env/bin/python
extras=(--extra dev)
if [[ $job == scale* || $job == b2-* || $job == long-* || $job == rmain-x16[45]-* || $job == rmid-cat-* || $job == res-early-* ]]; then extras+=(--extra study); fi
if [[ $job == a-narration || $job == a-availability || $job == a-availability-resume || $job == a-availability-supplement ]]; then
    uv venv --python 3.13 env
    uv pip install -p "$py" -e 'library[dev,docs]' catboost lightgbm pyarrow polars
    uv venv --python 3.13 wheel
    uv pip install -p "$PWD/wheel/bin/python" 'cleverly[all]==0.2.11'
else
    uv sync --project library --locked --python 3.13 "${extras[@]}"
fi
timer=/usr/bin/time
if ! test -x "$timer"; then
    apt-get download time
    dpkg-deb -x time_*.deb clock
    timer="$PWD/clock/usr/bin/time"
fi
"$timer" --version
timeout --version
"$py" -c 'import cleverly; assert "/library/src/" in cleverly.__file__'
bucket=$(curl -fsS -H 'Metadata-Flavor: Google' http://metadata.google.internal/computeMetadata/v1/instance/attributes/study-artifacts)
dest="$bucket/$(hostname -s)"
cd "$base"
save_part() {
    local name=$1
    shift
    tar czf "$HOME/$name.tgz" "$@"
    (cd "$HOME" && sha256sum "$name.tgz" > "$name.sha256" &&
      gcloud storage cp "$name.tgz" "$name.sha256" "$dest/$name/" --if-generation-match=0)
    echo "verified-upload $name"
}
envfile=runs/wave-$job.txt
if [[ ( $job == evidence || $job == scale2-* || $job == scale-post-* ) && -n ${4:-} ]]; then
    [[ $4 =~ ^[a-z0-9-]+$ ]] || exit 64
    envfile="runs/wave-$job-$4.txt"
fi
test ! -e "$envfile"
{
    echo "$pin $2"
    uname -sm
    grep '^PRETTY_NAME=' /etc/os-release
    nproc --all
    free -g
    "$py" -B - <<'PY'
import platform, importlib.metadata as m
import os, cleverly
from pathlib import Path
print(platform.python_version(), *Path(cleverly.__file__).parts[-4:])
for key in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","BLIS_NUM_THREADS","NUMEXPR_NUM_THREADS","POLARS_MAX_THREADS"):
    print(key,os.environ[key])
for name in ("cleverly", "numpy", "scipy", "pandas", "scikit-learn", "psutil", "polars", "matplotlib","catboost"):
    try: print(name, m.version(name))
    except m.PackageNotFoundError: print(name, "absent")
PY
} > "$envfile"
if [[ $job == rmain-* ]]; then
    # This is a single small preflight record. No worker may begin before it is backed up.
    timeout -k 3 8 tar czf "$HOME/environment.tgz" "$envfile"
    (cd "$HOME" && sha256sum environment.tgz > environment.sha256 &&
      timeout -k 3 35 gcloud storage cp environment.tgz environment.sha256 "$dest/environment/" --if-generation-match=0)
    echo "verified-upload environment"
else
    save_part environment "$envfile"
fi

one() {
    local part=$1 prefix=$2 limit=$3 file
    shift 3
    test -z "$(find "$(dirname "$prefix")" -name "$(basename "$prefix").*" -print -quit)" || exit 75
    awk '/MemAvailable/ {exit ($2<3145728)}' /proc/meminfo || exit 77
    local rc=0
    echo "starting $part"
    setsid "$timer" -v -o "$prefix.time" timeout --foreground -k 10 "$limit" "$py" -u -B "$@" > "$prefix.jsonl" 2> "$prefix.stderr" &
    local child=$!
    while kill -0 "$child" 2>/dev/null; do
        if ! awk '/MemAvailable/ {exit ($2<3145728)}' /proc/meminfo; then
            kill -KILL -- "-$child" || true
            rc=77
            break
        fi
        sleep 0.25
    done
    wait "$child" || { local code=$?; if [[ $rc == 0 ]]; then rc=$code; fi; }
    if [[ $job == dose-pilot || $job == dose-witness || $job == serious-witness || $job == riesz-witness || $job == auxiliary || $job == f-memory || $job == f-node || $job == a-narration || $job == a-availability || $job == a-availability-resume || $job == a-availability-supplement || $job == tilt-iquit || $job == fg-cross-check || $job == g-tilt-scope || $job == g-band-fixed || $job == g-density-review || $job == g-band-pilot || $job == g-band-read-* || $job == postfit || $job == postfit-panel || $job == journey-checks || $job == contrast-review || $job == derived-review || $job == r-cluster-fold || $job == r-fold-challenge || $job == rcomp-* || $job == crossings || $job == dose-support-plan || $job == e-plus-pilot || $job == e-plus-read || $job == e-plus-display || $job == e-plus-recount || $job == e-plus-confirm-read || $job == support-scope-fixed || $job == support-scope-supplement || $job == support-scope-residual || $job == e-plus-confirm-recount || $job == e-plus-guide || $job == support-new-targets || $job == support-review-targets || $job == support-g10 || $job == support-limits || $job == support-full || $job == support-target-review || $job == support-band-targets || $job == support-boot-targets || $job == support-surv-review || $job == support-survival || $job == support-witness || $job == support-few-review || $job == support-guard-review || $job == support-ledger || $job == derivative-review || $job == dose-recount || $job == rmid-* || $job == res-early-* || $job == res-late-* || $job == scale-threads || $job == scale-buffer || $job == scale-routes-* || $job == historical-* ]] && kill -0 -- "-$child" 2>/dev/null; then
        # GNU timeout --foreground stops the parent only. This group is the isolated probe.
        kill -KILL -- "-$child" 2>/dev/null || true
        if [[ $rc == 0 ]]; then rc=78; fi
    fi
    for file in "$prefix".{time,jsonl,stderr}; do
        sed -i "s|$HOME|<worker>|g" "$file"
    done
    printf '%s\n' "$rc" > "$prefix.status"
    save_part "$part" "$prefix".{jsonl,status,stderr,time}
}
case "$job" in
    gn|gs) source briefs/G-group.sh ;;
    gsummary) source briefs/G-summary.sh ;;
    rmain-f6-*) export R_DEST="$dest"; exec "$py" -B -u probes/R/f6_worker.py "$root" "$SECONDS" "$@" ;;
    rmain-dose-*) export R_DEST="$dest"; exec "$py" -B -u probes/R/dose_worker.py "$root" "$SECONDS" "$@" ;;
    bounds-control)
        one bounds-control runs/R-bounds/control 150 probes/R/bounds_control.py "$2"
        test "$(cat runs/R-bounds/control.status)" = 0 ;;
    bounds-pilot)
        mkdir runs/R-bounds
        one bounds-pilot runs/R-bounds/pilot 180 probes/R/bounds.py pilot "$2"
        test "$(cat runs/R-bounds/pilot.status)" = 0 ;;
    bounds-smoke|rmain-bounds-*)
        echo "original X182 pilot failed support gate" >&2
        exit 75 ;;
    bounds-next-pilot)
        one bounds-next-pilot runs/R-bounds/next-pilot 150 probes/R/bounds_next.py pilot "$2"
        test "$(cat runs/R-bounds/next-pilot.status)" = 0 ;;
    bounds-next-smoke)
        one bounds-next-smoke runs/R-bounds/next-smoke 150 probes/R/bounds_next.py smoke "$2"
        test "$(cat runs/R-bounds/next-smoke.status)" = 0 ;;
    rmain-boundsnext-*) export R_DEST="$dest"; exec "$py" -B -u probes/R/bounds_next_worker.py "$root" "$SECONDS" "$@" ;;
    fg-cross-check)
        export MPLBACKEND=Agg VECLIB_MAXIMUM_THREADS=1
        mkdir -p runs/F runs/G
        one f-fold-replay runs/F/fold-replay 480 -I probes/F/fold_replay.py "$root"
        test -z "$(git -C "$root" status --porcelain)"
        test "$(cat runs/F/fold-replay.status)" = 0
        test "$(wc -l < runs/F/fold-replay.jsonl)" -eq 33
        one g-tilt-root runs/G/tilt-root 360 -I probes/G/tilt_root.py "$root"
        test -z "$(git -C "$root" status --porcelain)"
        test "$(cat runs/G/tilt-root.status)" = 0
        test "$(wc -l < runs/G/tilt-root.jsonl)" -eq 7 ;;
    g-tilt-scope)
        export MPLBACKEND=Agg VECLIB_MAXIMUM_THREADS=1
        mkdir -p runs/G
        one g-tilt-scope runs/G/tilt-scope 360 -I probes/G/tilt_scope.py "$root"
        test -z "$(git -C "$root" status --porcelain)"
        test "$(cat runs/G/tilt-scope.status)" = 0 ;;
    g-density-review)
        test -f "$root/tests/parallel.py"
        test -f "$root/tests/studies/refuter_calibration_band.py"
        export PYTHONPATH="$root:$root/src" VECLIB_MAXIMUM_THREADS=1
        mkdir -p runs/evidence
        one g-density-review runs/evidence/g-density-review 900 probes/G/density_review.py
        test "$(cat runs/evidence/g-density-review.status)" = 0
        test -z "$(git -C "$root" status --porcelain)" ;;
    rmain-gband-*)
        export R_DEST="$dest" PYTHONPATH="$root:$root/src" VECLIB_MAXIMUM_THREADS=1
        exec "$py" -B -u probes/G/band_worker.py "$root" "$SECONDS" "$@" ;;
    g-band-read-*)
        export PYTHONPATH="$root:$root/src" VECLIB_MAXIMUM_THREADS=1 G_BAND_ROOT="$root"
        mkdir -p runs/G-band-read
        one "$job" "runs/G-band-read/$job" 600 probes/G/band_read.py "${@:2}"
        test "$(cat "runs/G-band-read/$job.status")" = 0 ;;
    g-band-pilot)
        test -f "$root/tests/parallel.py"
        test -f "$root/tests/studies/refuter_calibration_band.py"
        export PYTHONPATH="$root:$root/src" VECLIB_MAXIMUM_THREADS=1
        mkdir runs/G-band-pilot
        echo "pilot-setup-seconds $SECONDS"
        for gb_cell in PJ1 LJ1 summary; do
            mkdir "runs/G-band-pilot/$gb_cell"
            for gb_i in 0 1 2; do
                if [[ $gb_cell == summary && $gb_i != 0 ]]; then continue; fi
                gb_cap=$((2600 - SECONDS))
                (( gb_cap > 40 )) || exit 75
                gb_limit=$((gb_cap - 25))
                gb_base="runs/G-band-pilot/$gb_cell/$gb_i"
                one "gb-${gb_cell,,}-$gb_i" "$gb_base" "$gb_cap" \
                    probes/G/band_pilot_watch.py "$gb_cell" "$gb_i" "$2" "$root" "$gb_limit"
                test "$(cat "$gb_base.status")" = 0
            done
        done
        echo "pilot-total-seconds $SECONDS"
        test "$SECONDS" -lt 2700 ;;
    g-band-fixed)
        test -f "$root/tests/parallel.py"
        test -f "$root/tests/studies/refuter_calibration_band.py"
        export PYTHONPATH="$root:$root/src" VECLIB_MAXIMUM_THREADS=1
        mkdir -p runs/evidence
        one g-band-fixed runs/evidence/g-band-fixed 900 probes/G/band_fixed.py
        test "$(cat runs/evidence/g-band-fixed.status)" = 0
        test -z "$(git -C "$root" status --porcelain)" ;;
    tilt-iquit)
        mkdir runs/G-iquit
        one tilt-iquit runs/G-iquit/tilt 360 -I probes/G/iquit.py "$2"
        test "$(cat runs/G-iquit/tilt.status)" = 0
        test -z "$(git -C "$root" status --porcelain)" ;;
    a-availability-supplement)
        mkdir runs/A-availability-supplement
        for kind in source wheel; do
            py="$HOME/work/env/bin/python"
            if [[ $kind == wheel ]]; then py="$HOME/work/wheel/bin/python"; fi
            prefix="runs/A-availability-supplement/$kind"
            one "availability-supplement-$kind" "$prefix" 180 -I probes/A/availability_supplement.py map "$kind" "$2" "$root"
            test -z "$(git -C "$root" status --porcelain)"
            case "$(cat "$prefix.status")" in
                0|2) test -s "$prefix.jsonl" && tail -1 "$prefix.jsonl" | grep -q '^{"case": "end",' || exit 75 ;;
                *) exit 75 ;;
            esac
        done
        for status in runs/A-availability-supplement/*.status; do test "$(cat "$status")" = 0; done ;;
    a-availability-resume)
        mkdir runs/A-availability-resume
        for mode in runtime map; do
            limit=120
            if [[ $mode == map ]]; then limit=480; fi
            for kind in source wheel; do
                py="$HOME/work/env/bin/python"
                if [[ $kind == wheel ]]; then py="$HOME/work/wheel/bin/python"; fi
                prefix="runs/A-availability-resume/$mode-$kind"
                one "availability-resume-$mode-$kind" "$prefix" "$limit" -I probes/A/availability_recovery.py "$mode" "$kind" "$2" "$root"
                test -z "$(git -C "$root" status --porcelain)"
                case "$(cat "$prefix.status")" in
                    0|2) test -s "$prefix.jsonl" && tail -1 "$prefix.jsonl" | grep -q '^{"case": "end",' || exit 75 ;;
                    *) exit 75 ;;
                esac
            done
        done
        for status in runs/A-availability-resume/*.status; do test "$(cat "$status")" = 0; done ;;
    a-availability)
        mkdir runs/A-availability
        for mode in runtime map; do
            limit=120
            if [[ $mode == map ]]; then limit=480; fi
            for kind in source wheel; do
                py="$HOME/work/env/bin/python"
                if [[ $kind == wheel ]]; then py="$HOME/work/wheel/bin/python"; fi
                prefix="runs/A-availability/$mode-$kind"
                one "availability-$mode-$kind" "$prefix" "$limit" -I probes/A/availability.py "$mode" "$kind" "$2" "$root"
                test -z "$(git -C "$root" status --porcelain)"
                case "$(cat "$prefix.status")" in
                    0|2) test -s "$prefix.jsonl" && tail -1 "$prefix.jsonl" | grep -q '^{"case": "end",' || exit 75 ;;
                    *) exit 75 ;;
                esac
            done
        done
        for status in runs/A-availability/*.status; do test "$(cat "$status")" = 0; done ;;
    a-narration)
        mkdir runs/A-narration
        one narration-source runs/A-narration/source 360 -I probes/A/narration.py source "$2" "$root"
        test -z "$(git -C "$root" status --porcelain)"
        py="$HOME/work/wheel/bin/python"
        one narration-wheel runs/A-narration/wheel 360 -I probes/A/narration.py wheel "$2" "$root"
        test "$(cat runs/A-narration/source.status)" = 0
        test "$(cat runs/A-narration/wheel.status)" = 0
        test -z "$(git -C "$root" status --porcelain)" ;;
    f-node)
        mkdir runs/F-node
        one f-node runs/F-node/check 240 -I probes/F/node_check.py
        test "$(cat runs/F-node/check.status)" = 0
        test ! -s runs/F-node/check.stderr
        test -z "$(git -C "$root" status --porcelain)" ;;
    f-memory)
        mkdir runs/F-public-memory
        one f-memory runs/F-public-memory/check 480 probes/F/public_memory.py
        test "$(cat runs/F-public-memory/check.status)" = 0
        test -z "$(git -C "$root" status --porcelain)" ;;
    rcomp-*) source probes/R/complements/run.sh ;;
    r-fold-challenge)
        one r-fold-repeat runs/R/fold-repeat 180 -I probes/R/cluster_fold.py
        test "$(cat runs/R/fold-repeat.status)" = 0
        one r-fold-challenge runs/R/fold-challenge 180 -I probes/R/fold_challenge.py
        test "$(cat runs/R/fold-challenge.status)" = 0
        ;;
    r-cluster-fold)
        one r-cluster-fold runs/R/cluster-fold 180 -I probes/R/cluster_fold.py
        test "$(cat runs/R/cluster-fold.status)" = 0
        ;;
    derived-review)
        mkdir runs/C-derived-review
        one derived-review runs/C-derived-review/probe 180 -I probes/C/derived_review.py "$root"
        test "$(cat runs/C-derived-review/probe.status)" = 0
        test -z "$(git -C "$root" status --porcelain)" ;;
    contrast-review)
        test -d runs/C
        one contrast-review runs/C/contrast-review 480 -I probes/C/contrast_review.py "$2"
        test "$(cat runs/C/contrast-review.status)" = 0
        test -z "$(git -C "$root" status --porcelain)" ;;
    journey-checks)
        test -d runs/C
        for name in hospital uplift visits event dose; do
            (( SECONDS + 540 <= 3300 )) || exit 75
            one "journey-$name" "runs/C/journey-$name" 480 -I "probes/C/journey_$name.py" "$root"
            test "$(cat "runs/C/journey-$name.status")" = 0
            test -s "runs/C/journey-$name.jsonl"
            test -z "$(git -C "$root" status --porcelain)"
        done ;;
    postfit-panel)
        test -d runs/C
        one postfit-panel runs/C/postfit-panel 360 -I probes/C/postfit_panel.py "$2"
        test "$(cat runs/C/postfit-panel.status)" = 0
        test -z "$(git -C "$root" status --porcelain)" ;;
    postfit)
        test -d runs/C
        one postfit-scalar runs/C/postfit-scalar 480 -I probes/C/postfit_scalar.py "$2"
        one postfit-replay runs/C/postfit-replay 480 -I probes/C/postfit_replay.py "$2"
        test "$(cat runs/C/postfit-scalar.status)" = 0
        test "$(cat runs/C/postfit-replay.status)" = 0
        test -z "$(git -C "$root" status --porcelain)" ;;
    crossings)
        test -d runs/C
        one crossings-data runs/C/crossings-data 300 -I probes/C/crossings_data.py "$2"
        one crossings-state runs/C/crossings-state 300 -I probes/C/crossings_state.py "$2"
        test "$(cat runs/C/crossings-data.status)" = 0
        test "$(cat runs/C/crossings-state.status)" = 0
        test -z "$(git -C "$root" status --porcelain)" ;;
    auxiliary)
        test -d runs/C
        one auxiliary runs/C/auxiliary 300 -I probes/C/auxiliary.py "$2"
        test "$(cat runs/C/auxiliary.status)" = 0
        test ! -s runs/C/auxiliary.stderr ;;
    riesz-witness)
        mkdir runs/R-riesz-witness
        one riesz-witness runs/R-riesz-witness/replay 500 -I probes/R/riesz_witness.py "$2"
        test "$(cat runs/R-riesz-witness/replay.status)" = 0
        test ! -s runs/R-riesz-witness/replay.stderr
        test "$(wc -l < runs/R-riesz-witness/replay.jsonl)" = 2 ;;
    serious-witness)
        mkdir runs/R-serious-witness
        one serious-witness runs/R-serious-witness/replay 300 -I probes/R/serious_witness.py "$2"
        test "$(cat runs/R-serious-witness/replay.status)" = 0
        test ! -s runs/R-serious-witness/replay.stderr
        test "$(wc -l < runs/R-serious-witness/replay.jsonl)" = 3 ;;
    dose-witness)
        one dose-witness runs/R-dose/witness 900 -I probes/R/dose_witness.py "$root" "$2"
        test "$(cat runs/R-dose/witness.status)" = 0
        test ! -s runs/R-dose/witness.stderr
        test "$(wc -l < runs/R-dose/witness.jsonl)" -eq 19 ;;
    dose-recount)
        one dose-recount runs/R-dose/recount 1800 -I probes/R/dose_recount.py "$2"
        test "$(cat runs/R-dose/recount.status)" = 0
        test ! -s runs/R-dose/recount.stderr ;;
    dose-support-plan)
        test -d runs/R-dose
        one dose-support-plan runs/R-dose/support-plan 300 -I probes/R/dose_support_plan.py "$2"
        test "$(cat runs/R-dose/support-plan.status)" = 0
        test ! -s runs/R-dose/support-plan.stderr ;;
    dose-smoke)
        one dose-smoke runs/R-dose/smoke 150 probes/R/dose_smoke.py "$2"
        test "$(cat runs/R-dose/smoke.status)" = 0 ;;
    rmain-x164-*) export R_DEST="$dest"; exec "$py" -B -u probes/R/long_sampling_panel_worker.py "$root" "$SECONDS" "$@" ;;
    rmain-x165-confirm-a) export R_DEST="$dest"; exec "$py" -B -u probes/R/long_confirm165_worker.py "$root" "$SECONDS" "$@" ;;
    rmain-x165-glm-a) export R_DEST="$dest"; exec "$py" -B -u probes/R/sn_main_worker.py "$root" "$SECONDS" "$@" ;;
    rmain-x165-*) export R_DEST="$dest"; exec "$py" -B -u probes/R/long_sampling_worker.py "$root" "$SECONDS" "$@" ;;
    rmain-e-plus-confirm-a) export R_DEST="$dest"; exec "$py" -B -u probes/E/plus_confirm_worker.py "$root" "$SECONDS" "$@" ;;
    rmain-e-plus-a) export R_DEST="$dest"; exec "$py" -B -u probes/E/plus_worker.py "$root" "$SECONDS" "$@" ;;
    rmain-*) source briefs/R-windows.sh ;;
    scope) source briefs/scope.sh ;;
    b2-wide-*) source briefs/B2-wide-release.sh ;;
    b2-pilot-*) source briefs/B2-supervisor.sh ;;
    evidence) source briefs/evidence.sh ;;
    e-plus-confirm-read)
        one e-plus-confirm-read runs/E-plus-confirm/read 720 -I probes/E/plus_confirm_read.py "$2" "$3"
        test "$(cat runs/E-plus-confirm/read.status)" = 0
        test ! -s runs/E-plus-confirm/read.stderr ;;
    e-plus-recount)
        test -s runs/E-plus-main/read.jsonl
        one e-plus-recount runs/E-plus-main/recount 720 -I probes/E/plus_recount.py "$2"
        test "$(cat runs/E-plus-main/recount.status)" = 0
        test ! -s runs/E-plus-main/recount.stderr
        test -z "$(git -C "$root" status --porcelain)" ;;
    e-plus-guide)
        mkdir runs/E-plus-guide
        one e-plus-guide runs/E-plus-guide/guide 240 -I probes/E/plus_guide.py "$2"
        test "$(cat runs/E-plus-guide/guide.status)" = 0
        test ! -s runs/E-plus-guide/guide.stderr
        test -z "$(git -C "$root" status --porcelain)" ;;
    e-plus-confirm-recount)
        one e-plus-confirm-recount runs/E-plus-confirm/recount 720 -I probes/E/plus_confirm_recount.py "$2"
        test "$(cat runs/E-plus-confirm/recount.status)" = 0
        test ! -s runs/E-plus-confirm/recount.stderr ;;
    e-plus-display)
        mkdir runs/E-plus-display
        one e-plus-display runs/E-plus-display/display 240 -I probes/E/plus_display.py "$2"
        test "$(cat runs/E-plus-display/display.status)" = 0
        test ! -s runs/E-plus-display/display.stderr
        test -z "$(git -C "$root" status --porcelain)" ;;
    e-plus-read)
        one e-plus-read runs/E-plus-main/read 720 -I probes/E/plus_read.py "$2" "$3"
        test "$(cat runs/E-plus-main/read.status)" = 0
        test ! -s runs/E-plus-main/read.stderr ;;
    e-plus-pilot)
        mkdir runs/E-plus-pilot
        one e-plus-pilot runs/E-plus-pilot/pilot 240 -I probes/E/plus_pilot.py pilot "$2"
        test "$(cat runs/E-plus-pilot/pilot.status)" = 0 ;;
    support-ledger)
        test -d runs/evidence
        test ! -e runs/D-full
        one full runs/evidence/full 300 -I probes/D/full.py "$root"
        if [[ -d runs/D-full ]]; then save_part full-tables runs/D-full/*; fi
        test -z "$(git -C "$root" status --porcelain)"
        test "$(cat runs/evidence/full.status)" = 0
        test ! -s runs/evidence/full.stderr
        test "$(wc -l < runs/D-full/rows.jsonl)" -eq 459 ;;
    support-guard-review)
        test -d runs/evidence
        one guard-review runs/evidence/guard-review 600 -I probes/D/guard_review.py "$root"
        test -z "$(git -C "$root" status --porcelain)"
        test "$(cat runs/evidence/guard-review.status)" = 0 ;;
    support-few-review)
        test -d runs/evidence
        one few-review runs/evidence/few-review 600 -I probes/D/few_review.py "$root"
        test -z "$(git -C "$root" status --porcelain)"
        test "$(cat runs/evidence/few-review.status)" = 0 ;;
    support-witness)
        mkdir runs/review-witness
        test "$(git hash-object probes/D/arm_scope.py)" = b61f93a7ac0e8dae69482007761bb75adff089da
        test "$(git hash-object probes/D/guard_scope.py)" = 71957a69c9a51f98155e8ec18b78bffdf4d5f527
        test "$(git hash-object probes/C/contrast_review.py)" = 4d57347f4c04faf965a06e20628b24a0d848dd5b
        one witness-arm runs/review-witness/arm 600 -I probes/D/arm_scope.py "$root"
        test "$(cat runs/review-witness/arm.status)" = 0
        one witness-guard runs/review-witness/guard 600 -I probes/D/guard_scope.py "$root"
        test "$(cat runs/review-witness/guard.status)" = 0
        one witness-contrast runs/review-witness/contrast 480 -I probes/C/contrast_witness.py
        test "$(cat runs/review-witness/contrast.status)" = 0
        test -z "$(git -C "$root" status --porcelain)" ;;
    support-target-review)
        export MPLBACKEND=Agg VECLIB_MAXIMUM_THREADS=1
        mkdir runs/target-review
        test "$(git hash-object probes/G/tilt_scope.py)" = 95e9b301d74eaacdef3f707ac1d8940a7b82026c
        test "$(git hash-object probes/D/boot_targets.py)" = 05829d56675c6aeea2de1a0555b0054c5665d197
        test "$(git hash-object probes/D/band_targets.py)" = be9e6154767b3cce8aaaa90b753cb0343ce01922
        one review-tilt runs/target-review/tilt 360 -I probes/G/tilt_scope.py "$root"
        test -z "$(git -C "$root" status --porcelain)"
        test "$(cat runs/target-review/tilt.status)" = 0
        test "$(wc -l < runs/target-review/tilt.jsonl)" -eq 89
        one review-boot runs/target-review/boot 600 -I probes/D/boot_targets.py "$root"
        test -z "$(git -C "$root" status --porcelain)"
        test "$(cat runs/target-review/boot.status)" = 0
        test "$(wc -l < runs/target-review/boot.jsonl)" -eq 6
        one review-band runs/target-review/band 600 -I probes/D/band_targets.py "$root"
        test -z "$(git -C "$root" status --porcelain)"
        test "$(cat runs/target-review/band.status)" = 0
        test "$(wc -l < runs/target-review/band.jsonl)" -eq 8 ;;
    support-band-targets)
        test -d runs/evidence
        one band-targets runs/evidence/band-targets 600 -I probes/D/band_targets.py "$root"
        test -z "$(git -C "$root" status --porcelain)"
        test "$(cat runs/evidence/band-targets.status)" = 0
        test "$(wc -l < runs/evidence/band-targets.jsonl)" -eq 8 ;;
    support-boot-targets)
        test -d runs/evidence
        one boot-targets runs/evidence/boot-targets 600 -I probes/D/boot_targets.py "$root"
        test -z "$(git -C "$root" status --porcelain)"
        test "$(cat runs/evidence/boot-targets.status)" = 0
        test "$(wc -l < runs/evidence/boot-targets.jsonl)" -eq 6 ;;
    support-survival)
        test -d runs/evidence
        one survival-scope runs/evidence/survival-scope 900 -I probes/D/survival_scope.py "$root"
        test -z "$(git -C "$root" status --porcelain)"
        test "$(cat runs/evidence/survival-scope.status)" = 0
        test "$(wc -l < runs/evidence/survival-scope.jsonl)" -eq 7 ;;
    support-surv-review)
        test -d runs/evidence
        test "$(git hash-object probes/D/survival_scope.py)" = 6c023867e8653181d8dfdbc54736f84e58be6daf
        one survival-scope-review runs/evidence/survival-scope-review 900 -I probes/D/survival_scope.py "$root"
        test -z "$(git -C "$root" status --porcelain)"
        test "$(cat runs/evidence/survival-scope-review.status)" = 0
        test "$(wc -l < runs/evidence/survival-scope-review.jsonl)" -eq 7 ;;
    support-full)
        test -d runs/evidence
        one arm-scope runs/evidence/arm-scope 600 -I probes/D/arm_scope.py "$root"
        test -z "$(git -C "$root" status --porcelain)"
        test "$(cat runs/evidence/arm-scope.status)" = 0
        test ! -s runs/evidence/arm-scope.stderr
        test "$(wc -l < runs/evidence/arm-scope.jsonl)" -eq 17
        one guard-scope runs/evidence/guard-scope 600 -I probes/D/guard_scope.py "$root"
        test -z "$(git -C "$root" status --porcelain)"
        test "$(cat runs/evidence/guard-scope.status)" = 0
        test ! -s runs/evidence/guard-scope.stderr
        test "$(wc -l < runs/evidence/guard-scope.jsonl)" -eq 9 ;;
    derivative-review)
        mkdir runs/D-derivative-review
        one derivative-review runs/D-derivative-review/recheck 480 probes/D/derivative_review.py
        test "$(cat runs/D-derivative-review/recheck.status)" = 0
        test ! -s runs/D-derivative-review/recheck.stderr ;;
    support-limits)
        test -d runs/evidence
        one limits runs/evidence/limits 600 -I probes/D/limits.py "$root"
        test -z "$(git -C "$root" status --porcelain)"
        test "$(cat runs/evidence/limits.status)" = 0
        test ! -s runs/evidence/limits.stderr ;;
    support-g10)
        test -d runs/evidence
        one scope-g10 runs/evidence/scope-g10 300 probes/D/scope_g10.py "$root"
        test -z "$(git -C "$root" status --porcelain)"
        test "$(cat runs/evidence/scope-g10.status)" = 0
        test ! -s runs/evidence/scope-g10.stderr ;;
    support-review-targets)
        mkdir runs/review-D-new-targets
        one review-targets runs/review-D-new-targets/targets 600 probes/D/new_targets.py "$root"
        test -z "$(git -C "$root" status --porcelain)"
        test "$(cat runs/review-D-new-targets/targets.status)" = 0
        test ! -s runs/review-D-new-targets/targets.stderr ;;
    support-new-targets)
        test -d runs/evidence
        one new-targets runs/evidence/new-targets 600 probes/D/new_targets.py "$root"
        test -z "$(git -C "$root" status --porcelain)"
        test "$(cat runs/evidence/new-targets.status)" = 0
        test ! -s runs/evidence/new-targets.stderr ;;
    support-scope-residual)
        test ! -e runs/D-residual
        test -f runs/D-scope/checks.json
        one scope-residual runs/evidence/scope-residual 600 probes/D/scope_residual.py "$root"
        shopt -s nullglob
        tables=(runs/D-residual/*)
        if (( ${#tables[@]} )); then save_part residual-tables "${tables[@]}"; fi
        test -z "$(git -C "$root" status --porcelain)"
        test "$(cat runs/evidence/scope-residual.status)" = 0
        test ! -s runs/evidence/scope-residual.stderr
        test "${#tables[@]}" = 4
        for table in runs/D-residual/{records.jsonl,sources.jsonl,rows.md,checks.json}; do
            test -s "$table" && test ! -L "$table" || exit 75
        done ;;
    support-scope-supplement)
        test ! -e runs/D-supplement
        test -f runs/D-scope/checks.json
        one scope-supplement runs/evidence/scope-supplement 600 probes/D/scope_supplement.py "$root"
        shopt -s nullglob
        tables=(runs/D-supplement/*)
        if (( ${#tables[@]} )); then save_part supplement-tables "${tables[@]}"; fi
        test -z "$(git -C "$root" status --porcelain)"
        test "$(cat runs/evidence/scope-supplement.status)" = 0
        test ! -s runs/evidence/scope-supplement.stderr
        test "${#tables[@]}" = 4
        for table in runs/D-supplement/{issues.jsonl,links.jsonl,weak.md,checks.json}; do
            test -s "$table" && test ! -L "$table" || exit 75
        done ;;
    support-scope-fixed)
        test ! -e runs/D-scope
        mkdir -p runs/evidence
        one scope-fixed runs/evidence/scope-fixed 600 probes/D/scope.py "$root"
        shopt -s nullglob
        tables=(runs/D-scope/*)
        if (( ${#tables[@]} )); then save_part scope-tables "${tables[@]}"; fi
        test -z "$(git -C "$root" status --porcelain)"
        test "$(cat runs/evidence/scope-fixed.status)" = 0
        test ! -s runs/evidence/scope-fixed.stderr
        test "${#tables[@]}" = 5
        for table in runs/D-scope/{cells.jsonl,options.jsonl,studies.jsonl,rows.md,checks.json}; do
            test -s "$table" && test ! -L "$table" || exit 75
        done ;;
    support-*) source briefs/support.sh ;;
    historical-*) source briefs/historical.sh ;;
    dose-pilot)
        test -f ../library-audit-2026-12-06/evidence/X158/probes/common.py
        test -f ../library-audit-2026-12-06/evidence/X158/studies/a1/law.py
        mkdir runs/R-dose
        one dose-pilot runs/R-dose/pilot 900 probes/R/dose.py pilot "$root"
        test "$(cat runs/R-dose/pilot.status)" = 0 ;;
    finalslice-*) source probes/R/final_slice.sh ;;
    verify-tally)
        one x151-tally runs/R-verify/tally 420 reviews/X151-verify2.py
        test "$(cat runs/R-verify/tally.status)" = 0 ;;
    scale-grouped-1a-*) source briefs/H-grouped-1a.sh ;;
    scale-routes-hfinal-*)
        [[ $# == 3 && $3 =~ ^(check|r1|partial|final)$ && $job =~ ^scale-routes-hfinal-$3-[a-z0-9]+$ ]] || exit 64
        export PYTHONHASHSEED=0
        mkdir -p runs/H-final
        one "$job" "runs/H-final/$job" 600 probes/H2/post_final.py "$3"
        test "$(cat "runs/H-final/$job.status")" = 0
        test ! -s "runs/H-final/$job.stderr"
        test -s "runs/H-final/$job.jsonl" ;;
    scale-routes-*)
        [[ $# == 3 && $3 =~ ^(check|partial|pilot|final)$ && $job == "scale-routes-$3" ]] || exit 64
        export PYTHONHASHSEED=0
        mkdir -p runs/H-routes
        one "$job" "runs/H-routes/$job" 600 probes/H2/post_routes.py "$3"
        test "$(cat "runs/H-routes/$job.status")" = 0
        test ! -s "runs/H-routes/$job.stderr"
        test -s "runs/H-routes/$job.jsonl" ;;
    scale-read-l0|scale-read-l1)
        [[ "$3" == L[01] && $job == "scale-read-${3,,}" ]] || exit 64
        one "h-read-${3,,}" "runs/H-ladder-2/summary-$3" 120 probes/H1/axis_summary.py "$3"
        test "$(cat "runs/H-ladder-2/summary-$3.status")" = 0
        test ! -s "runs/H-ladder-2/summary-$3.stderr"
        test "$(wc -l < "runs/H-ladder-2/summary-$3.jsonl")" = 88 ;;
    scale-threads)
        export PYTHONHASHSEED=0
        printf '%s\n' 'lightgbm==4.7.0 --hash=sha256:d23e922acd891e77212e4d0fbcee9ba973c96dee479491341d05ba595357ebb7' | uv pip install -p "$py" --no-deps --require-hashes --only-binary :all: -r -
        mkdir runs/H-threads
        for cell in blas2 blas1 light2 light1 cat2 cat1 explicit default; do
            file="runs/H-threads/$cell"
            one "h-threads-$cell" "$file" 120 probes/H1/threads.py "$cell"
            test "$(cat "$file.status")" = 0
            test ! -s "$file.stderr"
            test "$(wc -l < "$file.jsonl")" = 3
        done ;;
    scale-buffer)
        export PYTHONHASHSEED=0
        for route in control med imed; do
            file="runs/H-ladder-2/buffer-$route"
            one "h-buffer-$route" "$file" 300 probes/H1/buffer.py "$route"
            test "$(cat "$file.status")" = 0
            test ! -s "$file.stderr"
            test "$(wc -l < "$file.jsonl")" = 3
        done ;;
    scale-mid-summary)
        one h-mid runs/H-ladder-2/release-mid 120 probes/H1/axis_mid.py
        test "$(cat runs/H-ladder-2/release-mid.status)" = 0 ;;
    verify-sampling)
        test -f runs/R-primary-main/logs/rmain-a/known-summary.status
        test -f runs/R-primary-main/logs/rmain-confirm-a/tail15-summary.status
        mkdir runs/R-verify
        one x151-check runs/R-verify/independent 420 reviews/X151-verify.py
        test "$(cat runs/R-verify/independent.status)" = 0
        export PYTHONPATH="$root:$root/src"
        one repeat-band runs/R-verify/repeat-band 420 reviews/band-repeat.py
        test "$(cat runs/R-verify/repeat-band.status)" = 0 ;;
    rhc-diagnostic)
        one rhc-diagnostic runs/G-worked/rhc-diagnostic 420 probes/G/rhc_diagnostic.py
        test "$(cat runs/G-worked/rhc-diagnostic.status)" = 0 ;;
    pension-fixed)
        one pension-fixed runs/G-worked/pension-fixed 600 probes/G/pension_fixed.py tmle
        one pension-npm runs/G-worked/pension-npm 1000 probes/G/pension_fixed.py npm
        test "$(cat runs/G-worked/pension-fixed.status)" = 0
        test "$(cat runs/G-worked/pension-npm.status)" = 0 ;;
    pension-reader)
        one pension-reader runs/G-worked/pension-reader 1200 probes/G/worked.py pension
        one rhc runs/G-worked/rhc 420 probes/G/rhc_worked.py
        test "$(cat runs/G-worked/pension-reader.status)" = 0
        test "$(cat runs/G-worked/rhc.status)" = 0 ;;
    worked-check)
        mkdir runs/G-worked
        one f-variance runs/F-core/variance 60 probes/F/core_variance.py
        one long-pilot-check runs/R-long-sampling/check 180 probes/R/long_sampling_check.py
        one dvds runs/G-worked/dvds 300 probes/G/worked.py dvds
        one pension runs/G-worked/pension 1200 probes/G/worked.py pension
        test "$(cat runs/F-core/variance.status)" = 0
        test "$(cat runs/G-worked/dvds.status)" = 0
        test "$(cat runs/G-worked/pension.status)" = 0
        test "$(cat runs/R-long-sampling/check.status)" = 0 ;;
    core-check)
        mkdir runs/F-core
        one f-core runs/F-core/check 300 probes/F/core_check.py
        test "$(cat runs/F-core/check.status)" = 0 ;;
    dose-summary)
        one dose-check runs/R-dose/check 120 probes/R/dose_check.py
        test "$(cat runs/R-dose/check.status)" = 0 ;;
    long-sampling-*) source briefs/R-long-sampling.sh ;;
    long-read165)
        one long-read165 runs/R-long-x165/read165 480 -I probes/R/long_sampling_read165.py
        test "$(cat runs/R-long-x165/read165.status)" = 0 ;;
    long-read164)
        one long-read164 runs/R-long-x164/read164 780 -I probes/R/long_sampling_read164.py
        test "$(cat runs/R-long-x164/read164.status)" = 0 ;;
    long-confirm-read165)
        one long-confirm-read165 runs/R-long-confirm165/read165 780 -I probes/R/long_confirm165_read.py "$3" "$4"
        test "$(cat runs/R-long-confirm165/read165.status)" = 0 ;;
    long-sn-pilot)
        mkdir runs/R-sn-pilot
        one long-sn-pilot runs/R-sn-pilot/pilot 240 -I probes/R/sn_correct.py pilot "$2"
        test "$(cat runs/R-sn-pilot/pilot.status)" = 0 ;;
    long-recount165)
        one long-recount165 runs/R-long-confirm165/recount 180 -I reviews/X165-recount.py
        test "$(cat runs/R-long-confirm165/recount.status)" = 0
        test ! -s runs/R-long-confirm165/recount.stderr ;;
    long-sn-assess)
        mkdir runs/R-sn-assess
        one long-sn-assess runs/R-sn-assess/assess 180 reviews/X165-assess.py
        test "$(cat runs/R-sn-assess/assess.status)" = 0
        test ! -s runs/R-sn-assess/assess.stderr ;;
    long-sn-read)
        one long-sn-read runs/R-sn-main/read 720 -I probes/R/sn_main_read.py "$2" "$3"
        test "$(cat runs/R-sn-main/read.status)" = 0 ;;
    long-sn-glm-recount)
        one long-sn-glm-recount runs/R-sn-main/recount 180 -I reviews/SN-glm-recount.py
        test "$(cat runs/R-sn-main/recount.status)" = 0
        test ! -s runs/R-sn-main/recount.stderr ;;
    long-*) source probes/R/long.sh ;;
    policy-*) source probes/R/policy.sh ;;
    res-late-warnings-capped)
        test "$(git rev-parse HEAD:./runs/R-swap-warning)" = 26d86c94fb71f3587e8823883bfa24babf3ab811
        test "$(git rev-parse HEAD:./runs/wave-res-late-warnings.txt)" = f3e1dcf801c8b9f657f7637d5408697ce44cba5e
        git diff --quiet HEAD -- runs/R-swap-warning runs/wave-res-late-warnings.txt
        one warn-capped runs/R-swap-warning/capped 90 -I probes/R/swap_warnings.py capped
        test -z "$(git -C "$root" status --porcelain)"
        test "$(cat runs/R-swap-warning/capped.status)" = 0
        test "$(wc -l < runs/R-swap-warning/capped.jsonl)" = 6 ;;
    res-late-warnings)
        mkdir runs/R-swap-warning
        for cell in uncapped capped; do
            file="runs/R-swap-warning/$cell"
            one "warn-$cell" "$file" 90 -I probes/R/swap_warnings.py "$cell"
            test -z "$(git -C "$root" status --porcelain)"
            test "$(cat "$file.status")" = 0
            test "$(wc -l < "$file.jsonl")" = 6
        done ;;
    res-late-*) source probes/R/res_late.sh ;;
    res-early-*) source probes/R/res_early.sh ;;
    rmid-*) source probes/R/res_mid.sh ;;
    rsearch-*) source probes/R/search_warning.sh ;;
    rscale-*) source probes/R/scale.sh ;;
    odds-*) source probes/R/odds.sh ;;
    recovered-*) source probes/R/recovered.sh ;;
    scale-summary)
        one h-release runs/H-ladder-2/release-early 120 probes/H1/axis_release.py
        test "$(cat runs/H-ladder-2/release-early.status)" = 0 ;;
    scale-post-main-*) source briefs/H-post-main.sh ;;
    scale-post-*) limit_s=$3; source briefs/H-post.sh ;;
    scale2-*) limit_s=$3; source briefs/H-ladder-2.sh ;;
    scale1)
        mkdir runs/review1
        one screen runs/review1/screen 120 reviews/C/screen.py
        one ties runs/review1/ties 180 reviews/H2-ties.py
        one band runs/review1/band 180 reviews/B6-band.py
        test -z "$(git -C "$root" status --porcelain)"
        for level in L0 L1; do
            for family in point cond tilt shift long surv med imed; do
                if (( SECONDS > 7000 )); then exit 75; fi
                file="runs/H-ladder-pilot/$family-$level-10000-100.jsonl"
                test ! -e "$file"
                test "$(git -C "$root" rev-parse HEAD)" = "$pin"
                echo "starting $family $level"
                rc=0
                "$py" -B -u probes/H1/ladder.py "$family" "$level" 10000 100 || rc=$?
                test -z "$(git -C "$root" status --porcelain)"
                printf '%s\n' "$rc" > "$file.status"
                save_part "$family-${level,,}" "$file" "$file.status"
                if (( rc != 0 )); then exit "$rc"; fi
                "$py" - "$file" <<'PY'
import json, sys
with open(sys.argv[1]) as f:
    rows = list(map(json.loads, f))
assert [r["stage"] for r in rows] == ["environment","plan"] + ["estimate"]*4 + ["summary"]
assert rows[-1]["status"] == "completed" and rows[-1]["counts_match"]
assert [r["i"] for r in rows[2:6]] == list(range(4))
assert all(r["overhead"] >= 0 and r["learner"] >= 0 and r["peak"] >= r["base"] for r in rows[2:6])
PY
            done
        done
        ;;
    seams)
        mkdir runs/seams
        for j in 2 6 10 18 24; do
            one "ties-$j" "runs/seams/ties-$j" 150 probes/H2/continuation_ties.py "$j"
        done
        one dose runs/seams/dose 240 probes/B6/program_dose.py
        one routes runs/seams/routes 180 probes/R/continuation_routes.py "$root"
        ;;
    gpilot)
        mkdir runs/G-pilot-v2
        for cell in continuous binary panel descriptive dummy_outcome simulated_outcome plasmode reassignment survival; do
            limit=90
            case "$cell" in reassignment) limit=180 ;; survival) limit=600 ;; esac
            one "${cell//_/-}" "runs/G-pilot-v2/$cell" "$limit" probes/G/calibration.py "$cell"
        done
        ;;
    *) exit 1 ;;
esac
test -z "$(git -C "$root" status --porcelain)"
echo "finished $job"
