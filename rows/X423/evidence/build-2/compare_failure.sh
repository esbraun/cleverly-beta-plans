# Only rerun the failing mutation on the reference checkout.
export PYTHONPATH="$PWD/base/src:$PWD/base"
cd base
exec python -m pytest -q --tb=short 'tests/unit/test_projection_basis_longitudinal.py::test_other_contributions_under_weights_are_caught[reported]'
