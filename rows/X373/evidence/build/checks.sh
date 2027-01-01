# Run from the directory containing the two library trees and plans.
set -eu
row=plans/rows/X373
e=$row/evidence/build
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
export PATH="$PWD/tmle/.venv/bin:$PATH"
export PYTHONPATH="$PWD/tmle/src:$PWD/tmle"
cpu="$PWD/torch-env/bin/python"
python "$e/mutate.py"
"$cpu" "$e/pools.py"
"$cpu" "$row/probes/real.py"
"$cpu" "$row/probes/wheel.py"
for tree in base tmle; do
  (export PYTHONPATH="$PWD/$tree/src:$PWD/$tree"
   python "$e/routes.py"
   cd "$tree"
   python "../$e/matrix.py")
done
python "$e/routes.py" late
(cd tmle && "$cpu" "../$e/loaded.py")
python "$e/inventory.py"
cd tmle
export CLEVERLY_REQUIRE_TORCH=1
"$cpu" -m pytest -q -n 0 tests/unit/test_{dose_response_study,threads_per_fit}.py
"$cpu" -m pytest -q -n 0 tests/unit/test_{thread_limit,recorded_before}.py
"$cpu" -m pytest -q -n 0 tests/unit/test_{torch_core,torch_joint_learner}.py -m torch
"$cpu" -m pytest -q -n 0 tests/unit/test_longitudinal_memory_guard_joint.py
unset CLEVERLY_REQUIRE_TORCH
python -m pytest -q -n 0 tests/unit/test_{keep_learners_sites,thread_limit,threads_per_fit,parallel_routing,parallel_budget}.py
python -m pytest -q -n 0 tests/unit/test_{point_memory_guard,blip_memory_guard,longitudinal_memory_guard_pooled,structural_memory_guard,survival_ctmle_memory_guard,longitudinal_mixed_node_sites,recorded_before}.py tests/unit/test_cluster_jackknife.py::TestDerivedEstimates::test_the_covariance_is_the_jackknife_covariance
ruff check --extend-exclude tests/canonical .
ruff format --check --extend-exclude tests/canonical .
mypy
python "../$e/docs.py" --base ab7b9df6ae9d323ca24831803b1a2ad1e06a211b --worktree --body-file "../$e/waivers.txt"
CLEVERLY_TEST_TIER=static python -m pytest -q -n 0 tests/unit
