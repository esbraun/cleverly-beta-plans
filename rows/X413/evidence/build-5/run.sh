set -eu
for d in "$@";do
 PYTHONPATH="$PWD/$d/src:$PWD/tmle" python "$(dirname "$0")/check.py" "$d"
done
