# From the parent of base and tmle, with the locked environment on PATH.
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTEST_ADDOPTS="-n 0 --disable-warnings --tb=short"
E=plans/rows/X417/evidence/build-2
export PYTHONPATH=$PWD/tmle/src:$PWD/tmle
cd tmle
python -m pytest -q tests/unit/test_constant_level.py -k 'not whole_family and not level_pair_reader'
python -m pytest -q tests/unit/test_longitudinal_memory_guard{,_pooled,_joint,_drift}.py tests/unit/test_longitudinal_mixed_node_sites.py
python -m pytest -q tests/unit/test_estimand_floors.py::TestTheSharedModelChecks
python -m pytest -q $(grep -vE 'constant_level|memory_guard|mixed_node_sites|estimand_floors' "../$E/selected.txt")
CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit
ruff check src tests/unit tests/studies scripts noxfile.py
ruff format --check src tests/unit tests/studies scripts noxfile.py docs
mypy
python "../$E/impact.py" --body-file "../$E/body.md"
for page in docs/technical-reference/{msm-projections,longitudinal-tmle}.md docs/development/releases.md docs/user-guide/longitudinal-estimators.md; do
    python -m tests.prose --path "$page"
done
