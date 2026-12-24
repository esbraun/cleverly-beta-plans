# X325 progress

## Current state

- State: Plan rev 2 ready for repeat review after resolving the stopping-margin blocker.
- Branches: Plans `codex/x325-plan-review` @ f24f131697b6, library main b8da26d12e79.
- Open PRs: No library PR.
- Running jobs: None.
- Scratch: temporary worktrees audit-6635plans, audit-6635order and audit-6635lib, dependency directory x325deps.
- Open decisions: none for Eric.
- Next step: Independently review the change since rev 1 and its remediation table before implementation.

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
