# X325 progress

## Current state

- State: Plan rev 2 reviewed clean. Implementation on library b8da26d12e79.
- Branches: Library `codex/x325-folds` @ b8da26d12e79, `codex/x325-mass` @ b8da26d12e79 and `codex/x325-witness` @ b8da26d12e79. Plans rev 2 on main 8311bdb81972.
- Open PRs: No library PR.
- Running jobs: None.
- Scratch: temporary worktrees audit-6635plans, audit-6635order and audit-6635lib, audit-6635mass and audit-6635witness, dependency directory x325deps.
- Open decisions: none for Eric.
- Next step: Implement both guards and the variance rule, add regression tests and docs, then review the integrated diff.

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
