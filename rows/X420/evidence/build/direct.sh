set -eu
mapfile -t targets < "$1/targets.txt"
exec python -m pytest -q --tb=line --disable-warnings -p no:cacheprovider --deselect=tests/unit/test_constant_level.py::test_level_pair_whole_family --deselect=tests/unit/test_adaptive_iptw_repeats.py::test_shared_follower_difference "${targets[@]}"
