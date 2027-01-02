# Run from the common parent. prejoin-src is the unmodified source tree copied before joining.
set -eu
here=$(dirname "$0")
export PYTHONDONTWRITEBYTECODE=1
PYTHONPATH="$PWD/prejoin-src:$PWD/tmle" python "$here/moves.py" original-moves.npz before
PYTHONPATH="$PWD/tmle/src:$PWD/tmle" python "$here/moves.py" original-moves.npz after
python "$here/compare.py" "$here/original.json" "$here/joined.json"
