# X369: check of the last point

Scripts and outputs: [last-point-check](last-point-check/). The report calls that folder `scratch`.

closed — The hold can be lifted.

1. Yes. `pooled.py` gave tie-sentence counts of `[1, 1, 1, 1, 1]` pooled and `[0, 1, 0, 0, 0]` unpooled for the two risks, early difference, copied early risk and restricted mean. In `replay.py` at a lower bound of `0.001`, the pooled early risk changed from `0.539526` to `0.539788` and retained the sentence once.
2. No misplaced or missing sentence appeared. At `0.001`, the two risks, early difference, its two components and later reference risk gave `[1, 1, 1, 1, 0, 0]` pooled and `[0, 1, 0, 0, 0, 0]` unpooled. Withheld intervals carried no sentence.
3. Yes. The one new test passed on `8e80980f` and failed on `9bc7add3` at `tests/unit/test_cluster_jackknife_fitted.py:563`. The early risk, difference and copied risk gave `[0, 0, 0]` instead of `[1, 1, 1]`.

- No blocker or major remains.
- Commands were `git diff 9bc7add3 8e80980f`, `Invoke-ReviewPython tmle plans/rows/X369/independent-review-2/pooled.py`, `Invoke-ReviewPython tmle scratch/replay.py`, `Invoke-ReviewPython tmle scratch/one.py x369-fixed1` and `Invoke-ReviewPython before scratch/one.py x369-before1`. The wrapper in `review.ps1` checked `cleverly.__file__` each time. `one.py` ran only `TestTheLimitNearATie::test_a_pooled_early_risk_reads_the_later_policy` from the same copied test file.
- At replay bounds `0.01`, `0.05` and `0.20`, the fitted-policy intervals were withheld, so I could check sentence removal only at those bounds.
