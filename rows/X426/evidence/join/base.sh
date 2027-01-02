set -eu
cd base
export PYTHONPATH=$PWD/src:$PWD PYTEST_ADDOPTS='-p no:cacheprovider'
python -m pytest --disable-warnings --tb=short -q "$@"
