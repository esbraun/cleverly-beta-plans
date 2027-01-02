# The red directory contains copies of just the two changed test modules.
mkdir -p red
cp tmle/tests/unit/test_{stopping_rule,hazard_targeting_rules}.py red/
export PYTHONPATH="$PWD/base/src:$PWD/base"
python -m pytest -q red -k 'walk_with_zero_weight_rows or zero_mass_when_each_fold' --tb=short
