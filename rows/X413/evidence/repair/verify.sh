set -eu
base=be5b4277491bddf5310b242d5c5df35c241e9a00
steps=$(cd "$(dirname "$0")/steps" && pwd)
export GIT_INDEX_FILE="$TMPDIR/rebuilt-index"
git read-tree "$base"
for patch in "$steps"/[1-7]-*.diff; do
    git apply --cached --binary "$patch"
    printf '%s ' "${patch##*/}"
    git write-tree --missing-ok
done
test "$(git write-tree --missing-ok)" = "$(git rev-parse HEAD^{tree})"
echo "All seven steps reproduce HEAD"
