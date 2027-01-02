# Run from the candidate root with the locked environment active.
export RAYON_NUM_THREADS=1
CLEVERLY_TEST_TIER=static pytest -q tests/unit --ignore=tests/unit/test_canonical_runner_parity.py --ignore=tests/unit/test_canonical_line_endings.py --ignore=tests/unit/test_lean_checkout.py --ignore=tests/unit/test_study_seed_roots.py >../static2.log 2>&1
