cd tmle || exit 1
git log --oneline 12affa5ef..b41286958 -- src/cleverly/inference/_hidden.py tests/unit/test_policy_ratio_interval.py tests/studies/x424.md
git diff --stat 12affa5ef b41286958 -- src/cleverly/inference/_hidden.py tests/unit/test_policy_ratio_interval.py tests/studies/x424.md
grep -nE '^def (_running_totals|_risk_moves|_qualifying_cuts|_moved_means|_ratio_reach|_cluster_credit|_mar_)|^_CUT_BLOCK' src/cleverly/inference/_hidden.py
grep -nE '^def test_(mar_|blocked_mar)' tests/unit/test_policy_ratio_interval.py
