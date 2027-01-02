# Run once, from fresh pinned checkouts. Exit on any failure except the expected merge conflicts.
set -e
B=9fc81c0c12519358c35642ac1b2f32c95ac223d6
X=5c391905f006c9b32ab710b8ed0866f695aa2fd7
C=c5e4a9712551461fdb166d20d6935ca811d9c2bd
E=plans/rows/X426/evidence/join
T=$(git -C tmle merge-tree --write-tree "$B" "$X" | head -1)
echo "$T" >merge-base-tree.txt
git -C tmle merge --no-commit --no-ff "$X" || test $? = 1
python "$E/resolve.py"
python "$E/docs.py"
sed -i 's/node=SimpleNamespace(node_variance=0.01),/node=SimpleNamespace(\n            node_variance=0.01,\n            gradient=np.ones(1),\n            loadings=SimpleNamespace(bound=lambda gradient: 0.01 * gradient[0] ** 2),\n        ),/' tmle/tests/unit/test_policy_ratio_interval.py
git -C tmle add src/cleverly/{inference/{_hidden,influence,results},estimators/tmle}.py tests/canonical/recorded-before.md docs/development/releases.md docs/technical-reference/{inference,evidence,method-evidence/ctmle-derivative}.md tests/unit/test_policy_ratio_interval.py
git -C tmle commit -m 'Join missing-outcome intervals with constant-level checks and tilted policies (X426)'
git -C tmle diff "$C^" "$C" -- tests/unit/test_missingness_tilt_targeted.py | git -C tmle apply --index
git -C tmle commit -m 'Draw tilt tests outside the registered study (X435)'
git -C tmle diff --binary "$T" HEAD >patch.diff
git -C tmle rev-parse HEAD^{tree}
sha256sum patch.diff
wc -c patch.diff
