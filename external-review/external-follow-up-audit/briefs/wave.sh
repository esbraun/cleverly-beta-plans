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
if [[ $job == pages || $job == twins ]]; then paths+=(docs tests/unit); fi
git -C library sparse-checkout set "${paths[@]}"
git -C library fetch -q --depth 1 --filter=blob:none origin "$pin"
git -C library checkout -q --detach FETCH_HEAD
test "$(git -C library rev-parse HEAD)" = "$pin"
export UV_PROJECT_ENVIRONMENT=$PWD/env
py=$PWD/env/bin/python
if [[ $job == pages || $job == twins ]]; then
    uv venv --python 3.13 env
    uv pip install -p "$py" -e 'library[dev,docs]' catboost lightgbm pyarrow polars
    uv venv --python 3.13 wheel
    wheel=$PWD/wheel/bin/python
    uv pip install -p "$wheel" 'cleverly[all]==0.2.11'
    "$wheel" -c 'import cleverly; assert "site-packages" in cleverly.__file__'
else
    uv sync --project library --locked --python 3.13 --extra dev
fi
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
{
    echo "$pin"
    uname -sm
    grep '^PRETTY_NAME=' /etc/os-release
    nproc --all
    free -g
    "$py" -B - <<'PY'
import platform, importlib.metadata as m
print(platform.python_version())
for name in ("cleverly", "numpy", "scipy", "pandas", "scikit-learn", "psutil", "polars", "matplotlib"):
    try: print(name, m.version(name))
    except m.PackageNotFoundError: print(name, "absent")
PY
} > "$envfile"
save_part environment "$envfile"
case "$job" in
    hospital)
        timeout 600 "$py" -B reviews/R/recoding.py > reviews/R/recoding.txt
        save_part recoding reviews/R/recoding.txt
        uv venv --python 3.13 "$HOME/work/hospital"
        py=$HOME/work/hospital/bin/python
        uv pip install -p "$py" -e "$root[all]" numpy==2.5.5 pandas==3.1.2 scipy==1.18.1 scikit-learn==1.10.0 matplotlib==3.11.2 psutil==7.2.2
        "$py" -c 'import cleverly; assert "/library/src/" in cleverly.__file__'
        mkdir runs/B1-1
        uv pip list -p "$py" --format freeze | grep -v "^cleverly" > runs/B1-1/packages.txt
        save_part packages runs/B1-1/packages.txt
        for t in ate rr; do
            file=runs/B1-1/$t.txt
            rc=0
            timeout 1200 "$py" -u -B probes/B1/hospital_diagnostics.py wide "$t" > "$file" 2> "$file.stderr" || rc=$?
            echo "$rc" > "$file.status"
            save_part "$t" "$file" "$file.stderr" "$file.status"
            test "$rc" -eq 0
        done
        ;;
    twins) source briefs/A-3.sh ;;
    pages)
        start=$SECONDS
        for i in 8 66 {9..65} 67; do
            for kind in source wheel; do
                if [[ $i == 8 || $i == 66 ]]; then
                    if (( SECONDS-start >= 900 )); then exit 75; fi
                fi
                if (( SECONDS >= 6800 )); then exit 75; fi
                exe=$py
                if [[ $kind == wheel ]]; then exe=$wheel; fi
                printf -v idx '%02d' "$i"
                file=runs/A-1/$kind/$idx.json
                test ! -e "$file"
                test ! -e "${file%.json}.part"
                test "$(git -C "$root" rev-parse HEAD)" = "$pin"
                awk '/MemAvailable/ {exit ($2<3145728)}' /proc/meminfo
                setsid "$exe" -B briefs/A-1.py "$kind" "$root" --only "$i" &
                child=$!
                while kill -0 "$child" 2>/dev/null; do
                    if ! awk '/MemAvailable/ {exit ($2<3145728)}' /proc/meminfo; then
                        kill -TERM -- "-$child"
                        exit 77
                    fi
                    sleep 1
                done
                wait "$child"
                save_part "$kind-$idx" "$file"
            done
        done
        ;;
    *) exit 1 ;;
esac
test -z "$(git -C "$root" status --porcelain)"
echo "finished $job"
