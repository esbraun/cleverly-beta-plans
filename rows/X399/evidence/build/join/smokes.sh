set -eu
here=$(dirname "$0")
PYTHONPATH="$PWD/prejoin-src:$PWD/tmle" python "$here/smokes.py" "$here/pre-smoke.json"
PYTHONPATH="$PWD/tmle/src:$PWD/tmle" python "$here/smokes.py" "$here/post-smoke.json"
python "$here/compare.py" "$here/pre-smoke.json" "$here/post-smoke.json"
