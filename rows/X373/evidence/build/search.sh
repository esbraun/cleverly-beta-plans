set -eu
cd tmle
rg -l 'thread_limit|threads_per_fit|carried_threads|carries_(result_)?threads|fit_threads|_threads\b|learners.torch._core|_TORCH_LOCK|_CONTROLLER_LOCK' tests/unit -g 'test_*.py'
rg -l 'TMLE\(|\.fit\(|\.estimate\(|\.refit\(|\.retarget\(|map_parallel\(|fit_predict\(' tests/unit -g 'test_*.py'
rg -l 'reviewed_function|reviewed function|reviewed (site|caller)' tests/unit -g 'test_*.py'
