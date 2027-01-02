# Run in the lean main worktree using the same locked environment.
export PYTHONPATH=src:.
CLEVERLY_TEST_TIER=static pytest -q 'tests/unit/test_red_cell_ledger.py::test_a_gated_study_hook_reports_nothing[continuous-time-longitudinal]' 'tests/unit/test_red_cell_ledger.py::test_a_failed_probe_row_is_reported[continuous-time-longitudinal]'
