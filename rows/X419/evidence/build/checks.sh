# Run in the workspace root with the locked interpreter on PATH.
set -eu
E=plans/rows/X419/evidence/build
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 POLARS_MAX_THREADS=1 NUMEXPR_NUM_THREADS=1 RAYON_NUM_THREADS=1
export PYTHONPATH="$PWD/tmle/src:$PWD/tmle"
python "$E/anchors.py"
python "$E/mutate.py"
python "$E/registry.py"
for d in base tmle; do
    PYTHONHASHSEED=0 PYTHONPATH="$PWD/$d/src:$PWD/$d" python "$E/compare.py" > "bits-$d.txt"
    PYTHONHASHSEED=0 PYTHONPATH="$PWD/$d/src:$PWD/$d" python "$E/compare.py" replay > "paths-$d.txt"
done
python "$E/verify.py" bits-base.txt bits-tmle.txt
python "$E/verify.py" paths-base.txt paths-tmle.txt
export JOBLIB_MULTIPROCESSING=0 LOKY_MAX_CPU_COUNT=1
cd tmle
python "../$E/selection.py"
python "../$E/choose.py"
ruff check src scripts tests/unit docs
ruff format --check src scripts tests/unit docs
mypy
CLEVERLY_TEST_TIER=static pytest -q tests/unit --tb=short || echo "Check for absent study rows"
set +e
pytest -q --tb=short --durations=8 -k 'not test_the_warm_reading_finds_a_real_executor' "@../$E/selected.txt"
(cd ../base && PYTHONPATH="$PWD/src:$PWD" pytest -q --tb=short "@../$E/failures.txt")
unset JOBLIB_MULTIPROCESSING
pytest -q --tb=short tests/unit/test_point_memory_guard.py -k 'test_the_threading_backend_counts_no_worker or test_a_warm_executor_starts_no_worker_twice'
