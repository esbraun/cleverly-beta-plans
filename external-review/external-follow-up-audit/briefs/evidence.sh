#!/bin/bash
# Source from briefs/short.sh only after checking out the committed run SHA.
set -euo pipefail
mkdir runs/evidence
one laws runs/evidence/laws 150 probes/F/evidence_laws.py "$root"
one verdicts runs/evidence/verdicts 480 probes/F/evidence_replay.py "$root"
test -z "$(git -C "$root" status --porcelain)"
# Follow-up A-2 runs only after the read-only evidence probes and on distinct environments.
for install in source wheel; do
    cd "$HOME/work"
    uv venv --python 3.13 "supp-$install"
    py="$HOME/work/supp-$install/bin/python"
    if [[ $install == source ]]; then
        uv pip install -p "$py" -e 'library[dev,docs]' catboost lightgbm pyarrow polars
        "$py" -c 'import cleverly; assert "/library/src/" in cleverly.__file__'
    else
        uv pip install -p "$py" 'cleverly[all]==0.2.11'
        "$py" -c 'import cleverly; assert "site-packages" in cleverly.__file__'
    fi
    uv pip install -p "$py" torch --index-url https://download.pytorch.org/whl/cpu
    cd "$base"
    one "optional-$install" "runs/evidence/optional-$install" 900 probes/A/supplement.py "$root"
    test -z "$(git -C "$root" status --porcelain)"
done
# B1-2 keeps the source environment with the same readers as B1-1.
py="$HOME/work/supp-source/bin/python"
for name in ate rr; do
    if (( SECONDS+2000 >= 6900 )); then exit 75; fi
    one "hospital-$name" "runs/evidence/hospital-$name" 1800 probes/B1/default_refute.py wide "$name"
    test -z "$(git -C "$root" status --porcelain)"
done
