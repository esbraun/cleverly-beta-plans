set -eu
B=9fc81c0c12519358c35642ac1b2f32c95ac223d6
X=5c391905f006c9b32ab710b8ed0866f695aa2fd7
C=c5e4a9712551461fdb166d20d6935ca811d9c2bd
U=tests/unit/test_missingness_tilt_targeted.py
T=$(git -C tmle merge-tree --write-tree "$B" "$X" | head -1)
test "$T" = "$(cat merge-base-tree.txt)"
test "$(git -C tmle show -s --format=%P HEAD^)" = "$B $X"
test "$(git -C tmle diff HEAD^ HEAD -- "$U" | git patch-id --stable | cut -d' ' -f1)" = "$(git -C tmle diff "$C^" "$C" -- "$U" | git patch-id --stable | cut -d' ' -f1)"
git -C tmle diff --exit-code "$X" HEAD -- tests/studies/mar_hidden.py tests/studies/mar_hidden.md
git -C tmle diff --check "$T" HEAD -- src tests/unit docs tests/canonical/recorded-before.md
git -C tmle log -2 --format='%H %P %T'
git -C tmle diff --binary "$T" HEAD >patch.diff
echo "$T"
wc -c patch.diff
sha256sum patch.diff
