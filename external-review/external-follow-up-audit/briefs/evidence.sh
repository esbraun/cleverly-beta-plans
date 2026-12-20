#!/bin/bash
# Source from briefs/short.sh only after checking out the committed run SHA.
set -euo pipefail
mkdir -p runs/evidence
assign=${3:-laws,verdicts,resolve,options,bootstrap-review,primary-data,rpilot,rsmoke,rwrap,optional-source,optional-wheel,hospital-ate,hospital-rr}
selected() { [[ ,$assign, == *",$1,"* ]]; }

if selected laws; then one laws runs/evidence/laws 150 probes/F/evidence_laws.py "$root"; fi
if selected verdicts; then one verdicts runs/evidence/verdicts 480 probes/F/evidence_replay.py "$root"; fi
test -z "$(git -C "$root" status --porcelain)"
if selected resolve; then
    test ! -e runs/D-2
    one resolve runs/evidence/resolve 300 probes/D/resolve_cells.py "$root"
    shopt -s nullglob
    tables=(runs/D-2/*)
    if (( ${#tables[@]} )); then save_part resolve-tables "${tables[@]}"; fi
    test -z "$(git -C "$root" status --porcelain)"
fi
if selected options; then
    one options runs/evidence/options 600 probes/D/resolve_options.py "$root"
    test -z "$(git -C "$root" status --porcelain)"
fi
if selected bootstrap-review; then
    PYTHONPATH="$root" one bootstrap-review runs/evidence/bootstrap-review 600 reviews/D-bootstrap.py
    test -z "$(git -C "$root" status --porcelain)"
fi
if selected primary-data; then
    one primary-data runs/evidence/primary-data 600 probes/R/primary_data.py
    test -z "$(git -C "$root" status --porcelain)"
fi
if selected rpilot; then
    pilot=runs/R-primary-sampling
    test ! -e "$pilot/pilot"
    one rpilot runs/evidence/rpilot 600 probes/R/primary_sampling.py pilot "$pilot" --jobs 7
    shopt -s nullglob
    pilotfiles=("$pilot"/pilot/*)
    if (( ${#pilotfiles[@]} )); then save_part rpilot-data "${pilotfiles[@]}"; fi
    if [[ $(cat runs/evidence/rpilot.status) == 0 && ${#pilotfiles[@]} == 18 ]]; then
        one rpilot-summary runs/evidence/rpilot-summary 120 probes/R/primary_sampling.py pilot "$pilot" --summary
    fi
    test -z "$(git -C "$root" status --porcelain)"
fi
if selected rsmoke; then
    one rsmoke runs/evidence/rsmoke 150 probes/R/primary_smoke.py "$2"
fi
if selected rwrap; then
    PY="$py" one rwrap runs/evidence/rwrap 180 -c 'import os; os.execlp("bash","bash","briefs/R-smoke.sh")'
fi
# Follow-up A-2 runs only after the read-only evidence probes and on distinct environments.
for install in source wheel; do
    if ! selected "optional-$install"; then
        if [[ "$install" != source ]] || { ! selected hospital-ate && ! selected hospital-rr; }; then continue; fi
    fi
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
    if ! selected "optional-$install"; then cd "$base"; continue; fi
    uv pip install -p "$py" torch --index-url https://download.pytorch.org/whl/cpu
    cd "$base"
    one "optional-$install" "runs/evidence/optional-$install" 900 probes/A/supplement.py "$root"
    test -z "$(git -C "$root" status --porcelain)"
done
# B1-2 keeps the source environment with the same readers as B1-1.
py="$HOME/work/supp-source/bin/python"
for name in ate rr; do
    if ! selected "hospital-$name"; then continue; fi
    if (( SECONDS+2000 >= 6900 )); then exit 75; fi
    one "hospital-$name" "runs/evidence/hospital-$name" 1800 probes/B1/default_refute.py wide "$name"
    test -z "$(git -C "$root" status --porcelain)"
done
