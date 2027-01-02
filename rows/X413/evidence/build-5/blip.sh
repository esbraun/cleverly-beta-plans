set -eu
f=src/cleverly/longitudinal/blip.py
cp "$f" ../before-blip.py
trap 'cp ../before-blip.py "$f"' EXIT
sed -i '/^        labelled = label_sparse_rows(estimates, classification)$/a\        return labelled' "$f"
if python -m pytest -q tests/unit/test_capability_row_sweep.py -k 'shown_interval and blip_projection' --tb=short > ../blip.log 2>&1;then exit 1;fi
grep -E '^FAILED| failed,' ../blip.log
