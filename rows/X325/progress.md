# X325 progress

## Current state

- State: Implementation in progress. Regression tests exposed the baseline errors. The first variance checks passed.
- Branches: Library `codex/x325-folds` @ 50bbb2fbe24, `codex/x325-mass` @ 51904c03d03 and `codex/x325-witness` @ b5594d7125c.
- Open PRs: No library PR.
- Running jobs: No X325 VM. Local agents are writing focused unit tests and implementation.
- Scratch: temporary worktrees audit-6635plans, audit-6635order and audit-6635lib, audit-6635mass and audit-6635witness, dependency directory x325deps.
- Open decisions: none for Eric.
- Next step: Complete the stopping refusal, mass checks, independent oracles and docs. Integrate on codex/x325-folds and check GCP capacity.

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
