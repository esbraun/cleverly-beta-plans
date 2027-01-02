# Scan checked-out program and prose files. Historical release notes stay intact.
set -eu
paths=(tests/studies tests/canonical tests/diagnostics scripts docs noxfile.py)
if test -d tests/r; then paths+=(tests/r); fi
rg -n --no-heading --max-columns 220 -g '*.py' -g '*.R' -g '*.r' -g '*.md' -g '*.ipynb' '((bootstrap|band|simultaneous|adjusted|pooled|fold_evaluated)_)?support(_label|_reason|_evidence|_limits)\b|OutcomeTailWarning|\bStatus\b|\.support\b|\bsupport\s*=|["\x27]((bootstrap|band|simultaneous|adjusted|pooled|fold_evaluated)_)?support["\x27]|\b(ReplicationRecord|EstimandSummary|total)\(' "${paths[@]}"
