set -eu
exec python -m pytest -q --disable-warnings --deselect=tests/unit/test_constant_level.py::test_level_pair_whole_family $(cat "$1")
