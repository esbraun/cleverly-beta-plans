# Run from the pinned library. Do not load branch blobs.
export GIT_NO_LAZY_FETCH=1
git rev-parse HEAD
for row in 413 414; do
    echo "X$row"
    git diff --name-only HEAD...origin/codex/x$row -- src/cleverly/longitudinal
    git --no-lazy-fetch cat-file -e origin/codex/x$row:src/cleverly/longitudinal/estimator.py || echo 'branch source absent'
done
grep -nE 'with_tilts|tilted_plans\(|cumulative_numerator\(data\)|def _resolve_tilts|def _run_gformula|ratios = .*node_ratios' src/cleverly/longitudinal/*.py
grep -n 'policy_refusal(' src/cleverly/survival/longitudinal.py
