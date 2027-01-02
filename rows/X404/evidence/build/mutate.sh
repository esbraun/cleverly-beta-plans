set -eu
src=src/cleverly/inference/influence.py
cp "$src" ../original.py
restore() { cp ../original.py "$src"; }
trap restore EXIT
check_failure() {
    python -m pytest -q --tb=short "tests/unit/$1.py::test_spacing_$2" >"../$2.log" 2>&1 && exit 2
    grep '^FAILED' "../$2.log"
    grep '^E ' "../$2.log" | head -10
    restore
}
sed -i 's/variance = self._default_variance() \/ self._unit\*\*2/variance = self._default_variance()/' "$src"
check_failure test_restricted_mean_estimand exact_randomized_halves
sed -i 's/hidden_variance(one, zero, self.alpha) \* self._unit\*\*2/hidden_variance(one, zero, self.alpha)/' "$src"
check_failure test_interval_reference shared_rows_add_hidden_variance_once
cmp "$src" ../original.py
echo 'Restored both mutations'
