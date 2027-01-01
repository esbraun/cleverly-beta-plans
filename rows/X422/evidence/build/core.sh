# From the library root, with the locked environment and checkout imports.
set -eu
files=()
for f in tests/unit/test_adaptive_iptw_*.py; do
    case "$f" in
        *_design.py|*_l3_reading.py) continue ;;
    esac
    files+=("$f")
done
python -m pytest -q --durations=10 tests/unit/test_estimator_invariances.py "${files[@]}" tests/unit/test_{point,baseline}_memory_guard.py
