#!/usr/bin/env bash
# Short, deterministic remote execution check. Run once in a fresh private directory.
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export POLARS_MAX_THREADS=1 MPLBACKEND=Agg
pin=e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
audit=2ecef9f4e9869937502696c9da3a135e27986d5b
test ! -e out
test ! -e library
mkdir out
git init -q library
git -C library remote add origin https://github.com/esbraun/cleverly-tmle.git
git -C library config remote.origin.promisor true
git -C library config remote.origin.partialclonefilter blob:none
git -C library sparse-checkout set src
git -C library fetch -q --depth 1 --filter=blob:none origin "$pin"
git -C library checkout -q --detach FETCH_HEAD
test "$(git -C library rev-parse HEAD)" = "$pin"
curl -fsSL "https://raw.githubusercontent.com/esbraun/cleverly-beta-plans/$audit/external-review/external-follow-up-audit/probes/R/continuation_blip.py" -o probe.py
test "$(git hash-object probe.py)" = 83c242b6122ba06ec6c7ec62a2f053344f94ce52
export UV_PROJECT_ENVIRONMENT="$PWD/env"
uv sync --project library --locked --python 3.13 --extra dev
{
  echo "$pin"
  uname -sm
  grep '^PRETTY_NAME=' /etc/os-release
  nproc
  free -g
  env/bin/python -B - <<'PY'
import platform, importlib.metadata as m
print(platform.python_version())
for name in ("cleverly", "numpy", "scipy", "pandas", "scikit-learn", "psutil"):
    print(name, m.version(name))
PY
} >out/environment.txt
timeout 600 env/bin/python -B probe.py library >out/results.txt
test "$(grep -c '^X165-F1/F10 ' out/results.txt)" -eq 9
test -z "$(git -C library status --porcelain)"
