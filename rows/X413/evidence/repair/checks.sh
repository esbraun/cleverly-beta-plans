# Run at library root. Restrict the scan to the lean tree.
export JOBLIB_MULTIPROCESSING=0 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH="$PWD/src:$PWD" RAYON_NUM_THREADS=2
ruff check --extend-exclude tests/canonical .
ruff format --check --extend-exclude tests/canonical .
mypy
CLEVERLY_TEST_TIER=static python -m pytest -p xdist.plugin -q -n 2 --dist loadgroup tests/unit
python -m pytest -p xdist.plugin -q --tb=short -n 2 --dist loadgroup $(cat ../plans/rows/X413/evidence/repair/{routes,exclude}.txt)
# Follow-up for the held-visit regression on the final tree.
python -m pytest -p xdist.plugin -q --tb=short tests/unit/test_point_policy_mtp.py tests/unit/test_cautions.py tests/unit/test_longitudinal_mtp_censored.py tests/unit/test_hazard_mtp.py tests/unit/test_no_censoring_node.py
