# Run only failing nodes after the joined test, using its own cache.
set -eu
export PYTHONPATH="$PWD/repairbase/src:$PWD/base"
python -B -m pytest -q --tb=short test_constant_level.py --lf --lfnf=none -k 'not whole_family and not level_pair_reader'
