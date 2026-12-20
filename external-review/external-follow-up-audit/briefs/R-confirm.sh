#!/bin/bash
# Operate from the original plans pin. Only the supervisor and dispatch path change in scratch.
set -euo pipefail
rev=a00696dcaf84a0fbe8d57ef8a4ec494fb4b87d30
[[ $# == 1 && $1 =~ ^rmain-confirm-[a-z0-9-]+$ ]] || exit 64
test "$(git rev-parse HEAD)" = "$rev"
test -z "$(git status --porcelain)"
test "$(git hash-object --no-filters briefs/R_worker.py)" = 30cf0c159ebbf14bbe2dd87016a85906d493ea00
test "$(git hash-object --no-filters briefs/short.sh)" = f68d5c5c6e2bfb6f118656c7a7488b1000700ca4
mkdir "$HOME/confirm"
python3 -B - <<'PY'
from pathlib import Path
import ast
out = Path.home() / "confirm"
src = Path("briefs/R_worker.py").read_text()
assert src.count('"main"') == 4 and src.count("PIN = ") == 1
src = src.replace('"main"', '"confirm"').replace('PIN = ', 'SIZES = {"tail15": 4*SIZES["tail15"]}\nPIN = ')
ast.parse(src)
(out / "R_worker.py").write_text(src)
short = Path("briefs/short.sh").read_text()
target = 'source briefs/R-windows.sh'
assert short.count(target) == 1
dispatch = 'export R_DEST="$dest"; exec "$py" -B -u "$HOME/confirm/R_worker.py" "$root" "$SECONDS" "$@"'
(out / "short.sh").write_text(short.replace(target, dispatch))
PY
bash -n "$HOME/confirm/short.sh"
sha256sum "$HOME/confirm/"{short.sh,R_worker.py}
exec bash "$HOME/confirm/short.sh" "$1" "$rev" 6700 100 tail15
