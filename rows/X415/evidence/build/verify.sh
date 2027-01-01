# From the work folder with the locked environment active.
set -u
export GIT_NO_LAZY_FETCH=1 PYTHONPATH="$PWD/tmle/src:$PWD/tmle"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 POLARS_MAX_THREADS=1 RAYON_NUM_THREADS=1
cd tmle
python ../plans/rows/X415/evidence/build/check_scope.py
python -m pytest -q tests/unit/test_estimator_invariances.py --tb=short --durations=4 -r fXx -v
ruff check --exclude tests/canonical .
ruff format --check --exclude tests/canonical .
mypy
CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit --tb=short -rf
python -m pytest -q tests/unit/test_refusal_codes.py -k 'reviewed or allow_list' --tb=short
python -m pytest -v --tb=short -rf tests/unit/test_{available_memory,baseline_memory_guard,blip_memory_guard}.py
python -m pytest -v --tb=short -rf tests/unit/test_{projection_units,drtmle_projection_coding,score_silent_cells,sweep_coverage}.py
mapfile -t files < <(python ../plans/rows/X415/evidence/build/select.py | awk '$1=="near" && /memory/ && !/available_memory|baseline_memory_guard|blip_memory_guard|joint/ {print $2}')
python -m pytest -v --tb=short -rf "${files[@]}" -k '(refus or count or default_budget or cache_threshold or memory_budget or longitudinal_record_memory) and not (traced or wide_default or regimen_route or refined_grid or warm_reading or above_the_prediction)'
# Resume after cutting the costly histogram gradient boosting cases.
python -m pytest -v --tb=short -rf tests/unit/test_{score_silent_cells,sweep_coverage,drtmle_projection_coding}.py -k 'not (test_drtmle_projection_coding and (hgb or test_witness or test_coding or test_transform or test_near_copy or test_product))'
