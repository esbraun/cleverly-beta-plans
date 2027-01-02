set -eu
export PYTHONHASHSEED=37691 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$PWD/tmle/src:$PWD/tmle"
e=$(dirname "$0")
case "$1" in
 0) cd tmle; python -m pytest -q tests/unit/test_capability_row_sweep.py ;;
 1) bash "$e/tests.sh" ;;
 2) cd tmle; CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit ;;
 3) cd tmle; python "../$e/docs.py" ;;
 4) cd tmle; python -m pytest -q tests/unit/test_{cluster_status,estimated_weight_status,longitudinal_cluster_status,inference_status_reach,simulation_summary}.py ;;
 5) cd tmle; python -m pytest -q tests/unit/test_{point,blip,riesz,longitudinal}_memory_guard.py ;;
 *) exit 2 ;;
esac
