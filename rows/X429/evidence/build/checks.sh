# From the workspace root with the locked dev environment active.
set -u
r=plans/rows/X429
e=$r/evidence/build
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 POLARS_MAX_THREADS=1 NUMEXPR_NUM_THREADS=1 RAYON_NUM_THREADS=1 LOKY_MAX_CPU_COUNT=1
export PYTHONPATH=$PWD/tmle/src:$PWD/tmle
export GIT_NO_LAZY_FETCH=1 UV_OFFLINE=1
python "$r/probes/count.py"
PYTHONPATH=base/src:base python "$r/probes/check.py"
for tree in base tmle; do
    PYTHONPATH=$tree/src:$tree python "$e/bits.py" >"$tree.bits"
done
diff -U0 base.bits tmle.bits
for p in options regimes smoke; do
    PYTHONPATH=$PYTHONPATH:$r/probes python "$e/$p.py"
done
(
    cd tmle
    python -m pytest -q -n 0 --tb=short tests/unit/test_adaptive_iptw_{foldwise,regimes,composite,repeats,refute,truncation,refusals,status,untrainable}.py
    CLEVERLY_TEST_TIER=static python -m pytest -q -n 0 --tb=short tests/unit --ignore=tests/unit/test_canonical_line_endings.py --ignore=tests/unit/test_canonical_runner_parity.py --ignore=tests/unit/test_harness_failures.py -k 'not test_paired_studies_share_their_samples'
    ruff check --extend-exclude tests/canonical .
    ruff format --check --extend-exclude tests/canonical . tests/canonical/recorded-before.md
    mypy
    python -m pytest -q -n 0 --tb=short tests/unit/test_estimator_invariances.py
)
bash "$e/callers.sh"
