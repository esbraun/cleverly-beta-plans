# X325 progress

## Current state

- State: Merged cleverly-tmle #1308 at 2239d9229ed9. Waiting for main CI run 51612197496.
- Branches: Library main 2239d9229ed9 contains `codex/x325-folds` @ b972dc914678, including both parts and fixes.
- Open PRs: Library #1308 merged. No open library PR.
- Running jobs: Main push CI 51612197496. GCP instance and disk both verified gone.
- Scratch: temporary worktrees audit-6635plans and audit-6635lib, dependency directory x325deps and cache x325massruff.
- Open decisions: none for Eric.
- Next step: Verify main CI on the merge, no Red main issue or stale shared file, then use plans.py close-row X325 with PR #1308.

## Study inventory



At b8da26d12e79, tests/studies/omitted_variable_bound.py:160-199 and
ovb_limit_coverage.py:268-307 use in-sample fits. omitted_variable_bound_plugin.py:623-653
uses in-sample or stacked fits. _learned_rule_ovb_limits_law.py:548-589,1106 covers
learned rules, including S6 contrasts and S7 optimal, whose calculation must stay intact.
known_score_att_law.py:395-475 has no clusters and uses in-sample or stacked fits.
few_cluster_point_estimands.py:246-253,617-635 and few_cluster_floor_tmle.py:540-589
use arm means for equal10_crd even with a declared mechanism. The fold-evaluated
ATE and arm mean studies never request known-score ATT or ATC. Verify this scope
again against the implementation before opening the library PR.
