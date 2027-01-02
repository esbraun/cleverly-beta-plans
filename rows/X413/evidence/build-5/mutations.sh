set -eu
file=src/cleverly/effect_curves.py
cp "$file" ../correct.py
trap 'cp ../correct.py "$file"' EXIT
for mutation in 's/w \* h,/w * 1,/' 's/g\[:, col\], gb/gb[:, col], gb/' 's/back = np.linalg.inv(loading.jacobian)/back = axes[index].back @ np.linalg.inv(loading.jacobian)/'; do
 echo "$mutation"
 sed "$mutation" ../correct.py > "$file"
 if python -m pytest -q --tb=short tests/unit/test_cautions.py -k score_limit_readings > ../mut.log 2>&1; then exit 1; fi
 grep -E '^FAILED|^E   assert|^E    assert| failed,' ../mut.log
done
