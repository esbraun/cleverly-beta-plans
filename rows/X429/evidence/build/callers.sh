set -u
export LOKY_MAX_CPU_COUNT=1
e=../plans/rows/X429/evidence/build
cd tmle
python -m pytest -q -n 0 --tb=short @"$e/nearest.txt" >../nearest.log 2>&1
python -m pytest -q -n 0 --tb=short @"$e/shared.txt" >../shared.log 2>&1
python -m pytest -q -n 0 --tb=short tests/unit/test_{capability_row_sweep,plotting_result_matrix}.py -k iptw >../sweep.log 2>&1
