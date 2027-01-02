# Run from the library root with the locked interpreter and source imports.
# The parent uses its own source directories. Do not run the study.
set -u
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
K='not whole_family and not level_pair_reader'
python -m pytest -q tests/unit/test_constant_level.py -k "$K" --disable-warnings --tb=short
python -m pytest -q tests/unit/test_level_bound.py tests/unit/test_level_mean*.py tests/unit/test_level_loading.py --disable-warnings --tb=short
python -m pytest -q tests/unit/test_{longitudinal_memory_guard*,longitudinal_record_memory,point_memory_guard}.py -k 'not test_the_warm_reading_finds_a_real_executor' --disable-warnings --tb=short
python -m pytest -q tests/unit/test_{boundary_node_mass,boundary_node_reach,boundary_node_variance,event_free_node,hidden_flag,hidden_variance_refits}.py --disable-warnings --tb=short
mypy
CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit -k "$K" --disable-warnings --tb=short
python -m pytest -q tests/unit/test_level_{loading,mean,means_design,bound}.py tests/unit/test_serialization.py -k "level or byte_round_trip_matches_file_round_trip or another_version_warns_and_loads_as_saved or longitudinal_result_retains_the_complete_fitted_graph_and_assessment" --disable-warnings --tb=short
python -m pytest -q tests/unit/test_constant_level.py -k "$K and (test_rule or test_level_pair_transform or test_level_pair_saved or test_level_pair_embedded or test_level_pair_veto)" --tb=short --disable-warnings
python -m pytest -q tests/unit/test_method_evidence_pages.py::TestTheStudyPagesArePlacedByFamily::test_every_page_is_placed_once_and_the_grid_agrees tests/unit/test_{few_cluster_reference_sites,docs_map,test_tiers}.py --tb=short --disable-warnings
D=tests/canonical/level_means
ruff check src scripts tests/unit tests/studies tests/*.py "$D"
ruff format --check src scripts tests/unit tests/studies tests/*.py "$D" docs
python -m tests.docs_impact --base HEAD --worktree --body-file "$(dirname "$0")/waivers.md"
python -m pytest -q tests/unit/test_boundary_node_reach.py::test_the_uncapped_product_is_caught tests/unit/test_level_loading.py --tb=short --disable-warnings
