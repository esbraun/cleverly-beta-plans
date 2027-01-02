# Run from the common parent with the locked environment active.
export PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
E=plans/rows/X423/evidence/build-2
B=92f70dc4041ed7eb3c0703596c1fc5c8c885a339
tree=${2:-tmle}
export PYTHONPATH="$PWD/$tree/src:$PWD/$tree"
case "$1" in
    red) bash "$E/red.sh" ;;
    bytes) python -Bu "$E/routes.py" equal weighted ;;
    pairs) python -Bu "$E/routes.py" pairs ;;
    final) cd "$tree" && exec python -m pytest -v --tb=short --durations=10 tests/unit/test_{stopping_rule,stopping_rule_longitudinal,hazard_targeting_rules,estimator_invariances}.py ;;
    static) cd "$tree" && CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit --tb=short ;;
    quality) cd "$tree" && ruff check --extend-exclude tests/canonical . && ruff format --check --extend-exclude tests/canonical . && mypy ;;
    old_anchor) bash "$E/compare_failure.sh" ;;
    derivative_base) PYTHONPATH="$PWD/base/src:$PWD/base" python -B "$E/derivative.py" ;;
    anchor) cd "$tree" && exec python -m pytest -q --tb=short tests/unit/test_projection_basis_longitudinal.py::test_other_contributions_under_weights_are_caught ;;
    prose) cd "$tree" || exit; for f in docs/technical-reference/{longitudinal-tmle,point-treatment-tmle}.md docs/development/releases.md; do python -m tests.prose --path "$f"; done ;;
    focused) mapfile -t files < <(awk '$1=="direct"{print $2}' "$E/selection.txt"); cd "$tree" && exec python -m pytest -v --tb=short -k "stopping_rule or initial_metric or metric_re_estimated or walk_converges or bounded_walk_loss or weighted_fit_is_the_fit" "${files[@]}" ;;
    guard_main) mapfile -t files < <(awk '$1=="guards"{print $2}' "$E/selection.txt"); cd "$tree" && exec python -m pytest -v --tb=short -k "not test_the_warm_reading_finds_a_real_executor" "${files[@]}" ;;
    nearest|guards|direct)
        mapfile -t files < <(awk -v group="$1" '$1==group{print $2}' "$E/selection.txt")
        cd "$tree" && exec python -m pytest -v --tb=short --durations=10 "${files[@]}" ;;
    docs) cd tmle && python ../"$E"/impact.py --worktree --base "$B" --body-file ../"$E"/body.md ;;
    *) python -B "$E/$1.py" ;;
esac
