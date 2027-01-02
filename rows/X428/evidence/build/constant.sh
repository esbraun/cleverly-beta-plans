set -u
python -m pytest -q --tb=no ../test_constant_level.py -k 'not whole_family and not level_pair_reader' >../constant.log 2>&1
awk '/^FAILED / {print $2}' ../constant.log >../failed-nodes
if test -s ../failed-nodes; then
  cd ../base
  PYTHONPATH=src:. python -m pytest -q --tb=no @../failed-nodes -k 'not whole_family and not level_pair_reader' >../constant-base.log 2>&1
  awk '/^FAILED / {print $2}' ../constant-base.log >../failed-base
  diff ../failed-nodes ../failed-base
fi
