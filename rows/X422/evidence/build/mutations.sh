# Run from the parent of the checkouts, with the locked environment active.
set -eu
row=plans/rows/X422
file=tests/unit/test_estimator_invariances.py
python "$row/evidence/build/witness.py"
if python "$row/evidence/build/witness.py" --centre; then exit 1; fi
python "$row/evidence/build/witness.py"
cd tmle
python -m pytest -q "$file" -k 'iptw or test_coverage'
cp "$file" ../battery.clean
trap 'cp ../battery.clean "$file"' EXIT
sed -i 's/options\["form"\] = "one_step"/options["form"] = "targeted"/' "$file"
if python -m pytest -q "$file::test_invariance[iptw-one_step-Y]"; then exit 1; fi
cp ../battery.clean "$file"
trap - EXIT
python -m pytest -q "$file" -k 'iptw or test_coverage'
